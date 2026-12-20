"""Model artefaktları: BIC seçimi, yüksek risk bileşeni, kararlılık, risk aralığı ve ood (TRD §6)."""

import json
from pathlib import Path

import joblib
import numpy as np
import pytest
import sklearn

from app.scoring import FEATURES, predict_risk

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"


@pytest.fixture(scope="module")
def model():
    return joblib.load(ARTIFACTS / "model.joblib")


@pytest.fixture(scope="module")
def summary():
    return json.loads((ARTIFACTS / "model_summary.json").read_text(encoding="utf-8"))


def test_artifacts_load_and_fit_in_budget(model):
    assert tuple(model["features"]) == FEATURES
    total = sum(f.stat().st_size for f in ARTIFACTS.rglob("*") if f.is_file())
    assert total < 10 * 1024 * 1024


def test_versions_match_server_pins():
    meta = json.loads((ARTIFACTS / "meta.json").read_text(encoding="utf-8"))
    pins = dict(line.strip().split("==") for line in (ARTIFACTS.parent / "requirements.txt").read_text().splitlines() if "==" in line)
    assert meta["versions"]["scikit-learn"] == pins["scikit-learn"] == sklearn.__version__
    assert meta["versions"]["numpy"] == pins["numpy"] == np.__version__


def test_chosen_candidate_is_bic_minimum_among_passing(summary, model):
    """K-79: davranış testlerini geçen adaylar arasında BIC en düşük olan (kararlılık ilk denemede geçtiyse)."""
    passing = [c for c in summary["candidates"] if not c["failed"]]
    best = min(passing, key=lambda c: c["bic"])
    if len(summary["stability"]["attempts"]) == 1:
        chosen = (summary["covariance"], summary["reg_covar"], summary["k"])
        assert chosen == (best["covariance"], best["reg_covar"], best["k"])
    assert model["gmm"].n_components == summary["k"] and model["gmm"].covariance_type == summary["covariance"]
    assert model["temperature"] == summary["temperature"] == 2.0


def test_high_component_has_largest_risk_index(summary, model):
    high = int(np.argmax(model["gmm"].means_.mean(axis=1)))
    assert model["high"] == summary["high_component"] == high
    assert [p["component"] for p in summary["profiles"] if p["high_risk"]] == [high]


def test_stability_meets_threshold(summary):
    stab = summary["stability"]
    assert len(stab["pairs"]) == 10
    assert stab["score"] == pytest.approx(np.mean(stab["pairs"]))
    assert stab["score"] >= 0.80


def test_risk_is_bounded_and_orders_profiles(summary, model):
    profiles = sorted(summary["profiles"], key=lambda p: p["risk_index"])
    X = np.array([[p["raw_means"][f] for f in FEATURES] for p in profiles])
    risk, _ = predict_risk(model, X)
    assert ((risk >= 0) & (risk <= 100)).all()
    assert risk[-1] > risk[0]  # yüksek risk profilinin ortalaması, en düşük profilden riskli


def test_ood_flag(summary, model):
    typical = [summary["overall_raw_means"][f] for f in FEATURES]
    extreme = typical.copy()
    extreme[FEATURES.index("mean_session_min")] = 1000.0
    _, ood = predict_risk(model, np.array([typical, extreme]))
    assert ood.tolist() == [False, True]


def test_rationale_matches_template_and_language(summary):
    """Gerekçe metni onaylı şablonun çıktısıyla aynıdır ve yasak kelime içermez (K-67, K-75)."""
    from pipeline.train import rationale

    text = rationale(summary["profiles"], summary["high_component"], summary["overall_raw_means"])
    assert summary["rationale"] == text
    assert "teşhis" not in text.lower()
