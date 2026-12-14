"""What-If ve güvenli süre (TRD §3, §6). K-16 ortalama düzeyde sınanır (K-68)."""

import numpy as np
import pytest

import config
from app import artifacts
from app.scoring import FEATURES, WHATIF_STEPS, compute_features, predict_risk, safe_minutes, whatif_features


def test_safe_minutes_rules():
    assert safe_minutes([80, 85, 90], 70) == 0  # zaten aşılmış
    assert safe_minutes([10, 30, 60, 71, 50], 70) == 15  # ilk aşım (sonra düşse bile)
    assert safe_minutes([10, 20, 30], 70) is None  # ufukta ulaşılmıyor → arayüz "> 4 sa"
    assert safe_minutes([10, 69.9, 70.0], 70) == 10  # eşik dahil


def test_threshold_change_is_consistent():
    curve = [5, 20, 40, 55, 65, 80, 90]
    results = [safe_minutes(curve, th) for th in (50, 60, 70, 95)]
    assert results == [15, 20, 25, None]  # eşik yükseldikçe güvenli süre azalmaz


@pytest.fixture(scope="module")
def data():
    return artifacts.load()


def test_curve_has_49_points_and_starts_at_current_score(data):
    user = next(iter(data["live"].values()))
    w, t = user["window"], user["day_end"] / 60
    keep = w.start < t
    s, e, so = w.start[keep], np.minimum(w.end[keep], t), w.social[keep]
    X = whatif_features(s, e, so, t, "YouTube")
    assert X.shape == (len(WHATIF_STEPS), len(FEATURES)) and len(WHATIF_STEPS) == 49
    assert np.allclose(X[0], compute_features(s, e, so, t))
    risk, _ = predict_risk(data["model"], X)
    assert ((risk >= 0) & (risk <= 100)).all()


def test_total_never_decreases_while_usage_continues(data):
    # K-78: pencere kaysa da düşen eski kullanım ≤ eklenen kullanım; toplam azalmaz
    total = FEATURES.index("total_min_24h")
    for user in data["live"].values():
        w, t = user["window"], user["day_end"] / 60
        keep = w.start < t
        X = whatif_features(w.start[keep], np.minimum(w.end[keep], t), w.social[keep], t, "WhatsApp Messenger")
        assert (np.diff(X[:, total]) >= -1e-9).all(), user["user_id"]


def mean_curves(data, apps):
    """Her canlı akış kullanıcısının günün sonundaki penceresinde, her uygulama için ortalama What-If eğrisi."""
    curves = {app: [] for app in apps}
    for user in data["live"].values():
        w, t = user["window"], user["day_end"] / 60
        keep = w.start < t
        s, e, so = w.start[keep], np.minimum(w.end[keep], t), w.social[keep]
        for app in apps:
            risk, _ = predict_risk(data["model"], whatif_features(s, e, so, t, config.SANDBOX_APPS[app]))
            curves[app].append(risk)
    return {app: np.mean(c, axis=0) for app, c in curves.items()}


def test_social_video_raises_risk_faster_on_average(data):
    # K-16 (ortalama düzeyde, K-68): sosyal medya/video eğrisi mesajlaşma ve tarayıcının üstünde
    mean = mean_curves(data, ["YouTube", "Instagram", "WhatsApp", "Chrome"])
    for m in (60, 120, 240):
        i = m // config.WHATIF_STEP_MIN
        for social in ("YouTube", "Instagram"):
            for other in ("WhatsApp", "Chrome"):
                assert mean[social][i] > mean[other][i], (m, social, other)
