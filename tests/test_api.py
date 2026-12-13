"""API ve statik arayüz testleri (TRD §6)."""

from fastapi.testclient import TestClient

import config
from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_page_is_served_in_turkish():
    response = client.get("/")
    assert response.status_code == 200
    assert '<html lang="tr">' in response.text


def test_static_assets_are_served():
    assert client.get("/static/styles.css").status_code == 200
    assert client.get("/static/vendor/chart.umd.min.js").status_code == 200


def test_default_threshold_is_within_range():
    assert config.THRESHOLD_MIN <= config.THRESHOLD_DEFAULT <= config.THRESHOLD_MAX
