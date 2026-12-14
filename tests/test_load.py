"""Veri yükleme ve etkileşim birleştirme testleri (TRD §6)."""

import pandas as pd
import pytest

import config
from pipeline.load import build_interactions, clean_events, load_interactions, load_raw


def make_events(rows):
    """(user_id, 'HH:MM:SS', app, event) satırlarından sıralı olay tablosu kurar."""
    df = pd.DataFrame(rows, columns=["user_id", "time", "app_name", "event_type"])
    df["timestamp"] = pd.to_datetime("2018-01-16 " + df.pop("time"))
    return df


def test_gap_of_exactly_one_minute_does_not_split():
    # notebook kuralı: yalnızca 1 dakikadan FAZLA boşluk yeni etkileşim başlatır (K-56)
    events = make_events([
        (0, "10:00:00", "Chrome", "Opened"),
        (0, "10:01:00", "Chrome", "Opened"),
        (0, "10:02:01", "Chrome", "Opened"),
    ])
    inter = build_interactions(events)
    assert len(inter) == 2
    assert inter["duration_min"].tolist() == [1.0, 0.0]


def test_app_and_user_change_split_interactions():
    events = make_events([
        (0, "10:00:00", "Chrome", "Opened"),
        (0, "10:00:10", "WhatsApp", "Opened"),
        (1, "10:00:20", "WhatsApp", "Opened"),
    ])
    inter = build_interactions(events)
    assert inter["app_name"].tolist() == ["Chrome", "WhatsApp", "WhatsApp"]
    assert inter["session_id"].nunique() == 2  # kullanıcı değişimi yeni oturum


def test_session_splits_after_five_minute_gap():
    events = make_events([
        (0, "10:00:00", "Chrome", "Opened"),
        (0, "10:05:00", "WhatsApp", "Opened"),  # tam 5 dk: aynı oturum
        (0, "10:10:01", "Chrome", "Opened"),  # 5 dk'dan fazla: yeni oturum
    ])
    assert build_interactions(events)["session_id"].factorize()[0].tolist() == [0, 0, 1]


def test_long_interaction_is_clipped_to_sixty_minutes():
    events = make_events([
        (0, "10:00:00", "YouTube", "Opened"),
        (0, "10:00:30", "YouTube", "User Interaction"),
        (0, "11:30:00", "YouTube", "Closed"),
    ])
    row = build_interactions(events).iloc[0]
    assert row["duration_min"] == 60.0 and row["clipped"]
    assert row["end"] == pd.Timestamp("2018-01-16 11:00:00")


def test_sandbox_apps_have_expected_categories():
    # TRD §2 adım 6: Sandbox'taki 6 uygulama
    expected = {
        "YouTube": "social_video", "Instagram": "social_video", "Facebook": "social_video",
        "Twitter": "social_video", "WhatsApp Messenger": "messaging", "Google Chrome": "browser",
    }
    assert {app: config.APP_CATEGORY[app] for app in expected} == expected
    assert set(config.APP_CATEGORY.values()) == {"social_video", "messaging", "browser", "other"}


def test_clean_events_shifts_to_local_time():
    raw = pd.DataFrame({
        "user_id": [0], "session_id": [1], "timestamp": ["2018-01-16 09:00:00"],
        "app_name": ["Chrome"], "event_type": ["Opened"],
    })
    shifted = clean_events(raw)["timestamp"].iloc[0]
    assert shifted == pd.Timestamp("2018-01-16 09:00:00") + pd.Timedelta(hours=config.TZ_OFFSET_HOURS)


@pytest.fixture(scope="module")
def raw():
    return load_raw()


@pytest.mark.slow
def test_raw_archive_shape_and_first_row(raw):
    assert len(raw) == 3_658_589
    assert raw["user_id"].nunique() == 292
    assert raw["app_name"].nunique() == 87
    first = raw.iloc[0]
    assert (first["user_id"], first["session_id"], first["timestamp"]) == (0, 1, "2018-01-16 06:01:05")
    assert first["app_name"].startswith("Minesweeper")


@pytest.mark.slow
def test_broken_events_dropped_and_counts_match_notebook(raw):
    events = clean_events(raw)
    assert "Broken" not in set(events["event_type"])
    assert len(events) == len(raw) - 4_485
    inter = build_interactions(events)
    # notebook (Broken dahil) 599.635 / 33.220 verir; fark yalnızca Broken atılmasından gelir
    assert len(inter) == 599_607
    assert inter["session_id"].nunique() == 33_225


@pytest.mark.slow
def test_category_map_covers_all_87_apps(raw):
    apps = set(raw["app_name"])
    assert len(apps) == 87
    assert apps == set(config.APP_CATEGORY)
    assert load_interactions()["category"].notna().all()
