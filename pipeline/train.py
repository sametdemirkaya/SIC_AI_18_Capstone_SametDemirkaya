"""GMM eğitimi, davranış testli BIC seçimi, yüksek risk bileşeni ve Jaccard kararlılığı (TRD §3, K-79).

Yalnızca eğitim kullanıcılarının pencereleriyle `fit` edilir; davranış testleri de yalnızca eğitim kullanıcılarında
çalışır. Test pencereleri yalnızca raporlanır.
Çıktılar: artifacts/model.joblib, meta.json, model_summary.json.
"""

import itertools
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import PowerTransformer

import config
from app.scoring import FEATURES, predict_risk, tempered_proba
from pipeline import behavior
from pipeline.build_windows import CACHE_PATH, split_users, to_minutes
from pipeline.load import load_interactions, load_raw

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"
K_RANGE = range(2, 9)
COVARIANCES = ("full", "diag")
REG_COVARS = (1e-6, 0.05, 0.1)  # kovaryans tabanı; 1e-6 scikit-learn varsayılanı (K-84)
TEMPERATURE = 2.0  # olasılık yumuşatma (K-79)
BEHAVIOR_ANCHORS_PER_USER = 4  # davranış testi için eğitim kullanıcısı başına rastgele çapa
STABILITY_SEEDS = range(5)
STABILITY_MIN = 0.80
N_INIT = 5

# Gerekçe metninde özelliklerin Türkçe ifadesi: (bileşen ortalaması, genel ortalama) → metin
PHRASES = {
    "total_min_24h": lambda c, g: f"son 24 saatteki toplam kullanımda ({c:.0f} dk; genel {g:.0f} dk)",
    "social_video_min": lambda c, g: f"sosyal medya + video süresinde ({c:.0f} dk; genel {g:.0f} dk)",
    "mean_session_min": lambda c, g: f"ortalama oturum süresinde ({c:.0f} dk; genel {g:.0f} dk)",
}


def fit_preprocess(X: np.ndarray) -> tuple[PowerTransformer, np.ndarray, np.ndarray, np.ndarray]:
    """Yeo-Johnson + standartlaştırma; eğitimin %1–%99 sınırlarına kırpma."""
    transformer = PowerTransformer(method="yeo-johnson", standardize=True).fit(X)
    z = transformer.transform(X)
    lower, upper = np.percentile(z, 1, axis=0), np.percentile(z, 99, axis=0)
    return transformer, lower, upper, np.clip(z, lower, upper)


def fit_gmm(Z: np.ndarray, k: int, covariance: str, seed: int, reg_covar: float) -> GaussianMixture:
    return GaussianMixture(k, covariance_type=covariance, reg_covar=reg_covar, n_init=N_INIT, random_state=seed).fit(Z)


def high_component(gmm: GaussianMixture) -> int:
    """Risk indeksi = bileşen ortalamalarının (standart ölçek) özellikler üzerinden ortalaması; en yükseği."""
    return int(np.argmax(gmm.means_.mean(axis=1)))


def stability(Z: np.ndarray, k: int, covariance: str, reg_covar: float) -> tuple[float, list[float]]:
    """5 seed'de yumuşatılmış p_high ≥ 0,5 yüksek risk kümeleri; 10 çiftin Jaccard benzerliği ve ortalaması."""
    sets = []
    for seed in STABILITY_SEEDS:
        gmm = fit_gmm(Z, k, covariance, seed, reg_covar)
        sets.append(tempered_proba(gmm, Z, TEMPERATURE)[:, high_component(gmm)] >= 0.5)
    pairs = [float((a & b).sum() / max((a | b).sum(), 1)) for a, b in itertools.combinations(sets, 2)]
    return float(np.mean(pairs)), pairs


def behavior_anchors(train: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Eğitim kullanıcılarından kullanıcı başına en fazla 4 rastgele çapa; toplamlar ve What-If özellikleri."""
    inter = load_interactions()
    inter = inter[inter["user_id"].isin(train["user_id"].unique())]  # test kullanıcıları hiç okunmaz
    rng = np.random.default_rng(config.SEED)
    totals, curves = [], []
    for user_id, df in inter.groupby("user_id", sort=True):
        df = df.sort_values("start", kind="stable")
        start, end = to_minutes(df["start"]), to_minutes(df["end"])
        social = (df["category"] == "social_video").to_numpy()
        anchors = train.loc[train["user_id"] == user_id, "t_min"].to_numpy()
        for t in rng.choice(anchors, min(BEHAVIOR_ANCHORS_PER_USER, anchors.size), replace=False):
            total, X = behavior.anchor_features(start, end, social, t)
            totals.append(total)
            curves.append(X)
    return np.array(totals), np.array(curves)


def select_model(Z: np.ndarray, transformer, lower, upper, totals: np.ndarray, curves: np.ndarray) -> dict:
    """Kural (K-79, K-84): {full, diag} × K × kovaryans tabanı adayları önce davranış testlerinden geçer; geçenlerde
    BIC en düşük olan, kararlılığı ≥ 0,80 ise seçilir. Değilse BIC sırasıyla bir sonraki geçen aday denenir."""
    candidates = []
    for covariance, reg_covar, k in itertools.product(COVARIANCES, REG_COVARS, K_RANGE):
        gmm = fit_gmm(Z, k, covariance, config.SEED, reg_covar)
        model = {"transformer": transformer, "lower": lower, "upper": upper, "gmm": gmm,
                 "high": high_component(gmm), "temperature": TEMPERATURE}
        risk, _ = predict_risk(model, curves.reshape(-1, len(FEATURES)))
        risk = risk.reshape(curves.shape[:3])  # çapa × uygulama × 49
        metrics = behavior.measure(totals, risk[:, 0], risk[:, 1])
        candidates.append({"covariance": covariance, "reg_covar": reg_covar, "k": k, "gmm": gmm, "bic": float(gmm.bic(Z)),
                           "metrics": metrics, "failed": behavior.failures(metrics)})
    attempts = []
    for cand in sorted((c for c in candidates if not c["failed"]), key=lambda c: c["bic"]):
        score, pairs = stability(Z, cand["k"], cand["covariance"], cand["reg_covar"])
        attempts.append({"covariance": cand["covariance"], "reg_covar": cand["reg_covar"], "k": cand["k"], "stability": score})
        if score >= STABILITY_MIN:
            return {**cand, "stability": score, "pairs": pairs, "attempts": attempts, "candidates": candidates}
    table = [(c["covariance"], c["reg_covar"], c["k"], round(c["bic"]), c["failed"]) for c in candidates]
    raise SystemExit(f"Davranış testlerini ve kararlılığı geçen aday yok: {table} {attempts}. Kullanıcıya seçenek sunulmalı.")


def bic_note(chosen: dict) -> str:
    """Model sekmesindeki seçim notu: kural ve BIC'i daha düşük olup testte kalan adaylar."""
    lower = [c for c in chosen["candidates"] if c["bic"] < chosen["bic"]]
    text = (f"Seçim kuralı: Sandbox davranış testlerini geçen adaylar arasında BIC en düşük olan "
            f"({chosen['covariance']} kovaryans, taban {chosen['reg_covar']:g}, K = {chosen['k']}).")
    if lower:
        text += f" BIC'i daha düşük {len(lower)} aday davranış testlerinden kaldı."
    return text


def rationale(profiles: list[dict], high: int, overall: dict) -> str:
    """Yüksek risk bileşeninin gerekçesi: z-değeri en yüksek 3 özellik (metin kullanıcı onaylı, K-67)."""
    comp = profiles[high]
    top = sorted(FEATURES, key=lambda f: comp["z_means"][f], reverse=True)[:3]
    parts = [PHRASES[f](comp["raw_means"][f], overall[f]) for f in top]
    above = "üç özelliğin hepsinde genel ortalamanın üzerinde" if min(comp["z_means"].values()) > 0 else "risk indeksi en yüksek bileşen"
    return (
        f"Yüksek risk bileşeni eğitim pencerelerinin %{100 * comp['window_share']:.0f}'ini kapsıyor ve {above}. "
        f"En belirgin farklar {parts[0]}, {parts[1]} ve {parts[2]}. "
        "Bu bileşen gün boyu yoğun, uzun oturumlu ve sosyal medya/video ağırlıklı bir kullanım örüntüsünü temsil ediyor."
    )


def main() -> None:
    windows = pd.read_csv(CACHE_PATH)
    train = windows[windows["split"] == "train"]
    test = windows[windows["split"] == "test"]
    X_train, X_test = train[list(FEATURES)].to_numpy(), test[list(FEATURES)].to_numpy()

    transformer, lower, upper, Z = fit_preprocess(X_train)  # yalnızca eğitim pencereleri
    totals, curves = behavior_anchors(train)  # yalnızca eğitim kullanıcıları
    chosen = select_model(Z, transformer, lower, upper, totals, curves)
    gmm = chosen["gmm"]
    high = high_component(gmm)
    model = {"features": FEATURES, "transformer": transformer, "lower": lower, "upper": upper, "gmm": gmm, "high": high,
             "temperature": TEMPERATURE}

    labels = gmm.predict(Z)
    overall = dict(zip(FEATURES, X_train.mean(axis=0)))
    profiles = []
    for c in range(gmm.n_components):
        members = X_train[labels == c]
        profiles.append({
            "component": c,
            "high_risk": c == high,
            "window_share": float((labels == c).mean()),
            "risk_index": float(gmm.means_[c].mean()),
            "z_means": dict(zip(FEATURES, map(float, gmm.means_[c]))),
            "raw_means": dict(zip(FEATURES, map(float, members.mean(axis=0) if len(members) else np.zeros(len(FEATURES))))),
        })

    risk_train, ood_train = predict_risk(model, X_train)
    risk_test, ood_test = predict_risk(model, X_test)
    # bölme 292 kullanıcının tamamı üzerinden (penceresi olmayan kısa kayıtlılar dahil), build_windows ile aynı
    train_users, test_users = split_users(load_raw()["user_id"])

    summary = {
        "covariance": chosen["covariance"],
        "k": chosen["k"],
        "reg_covar": chosen["reg_covar"],
        "temperature": TEMPERATURE,
        "bic": {str(c["k"]): c["bic"] for c in chosen["candidates"]
                if (c["covariance"], c["reg_covar"]) == (chosen["covariance"], chosen["reg_covar"])},
        "candidates": [{"covariance": c["covariance"], "reg_covar": c["reg_covar"], "k": c["k"], "bic": c["bic"],
                        "failed": c["failed"]} for c in chosen["candidates"]],
        "behavior_train": chosen["metrics"],
        "high_component": high,
        "profiles": profiles,
        "overall_raw_means": {f: float(v) for f, v in overall.items()},
        "rationale": rationale(profiles, high, overall),
        "bic_note": bic_note(chosen),
        "stability": {"score": chosen["stability"], "pairs": chosen["pairs"], "seeds": list(STABILITY_SEEDS),
                      "threshold": STABILITY_MIN, "attempts": chosen["attempts"]},
        "data": {
            "users": len(train_users) + len(test_users),
            "train_users": len(train_users),
            "test_users": len(test_users),
            "train_windows": len(train),
            "test_windows": len(test),
        },
        "evaluation": {
            "high_share_train": float((risk_train >= 50).mean()),
            "high_share_test": float((risk_test >= 50).mean()),
            "ood_share_train": float(ood_train.mean()),
            "ood_share_test": float(ood_test.mean()),
            "test_usage_bands": {  # Sandbox profil aralıkları, dk (K-81)
                "low_lt_60": int((test["total_min_24h"] < 60).sum()),
                "mid_120_240": int(test["total_min_24h"].between(120, 240, inclusive="left").sum()),
                "high_gt_360": int((test["total_min_24h"] > 360).sum()),
            },
        },
    }
    meta = {
        "seed": config.SEED,
        "features": list(FEATURES),
        "train_users": train_users.tolist(),
        "test_users": test_users.tolist(),
        "fit_users": sorted(train["user_id"].unique().tolist()),
        "fit_windows": len(train),
        "versions": {"scikit-learn": sklearn.__version__, "numpy": np.__version__},
    }

    ARTIFACTS.mkdir(exist_ok=True)
    joblib.dump(model, ARTIFACTS / "model.joblib", compress=3)
    (ARTIFACTS / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (ARTIFACTS / "model_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("covariance", "k", "high_component", "rationale", "bic_note", "behavior_train")},
                     ensure_ascii=False, indent=1))
    print("geçen adaylar:", [(c["covariance"], c["reg_covar"], c["k"], round(c["bic"])) for c in summary["candidates"] if not c["failed"]])
    print("kararlılık:", round(chosen["stability"], 3), "denemeler:", chosen["attempts"])


if __name__ == "__main__":
    main()
