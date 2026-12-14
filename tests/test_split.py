"""Kullanıcı bazlı bölme, pencere kuralları ve meta.json sızıntı kontrolü (TRD §6)."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

import config
from pipeline.build_windows import build_windows, split_users


def test_split_is_disjoint_complete_and_deterministic():
    users = np.arange(292)
    train, test = split_users(users)
    assert set(train).isdisjoint(test)
    assert set(train) | set(test) == set(users)
    assert len(test) == 59  # ⌈0,2 × 292⌉
    again_train, again_test = split_users(users)
    assert np.array_equal(train, again_train) and np.array_equal(test, again_test)


def synthetic_interactions(n_users=10, days=12):
    """Her kullanıcı için saatte bir 10 dk'lık etkileşim; 4. günde 2 günlük kayıt boşluğu."""
    rows = []
    base = pd.Timestamp("2018-01-01")
    for user in range(n_users):
        for hour in range(days * 24):
            if 4 * 24 <= hour < 6 * 24:
                continue  # boşluk: bu sürede pencereler boş kalabilir
            start = base + pd.Timedelta(hours=hour)
            rows.append((user, "YouTube", "social_video", start, start + pd.Timedelta(minutes=10)))
    return pd.DataFrame(rows, columns=["user_id", "app_name", "category", "start", "end"])


def test_windows_respect_split_warmup_cap_and_empty_rule():
    inter = synthetic_interactions()
    windows, stats = build_windows(inter)
    train_users, test_users = split_users(inter["user_id"])

    by_split = windows.groupby("split")["user_id"].unique()
    assert set(by_split["train"]) == set(train_users)
    assert set(by_split["test"]) == set(test_users)

    first = inter.groupby("user_id")["start"].min()
    warmup_ok = windows["anchor"] >= windows["user_id"].map(first) + pd.Timedelta(hours=config.WINDOW_HOURS)
    assert warmup_ok.all()

    per_user = windows.groupby(["split", "user_id"]).size()
    assert (per_user["train"] == config.MAX_ANCHORS_PER_USER).all()  # kayıt uzun: hepsi kırpılır
    assert (per_user["test"] > config.MAX_ANCHORS_PER_USER).all()  # testte sınır yok

    assert stats["empty_windows_dropped"] > 0
    assert (windows["total_min_24h"] > 0).all()


def test_meta_fit_users_are_training_users_only():
    """0 sızıntı: dönüştürücü ve GMM'nin eğitildiği kullanıcılar yalnızca eğitim kullanıcılarıdır."""
    meta = json.loads((Path(__file__).resolve().parent.parent / "artifacts" / "meta.json").read_text(encoding="utf-8"))
    train, test, fit = set(meta["train_users"]), set(meta["test_users"]), set(meta["fit_users"])
    assert train.isdisjoint(test)
    assert len(train) + len(test) == 292
    assert fit <= train and fit.isdisjoint(test)
    again_train, again_test = split_users(sorted(train | test))
    assert set(again_train) == train and set(again_test) == test
