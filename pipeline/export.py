"""Canlı Akış ve Sandbox verisini önceden hesaplayıp artifacts/'a yazar (TRD §3 Profiller ve canlı akış).

Sunucuya ham veri gitmez: yalnızca test kullanıcılarının replay günü (+ önceki 24 sa) ve seçilmiş test pencereleri.
Zamanlar yerel saatte, 1970'ten itibaren tam saniye (int) olarak saklanır.
"""

import json

import joblib
import numpy as np
import pandas as pd

import config
from app.scoring import APP_INDEX, FEATURES, compute_features, predict_risk, window_indices
from pipeline.build_windows import CACHE_PATH, to_minutes
from pipeline.load import load_interactions
from pipeline.train import ARTIFACTS

DAY_MIN = 24 * 60
TIMELINE_STEP_MIN = 10
BANDS = {  # profil kimliği: (etiket, alt sınır, üst sınır) — TRD §3
    "low": ("Düşük kullanım", 0, 30),
    "mid": ("Orta kullanım", 45, 65),
    "high": ("Yüksek kullanım", 75, 100),
}


def user_arrays(df: pd.DataFrame):
    """Bir kullanıcının etkileşimlerini başlangıca göre sıralı dizilere çevirir."""
    df = df.sort_values("start", kind="stable")
    start, end = to_minutes(df["start"]), to_minutes(df["end"])
    app = df["app_name"].map(APP_INDEX).to_numpy()
    social = (df["category"] == "social_video").to_numpy()
    return df, start, end, app, social


def rows_for(df: pd.DataFrame, start: np.ndarray, end: np.ndarray, idx: np.ndarray) -> list:
    """[başlangıç sn, bitiş sn, uygulama] satırları."""
    names = df["app_name"].to_numpy()
    return [[int(round(start[i] * 60)), int(round(end[i] * 60)), str(names[i])] for i in idx]


def export_live(inter: pd.DataFrame, model: dict, test_users: list[int]) -> list[dict]:
    """≥ 24 sa kaydı olan her test kullanıcısı için replay günü ve 10 dakikalık risk çizelgesi."""
    out = []
    for user_id in test_users:
        df, start, end, app, social = user_arrays(inter[inter["user_id"] == user_id])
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
        X = np.array([compute_features(start, end, app, social, t) for t in anchors])
        risk, _ = predict_risk(model, X)
        out.append({
            "user_id": int(user_id),
            "warmup": bool(warmup),
            "first_record": int(round(first * 60)),
            "day_start": int(round(day_start * 60)),
            "day_end": int(round(day_end * 60)),
            "events": int(((start[keep] >= day_start)).sum()),
            "interactions": rows_for(df, start, end, keep),
            "timeline": {"step_min": TIMELINE_STEP_MIN, "risk": [round(float(r), 1) for r in risk]},
        })
    return out


def export_profiles(inter: pd.DataFrame, model: dict) -> list[dict]:
    """Her risk bandından, bandın medyanına en yakın gerçek test penceresi (K-11)."""
    windows = pd.read_csv(CACHE_PATH)
    test = windows[windows["split"] == "test"].copy()
    test["risk"], _ = predict_risk(model, test[list(FEATURES)].to_numpy())
    out = []
    for profile_id, (label, lo, hi) in BANDS.items():
        band = test[(test["risk"] >= lo) & (test["risk"] < hi)] if profile_id == "low" else test[(test["risk"] >= lo) & (test["risk"] <= hi)]
        row = band.loc[(band["risk"] - band["risk"].median()).abs().idxmin()]
        df, start, end, app, social = user_arrays(inter[inter["user_id"] == row["user_id"]])
        t = row["t_min"]
        idx = window_indices(start, end, t)
        end_clipped = np.minimum(end, t)  # pencere çapada biter; sonrası bilinmiyor sayılır
        out.append({
            "profile_id": profile_id,
            "label": label,
            "user_id": int(row["user_id"]),
            "anchor": int(round(t * 60)),
            "risk": round(float(row["risk"]), 1),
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
    print("profiller:", [(p["profile_id"], p["risk"], p["band_size"], len(p["interactions"])) for p in profiles])
    print(f"artifacts/ toplam: {size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
