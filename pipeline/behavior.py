"""Sandbox davranış testleri (TRD §3, K-79, K-80).

Model seçiminde eğitim kullanıcılarının, kabul testinde (tests/test_sandbox_behavior.py) test kullanıcılarının
çapalarında çalışır. Her çapada devam eden uygulama YouTube ve WhatsApp için 49 noktalı What-If eğrisi kurulur.
"""

import numpy as np

import config
from app.scoring import FEATURES, whatif_features

APPS = (config.SANDBOX_APPS["YouTube"], config.SANDBOX_APPS["WhatsApp"])
LIGHT_MAX_MIN, ORDINARY_RANGE, HEAVY_MIN = 60, (120, 240), 360  # günün toplam kullanımı, dk
DROP_POINTS = 5  # bu kadar puandan büyük geri düşüş sayılır
STEP = {m: m // config.WHATIF_STEP_MIN for m in (15, 60, 120)}  # dakika → eğri indeksi

# ölçüt: (karşılaştırma, sınır, Türkçe açıklama)
LIMITS = {
    "light_15": ("<=", 5.0, "hafif günde +15 dk YouTube ortalama artış (puan)"),
    "light_60": ("<=", 15.0, "hafif günde +60 dk YouTube ortalama artış (puan)"),
    "drop_youtube": ("<=", 0.01, "YouTube eğrilerinde > 5 puan geri düşüş payı"),  # K-84: kesin 0 yerine ≤ %1
    "drop_whatsapp": ("<=", 0.10, "WhatsApp eğrilerinde > 5 puan geri düşüş payı"),
    "gap_120": (">=", 10.0, "120. dk'da YouTube − WhatsApp ortalama fark (puan)"),
    "ordinary_below": (">=", 0.90, "sıradan günlerde başlangıçta eşik altı payı"),
    "heavy_120": (">=", 70.0, "yoğun günde 2 sa YouTube sonrası ortalama risk"),
    "jump_p95": ("<=", 15.0, "5 dk adımda en büyük sıçramanın %95'lik dilimi (puan)"),
}


def anchor_features(start: np.ndarray, end: np.ndarray, social: np.ndarray, t: float) -> tuple[float, np.ndarray]:
    """Çapadaki toplam kullanım ve iki uygulamanın What-If özellikleri (2 × 49 × 4). t'den sonrası bilinmez sayılır."""
    keep = start < t
    s, e, so = start[keep], np.minimum(end[keep], t), social[keep]
    X = np.stack([whatif_features(s, e, so, t, app) for app in APPS])
    return float(X[0, 0, FEATURES.index("total_min_24h")]), X


def measure(totals: np.ndarray, youtube: np.ndarray, whatsapp: np.ndarray) -> dict:
    """Risk eğrilerinden (çapa × 49) ölçütleri hesaplar."""
    light = totals < LIGHT_MAX_MIN
    ordinary = (totals >= ORDINARY_RANGE[0]) & (totals < ORDINARY_RANGE[1])
    heavy = totals > HEAVY_MIN

    def drop_share(curves):
        return float(((np.maximum.accumulate(curves, axis=1) - curves).max(axis=1) > DROP_POINTS).mean())

    return {
        "light_15": float((youtube[light, STEP[15]] - youtube[light, 0]).mean()),
        "light_60": float((youtube[light, STEP[60]] - youtube[light, 0]).mean()),
        "drop_youtube": drop_share(youtube),
        "drop_whatsapp": drop_share(whatsapp),
        "gap_120": float((youtube[:, STEP[120]] - whatsapp[:, STEP[120]]).mean()),
        "ordinary_below": float((youtube[ordinary, 0] < config.THRESHOLD_DEFAULT).mean()),
        "heavy_120": float(youtube[heavy, STEP[120]].mean()),
        "jump_p95": float(np.percentile(np.abs(np.diff(youtube, axis=1)).max(axis=1), 95)),
        "anchors": {"all": int(totals.size), "light": int(light.sum()), "ordinary": int(ordinary.sum()), "heavy": int(heavy.sum())},
    }


def failures(metrics: dict) -> list[str]:
    """Sınırı geçemeyen ölçütlerin adları (boş liste = bütün testler geçti). Boş grup (NaN) kalır sayılır."""
    failed = []
    for name, (op, limit, _) in LIMITS.items():
        value = metrics[name]
        ok = value <= limit if op == "<=" else value >= limit
        if not ok or np.isnan(value):
            failed.append(name)
    return failed
