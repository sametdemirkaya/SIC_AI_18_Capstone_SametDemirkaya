"""Sandbox davranış testleri test kullanıcılarında (TRD §3, §6; K-79, K-80, K-81).

Seçim aynı ölçütlerle eğitim kullanıcılarında yapıldı; burada eğitimde görülmemiş 53 test kullanıcısının
replay günü saatlik çapalarla sınanır.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from app import artifacts
from app.scoring import FEATURES, predict_risk
from pipeline import behavior

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"


@pytest.fixture(scope="module")
def metrics():
    data = artifacts.load()
    totals, curves = [], []
    for user in data["live"].values():
        w, first = user["window"], user["first_record"] / 60
        for t in np.arange(user["day_start"] / 60, user["day_end"] / 60, 60.0):
            if t - 24 * 60 < first:
                continue  # ısınma: pencere henüz 24 saat değil
            total, X = behavior.anchor_features(w.start, w.end, w.social, t)
            totals.append(total)
            curves.append(X)
    curves = np.array(curves)
    risk, _ = predict_risk(data["model"], curves.reshape(-1, len(FEATURES)))
    risk = risk.reshape(curves.shape[:3])
    return behavior.measure(np.array(totals), risk[:, 0], risk[:, 1])


@pytest.mark.parametrize("name", list(behavior.LIMITS))
def test_behavior_on_test_users(metrics, name):
    op, limit, label = behavior.LIMITS[name]
    assert name not in behavior.failures(metrics), f"{label}: {metrics[name]:.3f} (sınır {op} {limit})"


def test_enough_anchors_in_every_group(metrics):
    groups = metrics["anchors"]
    assert groups["all"] >= 500 and min(groups["light"], groups["ordinary"], groups["heavy"]) >= 50, groups


def test_selection_used_training_users_only():
    """Seçim ölçütleri eğitimde hesaplandı ve seçilen aday bütün testleri geçti (K-79)."""
    summary = json.loads((ARTIFACTS / "model_summary.json").read_text(encoding="utf-8"))
    assert behavior.failures(summary["behavior_train"]) == []
    key = ("covariance", "reg_covar", "k")
    chosen = next(c for c in summary["candidates"] if all(c[f] == summary[f] for f in key))
    assert chosen["failed"] == []


def test_profiles_fall_in_their_usage_ranges():
    profiles = {p["profile_id"]: p for p in artifacts.load()["profiles"].values()}
    assert profiles["low"]["total_min"] < 60
    assert 120 <= profiles["mid"]["total_min"] < 240
    assert profiles["heavy_other"]["total_min"] > 360 and profiles["heavy_social"]["total_min"] > 360
    # aynı yoğunlukta sosyal medya ağırlıklı gün riskli, az sosyal gün değil (Sandbox anlatısı)
    assert profiles["heavy_social"]["risk"] >= 70 > profiles["heavy_other"]["risk"]


def test_live_timelines_have_no_sudden_jumps():
    """K-84: gece özelliği varken sıfır gece dakikasında 0 → 91 sıçrama vardı; 10 dk'lık adımda 30 puandan büyük sıçrama olmamalı."""
    for user in artifacts.load()["live"].values():
        step = np.abs(np.diff(user["timeline"]["risk"]))
        assert step.max() < 30, f"kullanıcı {user['user_id']}: {step.max():.1f} puan"
