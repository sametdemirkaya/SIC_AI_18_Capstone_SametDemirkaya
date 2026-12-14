"""GMM eğitimi, BIC ile K seçimi, yüksek risk bileşeni ve Jaccard kararlılığı (TRD §3).

Yalnızca eğitim kullanıcılarının pencereleriyle `fit` edilir; test pencereleri yalnızca raporlanır.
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
from app.scoring import FEATURES, predict_risk
from pipeline.build_windows import CACHE_PATH, split_users
from pipeline.load import load_raw

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"
K_RANGE = range(2, 9)
STABILITY_SEEDS = range(5)
STABILITY_MIN = 0.80
N_INIT = 5

# Gerekçe metninde özelliklerin Türkçe ifadesi: (bileşen ortalaması, genel ortalama) → metin
PHRASES = {
    "night_ratio": lambda c, g: f"gece kullanım oranında (%{100 * c:.0f}; genel %{100 * g:.0f})",
    "switch_rate": lambda c, g: f"uygulama değiştirme sıklığında (saatte {c:.0f}; genel {g:.0f})",
    "mean_session_min": lambda c, g: f"ortalama oturum süresinde ({c:.0f} dk; genel {g:.0f} dk)",
    "last_hour_min": lambda c, g: f"son 1 saatlik aktivitede (ortalama {c:.0f} dk; genel {g:.0f} dk)",
    "social_video_ratio": lambda c, g: f"sosyal medya + video oranında (%{100 * c:.0f}; genel %{100 * g:.0f})",
    "total_min_24h": lambda c, g: f"son 24 saatteki toplam kullanımda ({c:.0f} dk; genel {g:.0f} dk)",
}


def fit_preprocess(X: np.ndarray) -> tuple[PowerTransformer, np.ndarray, np.ndarray, np.ndarray]:
    """Yeo-Johnson + standartlaştırma; eğitimin %1–%99 sınırlarına kırpma."""
    transformer = PowerTransformer(method="yeo-johnson", standardize=True).fit(X)
    z = transformer.transform(X)
    lower, upper = np.percentile(z, 1, axis=0), np.percentile(z, 99, axis=0)
    return transformer, lower, upper, np.clip(z, lower, upper)


def fit_gmm(Z: np.ndarray, k: int, covariance: str, seed: int) -> GaussianMixture:
    return GaussianMixture(k, covariance_type=covariance, n_init=N_INIT, random_state=seed).fit(Z)


def high_component(gmm: GaussianMixture) -> int:
    """Risk indeksi = bileşen ortalamalarının (standart ölçek) 6 özellik üzerinden ortalaması; en yükseği."""
    return int(np.argmax(gmm.means_.mean(axis=1)))


def bic_scan(Z: np.ndarray, covariance: str) -> dict[int, GaussianMixture]:
    return {k: fit_gmm(Z, k, covariance, config.SEED) for k in K_RANGE}


def stability(Z: np.ndarray, k: int, covariance: str) -> tuple[float, list[float]]:
    """5 seed'de proba ≥ 0,5 yüksek risk kümeleri; 10 çiftin Jaccard benzerliği ve ortalaması."""
    sets = []
    for seed in STABILITY_SEEDS:
        gmm = fit_gmm(Z, k, covariance, seed)
        sets.append(gmm.predict_proba(Z)[:, high_component(gmm)] >= 0.5)
    pairs = [float((a & b).sum() / max((a | b).sum(), 1)) for a, b in itertools.combinations(sets, 2)]
    return float(np.mean(pairs)), pairs


def select_model(Z: np.ndarray) -> dict:
    """Kural: full + BIC minimumu; kararlılık < 0,80 ise diag (BIC ile), sonra diag K − 1 (K-39)."""
    attempts = []
    scans = {}
    for covariance, k_shift in (("full", 0), ("diag", 0), ("diag", -1)):
        if covariance not in scans:
            scans[covariance] = bic_scan(Z, covariance)
        bics = {k: float(m.bic(Z)) for k, m in scans[covariance].items()}
        k = min(bics, key=bics.get) + k_shift
        if k < K_RANGE.start:
            continue
        score, pairs = stability(Z, k, covariance)
        attempts.append({"covariance": covariance, "k": k, "stability": score})
        if score >= STABILITY_MIN:
            return {"covariance": covariance, "k": k, "gmm": scans[covariance][k], "bic": bics,
                    "stability": score, "pairs": pairs, "attempts": attempts}
    raise SystemExit(f"Kararlılık hiçbir denemede ≥ {STABILITY_MIN} olmadı: {attempts}. Kullanıcıya seçenek sunulmalı.")


def rationale(profiles: list[dict], high: int, overall: dict) -> str:
    """Yüksek risk bileşeninin gerekçesi: z-değeri en yüksek 3 özellik (metin kullanıcı onaylı, K-67)."""
    comp = profiles[high]
    top = sorted(FEATURES, key=lambda f: comp["z_means"][f], reverse=True)[:3]
    parts = [PHRASES[f](comp["raw_means"][f], overall[f]) for f in top]
    above = "altı özelliğin hepsinde genel ortalamanın üzerinde" if min(comp["z_means"].values()) > 0 else "risk indeksi en yüksek bileşen"
    return (
        f"Yüksek risk bileşeni eğitim pencerelerinin %{100 * comp['window_share']:.0f}'ini kapsıyor ve {above}. "
        f"En belirgin farklar {parts[0]}, {parts[1]} ve {parts[2]}. "
        "Bu bileşen uzun süreli, yoğun ve sık uygulama değiştirilen bir kullanım örüntüsünü temsil ediyor. "
        "Skor davranışsal bir göstergedir, tıbbi teşhis değildir."
    )


def main() -> None:
    windows = pd.read_csv(CACHE_PATH)
    train = windows[windows["split"] == "train"]
    test = windows[windows["split"] == "test"]
    X_train, X_test = train[list(FEATURES)].to_numpy(), test[list(FEATURES)].to_numpy()

    transformer, lower, upper, Z = fit_preprocess(X_train)  # yalnızca eğitim pencereleri
    chosen = select_model(Z)
    gmm = chosen["gmm"]
    high = high_component(gmm)
    model = {"features": FEATURES, "transformer": transformer, "lower": lower, "upper": upper, "gmm": gmm, "high": high}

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
            "raw_means": dict(zip(FEATURES, map(float, members.mean(axis=0) if len(members) else np.zeros(6)))),
        })

    risk_train, ood_train = predict_risk(model, X_train)
    risk_test, ood_test = predict_risk(model, X_test)
    # bölme 292 kullanıcının tamamı üzerinden (penceresi olmayan kısa kayıtlılar dahil), build_windows ile aynı
    train_users, test_users = split_users(load_raw()["user_id"])

    summary = {
        "covariance": chosen["covariance"],
        "k": chosen["k"],
        "bic": {str(k): v for k, v in chosen["bic"].items()},
        "high_component": high,
        "profiles": profiles,
        "overall_raw_means": {f: float(v) for f, v in overall.items()},
        "rationale": rationale(profiles, high, overall),
        "bic_note": (
            f"BIC, denenen aralıkta (K = {K_RANGE.start}–{K_RANGE.stop - 1}) K arttıkça düşmeye devam ediyor; "
            f"seçilen K = {chosen['k']} aralığın üst sınırı. Aralık, yorumlanabilirlik için {K_RANGE.stop - 1} ile sınırlandı."
            if chosen["k"] == K_RANGE.stop - 1 else None
        ),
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
            "test_profile_bands": {
                "low_lt_30": int((risk_test < 30).sum()),
                "mid_45_65": int(((risk_test >= 45) & (risk_test <= 65)).sum()),
                "high_ge_75": int((risk_test >= 75).sum()),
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
    print(json.dumps({k: summary[k] for k in ("covariance", "k", "high_component", "rationale", "bic_note")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
