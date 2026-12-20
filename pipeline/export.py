"""Canlı Akış ve Sandbox verisini önceden hesaplayıp artifacts/'a yazar (TRD §3 Profiller ve canlı akış).

Sunucuya ham veri gitmez: yalnızca test kullanıcılarının replay günü (+ önceki 24 sa) ve seçilmiş test pencereleri.
Zamanlar yerel saatte, 1970'ten itibaren tam saniye (int) olarak saklanır.
"""

import json

import joblib
import numpy as np
import pandas as pd

import config
from app.scoring import FEATURES, compute_features, predict_risk, window_indices
from pipeline.build_windows import CACHE_PATH, to_minutes
from pipeline.load import load_interactions
from pipeline.train import ARTIFACTS

DAY_MIN = 24 * 60
TIMELINE_STEP_MIN = 10
PROFILES = {  # profil kimliği: (etiket, kısa ad, son 24 saatlik pencere koşulu) — TRD §3, K-81
    "low": ("Düşük kullanım", "Düşük", lambda w: w["total_min_24h"] < 60),
    "mid": ("Orta kullanım", "Orta", lambda w: w["total_min_24h"].between(120, 240, inclusive="left")),
    "heavy_other": ("Yoğun kullanım, sosyal medya az", "Yoğun · az sosyal",
                    lambda w: (w["total_min_24h"] > 360) & (w["social_video_min"] < 30)),
    "heavy_social": ("Yoğun kullanım, sosyal medya ağırlıklı", "Yoğun · sosyal",
                     lambda w: (w["total_min_24h"] > 360) & (w["social_video_min"] > 200)),
}


def user_arrays(df: pd.DataFrame):
    """Bir kullanıcının etkileşimlerini başlangıca göre sıralı dizilere çevirir."""
    df = df.sort_values("start", kind="stable")
    start, end = to_minutes(df["start"]), to_minutes(df["end"])
    social = (df["category"] == "social_video").to_numpy()
    return df, start, end, social


def rows_for(df: pd.DataFrame, start: np.ndarray, end: np.ndarray, idx: np.ndarray) -> list:
    """[başlangıç sn, bitiş sn, uygulama] satırları."""
    names = df["app_name"].to_numpy()
    return [[int(round(start[i] * 60)), int(round(end[i] * 60)), str(names[i])] for i in idx]


def export_live(inter: pd.DataFrame, model: dict, test_users: list[int]) -> list[dict]:
    """≥ 24 sa kaydı olan her test kullanıcısı için replay günü ve 10 dakikalık risk çizelgesi."""
    out = []
    for user_id in test_users:
        df, start, end, social = user_arrays(inter[inter["user_id"] == user_id])
        if len(df) == 0:
            continue
        first, span = start.min(), end.max() - start.min()
        if span < DAY_MIN:
            continue  # replay'e uygun değil (TRD §3)
        warmup = span < 2 * DAY_MIN
        day_start = first if warmup else first + DAY_MIN  # ≥ 48 sa ise ikinci 24 saat
        day_end = day_start + DAY_MIN
        keep = np.flatnonzero((start < day_end) & ((start >= day_start - DAY_MIN) | (end > day_start - DAY_MIN)))
        anchors = day_start + TIMELINE_STEP_MIN * np.arange(DAY_MIN // TIMELINE_STEP_MIN + 1)
        X = np.array([compute_features(start, end, social, t) for t in anchors])
        risk, ood = predict_risk(model, X)
        out.append({
            "user_id": int(user_id),
            "warmup": bool(warmup),
            "first_record": int(round(first * 60)),
            "day_start": int(round(day_start * 60)),
            "day_end": int(round(day_end * 60)),
            "events": int(((start[keep] >= day_start)).sum()),
            "ood_share": round(float(ood.mean()), 3),  # dağılım dışı uyarılı çizelge adımlarının payı (K-83)
            "interactions": rows_for(df, start, end, keep),
            "timeline": {"step_min": TIMELINE_STEP_MIN, "risk": [round(float(r), 1) for r in risk]},
        })
    return out


def export_profiles(inter: pd.DataFrame, model: dict) -> list[dict]:
    """Her profil koşulundan tipik gerçek test penceresi: 4 özelliğin medyanına (modelin standart ölçeğinde)
    en yakın pencere (K-11, K-81)."""
    windows = pd.read_csv(CACHE_PATH)
    test = windows[windows["split"] == "test"].reset_index(drop=True)
    X = test[list(FEATURES)].to_numpy()
    test["risk"], _ = predict_risk(model, X)
    Z = np.clip(model["transformer"].transform(X), model["lower"], model["upper"])
    out = []
    for profile_id, (label, short, condition) in PROFILES.items():
        band = np.flatnonzero(condition(test).to_numpy())
        distance = ((Z[band] - np.median(Z[band], axis=0)) ** 2).sum(axis=1)
        row = test.iloc[band[np.argmin(distance)]]
        df, start, end, social = user_arrays(inter[inter["user_id"] == row["user_id"]])
        t = row["t_min"]
        idx = window_indices(start, end, t)
        end_clipped = np.minimum(end, t)  # pencere çapada biter; sonrası bilinmiyor sayılır
        out.append({
            "profile_id": profile_id,
            "label": label,
            "short": short,
            "user_id": int(row["user_id"]),
            "anchor": int(round(t * 60)),
            "risk": round(float(row["risk"]), 1),
            "total_min": round(float(row["total_min_24h"]), 1),
            "band_size": int(len(band)),
            "interactions": rows_for(df, start, end_clipped, idx),
        })
    return out


def main() -> None:
    model = joblib.load(ARTIFACTS / "model.joblib")
    meta = json.loads((ARTIFACTS / "meta.json").read_text(encoding="utf-8"))
    inter = load_interactions()

    live = export_live(inter, model, meta["test_users"])
    live_dir = ARTIFACTS / "live"
    live_dir.mkdir(exist_ok=True)
    for old in live_dir.glob("*.json"):
        old.unlink()
    for item in live:
        (live_dir / f"{item['user_id']}.json").write_text(json.dumps(item, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    profiles = export_profiles(inter, model)
    (ARTIFACTS / "profiles.json").write_text(json.dumps(profiles, ensure_ascii=False, indent=1), encoding="utf-8")

    size = sum(f.stat().st_size for f in ARTIFACTS.rglob("*") if f.is_file())
    print(f"canlı akış kullanıcısı: {len(live)} (ısınmalı: {sum(i['warmup'] for i in live)})")
    print("profiller:", [(p["profile_id"], p["total_min"], p["risk"], p["band_size"], len(p["interactions"])) for p in profiles])
    print(f"artifacts/ toplam: {size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
