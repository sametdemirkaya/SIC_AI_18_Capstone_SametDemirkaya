"""4 dakika tabanlı özelliğin elle hesaplanmış örneklerle testi (TRD §2, §6; K-78)."""

import time

import numpy as np
import pytest

from app.scoring import FEATURES, compute_features

DAY = 24 * 60


def at(day, hh, mm=0):
    """Gün ve yerel saatten dakika cinsinden zaman üretir."""
    return day * DAY + hh * 60 + mm


def features(rows, t):
    """(başlangıç, bitiş, sosyal_video) satırlarından özellik sözlüğü döndürür."""
    rows = sorted(rows)
    start, end, social = (np.array(col) for col in zip(*rows))
    return dict(zip(FEATURES, compute_features(start, end, social.astype(bool), t)))


def test_hand_computed_window():
    t = at(10, 10)  # pencere: 9. gün 10:00 → 10. gün 10:00
    f = features([
        (at(9, 9, 30), at(9, 10, 30), True),  # kenara taşıyor: içeride 30 dk
        (at(10, 1), at(10, 1, 20), False),  # gece, 20 dk
        (at(10, 1, 22), at(10, 1, 22), True),  # süresi 0: dakika eklemez, oturumu uzatır
        (at(10, 9, 30), at(10, 9, 50), True),  # 20 dk
    ], t)
    assert f["total_min_24h"] == pytest.approx(70)
    assert f["night_min"] == pytest.approx(20)
    assert f["social_video_min"] == pytest.approx(50)
    # oturumlar: 30 dk · 01:00–01:22 = 22 dk · 20 dk
    assert f["mean_session_min"] == pytest.approx(24)


def test_night_interval_across_midnight():
    f = features([(at(10, 23, 50), at(11, 0, 10), False)], at(11, 3))
    assert f["night_min"] == pytest.approx(10)
    f = features([(at(11, 5, 50), at(11, 6, 10), False)], at(11, 7))
    assert f["night_min"] == pytest.approx(10)


def test_empty_window_is_all_zero():
    # yalnızca pencere başlangıcında biten ve sonrasında başlayan etkileşimler var
    f = features([(at(9, 9), at(9, 10), True), (at(10, 10), at(10, 11), True)], at(10, 10))
    assert all(v == 0 for v in f.values())


def test_short_gap_keeps_session_and_long_gap_splits():
    t = at(5, 12)
    same = features([(at(5, 10), at(5, 10, 10), False), (at(5, 10, 15), at(5, 10, 25), False)], t)
    assert same["mean_session_min"] == pytest.approx(25)  # ara 5 dk: tek oturum, 10:00–10:25
    split = features([(at(5, 10), at(5, 10, 10), False), (at(5, 10, 16), at(5, 10, 26), False)], t)
    assert split["mean_session_min"] == pytest.approx(10)  # ara > 5 dk: iki oturum


def test_added_usage_does_not_dilute_other_features():
    # K-78: oran yok; mesajlaşma eklemek sosyal medya ve gece dakikasını küçültmez
    base = [(at(3, 1), at(3, 1, 30), True), (at(3, 12), at(3, 12, 40), True)]
    before = features(base, at(3, 20))
    after = features(base + [(at(3, 18), at(3, 19, 30), False)], at(3, 20))
    assert after["social_video_min"] == before["social_video_min"] == pytest.approx(70)
    assert after["night_min"] == before["night_min"] == pytest.approx(30)
    assert after["total_min_24h"] == pytest.approx(before["total_min_24h"] + 90)


def test_feature_computation_is_under_5_ms():
    rng = np.random.default_rng(0)
    start = np.sort(rng.uniform(0, 10 * DAY, 3000))
    end = start + rng.uniform(0, 30, start.size)
    social = rng.random(start.size) < 0.3
    anchors = np.linspace(2 * DAY, 10 * DAY, 500)
    tic = time.perf_counter()
    for t in anchors:
        compute_features(start, end, social, t)
    assert (time.perf_counter() - tic) / anchors.size < 0.005
