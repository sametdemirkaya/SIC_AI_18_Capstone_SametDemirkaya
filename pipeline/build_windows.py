"""Kullanıcı bazlı bölme ve saatlik 24 saatlik pencereler (TRD §2, adım 7–8).

Sıra önemlidir: bölme her şeyden önce yapılır; hiçbir `fit` test kullanıcısını görmez.
Çıktı `cache/windows.csv.gz` dosyasına yazılır (repoya ve sunucuya girmez; K-63).
"""

import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

import config
from app.scoring import FEATURES, compute_features, window_indices
from pipeline.load import load_interactions

CACHE_PATH = Path(__file__).resolve().parent.parent / "cache" / "windows.csv.gz"
TEST_SIZE = 0.2


def split_users(user_ids) -> tuple[np.ndarray, np.ndarray]:
    """Kullanıcıları 80/20 böler (seed 42). Eğitim ve test kullanıcılarını sıralı döndürür."""
    users = np.unique(np.asarray(user_ids))
    splitter = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=config.SEED)
    train_idx, test_idx = next(splitter.split(users, groups=users))
    return np.sort(users[train_idx]), np.sort(users[test_idx])


def to_minutes(times: pd.Series) -> np.ndarray:
    """Yerel zaman damgalarını 1970'ten itibaren dakikaya çevirir."""
    return ((times - pd.Timestamp(0)).dt.total_seconds() / 60).to_numpy()


def user_anchors(start: np.ndarray, end: np.ndarray) -> np.ndarray:
    """İlk kayıttan ≥ 24 sa sonraki tam saatlerden son kaydın saatine kadar çapalar (ısınma dışlanır)."""
    first = np.ceil((start.min() + config.WINDOW_HOURS * 60) / 60) * 60
    last = np.ceil(end.max() / 60) * 60
    return np.arange(first, last + 1, 60.0)


def build_windows(interactions: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Bütün kullanıcılar için pencere × 6 özellik tablosu ve özet sayıları üretir."""
    train_users, test_users = split_users(interactions["user_id"])
    test_set = set(test_users.tolist())
    app_codes = interactions["app_name"].astype("category").cat.codes.to_numpy()
    social = (interactions["category"] == "social_video").to_numpy()
    start_all, end_all = to_minutes(interactions["start"]), to_minutes(interactions["end"])
    rng = np.random.default_rng(config.SEED)

    rows, empty, capped, n_calls, elapsed = [], 0, 0, 0, 0.0
    for user_id, pos in interactions.groupby("user_id", sort=True).indices.items():
        order = pos[np.argsort(start_all[pos], kind="stable")]
        start, end = start_all[order], end_all[order]
        anchors = user_anchors(start, end)
        # boş pencereler (hiç etkileşim yok) eğitime girmez (K-62)
        filled = np.array([window_indices(start, end, t).size > 0 for t in anchors], dtype=bool)
        empty += int((~filled).sum())
        anchors = anchors[filled]
        is_test = user_id in test_set
        if not is_test and anchors.size > config.MAX_ANCHORS_PER_USER:
            capped += 1
            anchors = np.sort(rng.choice(anchors, config.MAX_ANCHORS_PER_USER, replace=False))
        tic = time.perf_counter()
        for t in anchors:
            rows.append((user_id, "test" if is_test else "train", t, *compute_features(start, end, app_codes[order], social[order], t)))
        elapsed += time.perf_counter() - tic
        n_calls += anchors.size

    windows = pd.DataFrame(rows, columns=["user_id", "split", "t_min", *FEATURES])
    windows["anchor"] = pd.Timestamp(0) + pd.to_timedelta(windows["t_min"], unit="min")
    stats = {
        "train_users": len(train_users),
        "test_users": len(test_users),
        "empty_windows_dropped": empty,
        "train_users_capped": capped,
        "ms_per_window": 1000 * elapsed / max(n_calls, 1),
    }
    return windows, stats


if __name__ == "__main__":
    inter = load_interactions()
    windows, stats = build_windows(inter)
    CACHE_PATH.parent.mkdir(exist_ok=True)
    windows.to_csv(CACHE_PATH, index=False)

    span_h = inter.groupby("user_id").agg(a=("start", "min"), b=("end", "max"))
    span_h = (span_h["b"] - span_h["a"]).dt.total_seconds() / 3600
    _, test_users = split_users(inter["user_id"])
    test_span = span_h.loc[test_users]

    print(f"kullanıcı: eğitim {stats['train_users']} · test {stats['test_users']}")
    print(windows.groupby("split").agg(pencere=("user_id", "size"), kullanici=("user_id", "nunique")).to_string())
    print(f"boş pencere (atıldı): {stats['empty_windows_dropped']:,} · 168'e kırpılan eğitim kullanıcısı: {stats['train_users_capped']}")
    print(f"test kullanıcısı kaydı ≥ 24 sa: {(test_span >= 24).sum()} · ≥ 48 sa: {(test_span >= 48).sum()}")
    print(f"pencere başına özellik süresi: {stats['ms_per_window']:.3f} ms")
    print(windows[list(FEATURES)].describe().round(3).to_string())
    print(f"yazıldı: {CACHE_PATH}")
