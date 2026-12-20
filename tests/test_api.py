"""API ve statik arayüz testleri (TRD §6)."""

import time

import pytest
from fastapi.testclient import TestClient

import config
from app.main import app
from app.schemas import ScoreResponse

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


@pytest.fixture(scope="module")
def user():
    return client.get("/api/live/users").json()[0]


def timed(call):
    tic = time.perf_counter()
    response = call()
    return response, time.perf_counter() - tic


def test_meta_lists_six_apps_and_threshold():
    body = client.get("/api/meta").json()
    assert [a["app"] for a in body["apps"]] == list(config.SANDBOX_APPS)
    assert body["threshold"] == {"default": 70, "min": 50, "max": 95}
    assert body["whatif"] == {"horizon_min": 240, "step_min": 5}


def test_live_users_and_replay_day(user):
    users = client.get("/api/live/users").json()
    assert len(users) >= 1 and {"user_id", "day_start", "day_end", "warmup", "events", "ood_share", "peak_risk"} <= set(user)
    # K-83: Canlı Akış'ın açılışı için ısınmasız, uyarısız ve eşiği geçen en az bir kullanıcı var
    assert any(not u["warmup"] and u["ood_share"] == 0 and u["peak_risk"] >= 70 for u in users)
    body = client.get(f"/api/live/{user['user_id']}").json()
    assert len(body["timeline"]["risk"]) == 145 and body["timeline"]["step_min"] == 10
    assert all(user["day_start"] <= e["start"] < user["day_end"] for e in body["events"])


def test_live_score_schema_and_latency(user):
    response, elapsed = timed(lambda: client.get(f"/api/live/{user['user_id']}/score", params={"t": user["day_end"]}))
    assert response.status_code == 200
    body = ScoreResponse.model_validate(response.json())
    assert len(body.whatif.curve) == 49 and 0 <= body.risk <= 100
    assert elapsed < 0.5


def test_sandbox_profiles_and_score_latency():
    profiles = client.get("/api/sandbox/profiles").json()
    assert [p["profile_id"] for p in profiles[:4]] == ["low", "mid", "heavy_other", "heavy_social"]
    assert all(p["short"] for p in profiles[:4])
    steps = [{"app": "YouTube", "minutes": 15}, {"app": None, "minutes": 5}, {"app": "WhatsApp", "minutes": 60}]
    response, elapsed = timed(lambda: client.post("/api/sandbox/score", json={"profile_id": "mid", "steps": steps}))
    assert response.status_code == 200 and elapsed < 0.5
    body = ScoreResponse.model_validate(response.json())
    assert body.current_app == "WhatsApp"
    start = client.post("/api/sandbox/score", json={"profile_id": "mid", "steps": []}).json()
    assert start["risk"] == profiles[1]["risk"]  # adımsız skor, profilin başlangıç riski


def test_model_summary():
    body = client.get("/api/model/summary").json()
    assert {"bic", "k", "profiles", "rationale", "stability", "data"} <= set(body)


def test_errors_are_turkish(user):
    missing = client.get("/api/live/999999")
    assert missing.status_code == 404 and "kullanıcı bulunamadı" in missing.json()["detail"]
    outside = client.get(f"/api/live/{user['user_id']}/score", params={"t": "2000-01-01T00:00:00"})
    assert outside.status_code == 422 and "oynatılan günün içinde" in outside.json()["detail"]
    bad_app = client.post("/api/sandbox/score", json={"profile_id": "low", "steps": [{"app": "TikTok", "minutes": 5}]})
    assert bad_app.status_code == 422 and "6 seçenekten biri" in bad_app.json()["detail"]
    bad_profile = client.post("/api/sandbox/score", json={"profile_id": "yok", "steps": []})
    assert bad_profile.status_code == 404 and "profil bulunamadı" in bad_profile.json()["detail"]
