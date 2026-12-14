"""24 saatlik pencerede 6 özellik (TRD §2 Özellikler). Eğitim ve sunucu aynı fonksiyonu kullanır.

Zamanlar yerel saatte, 1970-01-01'den itibaren **dakika** cinsinden float değerlerdir.
Etkileşim dizileri tek bir kullanıcıya aittir ve başlangıca göre sıralıdır.
"""

import numpy as np

import config

FEATURES = (
    "night_ratio",
    "switch_rate",
    "mean_session_min",
    "last_hour_min",
    "social_video_ratio",
    "total_min_24h",
)

WINDOW_MIN = config.WINDOW_HOURS * 60
DAY_MIN = 24 * 60
NIGHT_END_MIN = 6 * 60  # gece aralığı yerel 00:00–06:00
SESSION_GAP_MIN = 5.0  # önceki bitişten > 5 dk sonra başlayan etkileşim yeni oturum açar
MAX_INTERACTION_MIN = 60.0  # pipeline/load.py kırpması; pencere aramasını daraltmak için


def window_indices(start: np.ndarray, end: np.ndarray, t: float) -> np.ndarray:
    """[t − 24 sa, t) penceresine giren etkileşimlerin sıra numaralarını döndürür.

    Pencere içinde başlayanlar (süresi 0 olsa da) ve pencereye taşan önceki etkileşimler girer.
    """
    lo = t - WINDOW_MIN
    first = np.searchsorted(start, lo - MAX_INTERACTION_MIN, side="left")
    last = np.searchsorted(start, t, side="left")
    idx = np.arange(first, last)
    keep = (start[idx] >= lo) | (end[idx] > lo)
    return idx[keep]


def compute_features(
    start: np.ndarray, end: np.ndarray, app: np.ndarray, social: np.ndarray, t: float
) -> np.ndarray:
    """t anındaki pencerenin 6 özelliğini FEATURES sırasıyla döndürür. Boş pencere → hepsi 0."""
    idx = window_indices(start, end, t)
    if idx.size == 0:
        return np.zeros(len(FEATURES))

    lo = t - WINDOW_MIN
    raw_start, raw_end = start[idx], end[idx]
    s = np.clip(raw_start, lo, t)  # pencere kenarına taşan kısım kesilir
    e = np.clip(raw_end, lo, t)
    minutes = e - s
    total = minutes.sum()

    # gece: pencerenin değdiği her günün 00:00–06:00 aralığıyla kesişim
    days = np.arange(np.floor(lo / DAY_MIN), np.floor(t / DAY_MIN) + 1) * DAY_MIN
    night = np.clip(np.minimum(e[:, None], days + NIGHT_END_MIN) - np.maximum(s[:, None], days), 0, None).sum()

    last_hour = (np.clip(raw_end, t - 60, t) - np.clip(raw_start, t - 60, t)).sum()
    social_min = minutes[social[idx]].sum()

    # uygulama değişimi / aktif saat (en az bir etkileşim olan pencere saati, 1–24; K-60)
    switches = np.count_nonzero(app[idx][1:] != app[idx][:-1])
    first_slot = np.minimum(((s - lo) // 60).astype(int), 23)
    last_slot = np.maximum(first_slot, np.minimum(np.ceil((e - lo) / 60).astype(int) - 1, 23))
    coverage = np.zeros(25, dtype=int)
    np.add.at(coverage, first_slot, 1)
    np.add.at(coverage, last_slot + 1, -1)
    active_hours = np.count_nonzero(np.cumsum(coverage)[:24])

    # oturumlar: süre = ilk başlangıçtan son bitişe (pencereye kırpılmış; K-61)
    prev_end = np.maximum.accumulate(raw_end)[:-1]
    new_session = np.concatenate(([True], raw_start[1:] - prev_end > SESSION_GAP_MIN))
    bounds = np.flatnonzero(new_session)
    session_min = np.maximum.reduceat(e, bounds) - np.minimum.reduceat(s, bounds)

    return np.array([
        night / total if total > 0 else 0.0,
        switches / active_hours,
        session_min.mean(),
        last_hour,
        social_min / total if total > 0 else 0.0,
        total,
    ])


def predict_risk(model: dict, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Özellik satırlarından risk (0–100) ve dağılım dışı bayrağını döndürür (TRD §3).

    model: pipeline/train.py'nin yazdığı sözlük (transformer, lower, upper, gmm, high).
    """
    X = np.atleast_2d(np.asarray(X, dtype=float))
    z = model["transformer"].transform(X)
    clipped = np.clip(z, model["lower"], model["upper"])
    ood = np.any(clipped != z, axis=1)  # eğitimin %1–%99 aralığı dışına çıkan özellik var
    risk = 100 * model["gmm"].predict_proba(clipped)[:, model["high"]]
    return risk, ood


APP_INDEX = {name: i for i, name in enumerate(sorted(config.APP_CATEGORY))}  # geçiş sayımı için kod
WHATIF_STEPS = np.arange(0, config.WHATIF_HORIZON_MIN + 1, config.WHATIF_STEP_MIN, dtype=float)


def whatif_features(
    start: np.ndarray, end: np.ndarray, app: np.ndarray, social: np.ndarray, t: float, current_app: str
) -> np.ndarray:
    """Devam eden uygulama t'den itibaren m dakika daha kullanılırsa her m için özellikler (49 × 6; K-40)."""
    rows = [compute_features(start, end, app, social, t)]
    code, is_social = APP_INDEX[current_app], config.APP_CATEGORY[current_app] == "social_video"
    s, a, so = np.append(start, t), np.append(app, code), np.append(social, is_social)
    for m in WHATIF_STEPS[1:]:
        rows.append(compute_features(s, np.append(end, t + m), a, so, t + m))
    return np.array(rows)


def safe_minutes(curve, threshold: float, step: int = config.WHATIF_STEP_MIN) -> int | None:
    """Riskin eşiğe ilk ulaştığı dakika; zaten aşılmışsa 0, ufukta hiç ulaşmazsa None (TRD §3)."""
    hits = np.flatnonzero(np.asarray(curve) >= threshold)
    return int(hits[0] * step) if hits.size else None
