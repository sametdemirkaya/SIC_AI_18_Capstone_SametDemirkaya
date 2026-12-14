"""LSApp verisini okur; etkileşimleri birleştirir, oturumlaştırır, yerel saate çevirir ve kategorilere ayırır (TRD §2, adım 1–6)."""

import tarfile
from pathlib import Path

import pandas as pd

import config

DATA_PATH = Path(__file__).resolve().parent.parent / "LSApp-main" / "lsapp.tsv.gz"

INTERACTION_GAP = pd.Timedelta(minutes=1)  # notebook kuralı: boşluk > 1 dk ve Opened (K-56)
SESSION_GAP = pd.Timedelta(minutes=5)  # notebook kuralı: boşluk > 5 dk ve Opened
MAX_INTERACTION_MIN = 60.0  # daha uzun etkileşimler kırpılır (kapanış kaydı eksik varsayımı)


def load_raw(path: Path = DATA_PATH) -> pd.DataFrame:
    """Arşivdeki lsapp.tsv üyesini doğrudan okur; tar başlığı ve dolgu satırları sorun olmaz."""
    with tarfile.open(path, "r:gz") as archive:
        with archive.extractfile("lsapp.tsv") as f:
            return pd.read_csv(f, sep="\t", dtype={"app_name": "string", "event_type": "string"})


def clean_events(raw: pd.DataFrame) -> pd.DataFrame:
    """Broken olaylarını atar, zamanı yerel saate çevirir ve kullanıcı + zaman sırasına dizer (kararlı)."""
    events = raw.loc[raw["event_type"] != "Broken", ["user_id", "timestamp", "app_name", "event_type"]].copy()
    events["timestamp"] = pd.to_datetime(events["timestamp"], format="%Y-%m-%d %H:%M:%S") + pd.Timedelta(
        hours=config.TZ_OFFSET_HOURS
    )
    return events.sort_values(["user_id", "timestamp"], kind="stable").reset_index(drop=True)


def build_interactions(events: pd.DataFrame) -> pd.DataFrame:
    """Olayları etkileşimlere birleştirir ve her etkileşime oturum kimliği verir."""
    gap = events["timestamp"].diff()
    opened = events["event_type"] == "Opened"
    new_user = events["user_id"] != events["user_id"].shift()
    new_app = events["app_name"] != events["app_name"].shift()

    interaction_id = (((gap > INTERACTION_GAP) & opened) | new_app | new_user).cumsum()
    session_id = (((gap > SESSION_GAP) & opened) | new_user).cumsum()

    grouped = events.assign(interaction_id=interaction_id, session_id=session_id).groupby(
        "interaction_id", sort=False
    )
    interactions = grouped.agg(
        user_id=("user_id", "first"),
        app_name=("app_name", "first"),
        session_id=("session_id", "first"),
        start=("timestamp", "first"),
        last_event=("timestamp", "last"),
    ).reset_index(drop=True)

    raw_min = (interactions["last_event"] - interactions["start"]).dt.total_seconds() / 60
    interactions["clipped"] = raw_min > MAX_INTERACTION_MIN
    interactions["duration_min"] = raw_min.clip(upper=MAX_INTERACTION_MIN)
    interactions["end"] = interactions["start"] + pd.to_timedelta(interactions["duration_min"], unit="min")
    return interactions.drop(columns="last_event")[
        ["user_id", "session_id", "app_name", "start", "end", "duration_min", "clipped"]
    ]


def load_interactions(path: Path = DATA_PATH) -> pd.DataFrame:
    """Ham veriden etkileşim tablosuna kadar tüm adımları çalıştırır; her etkileşime kategori ekler."""
    interactions = build_interactions(clean_events(load_raw(path)))
    interactions["category"] = interactions["app_name"].map(config.APP_CATEGORY)
    return interactions


if __name__ == "__main__":
    raw = load_raw()
    events = clean_events(raw)
    inter = build_interactions(events)
    print(f"ham satır: {len(raw):,} · kullanıcı: {raw['user_id'].nunique()} · uygulama: {raw['app_name'].nunique()}")
    print(f"Broken dışı olay: {len(events):,}")
    print(f"etkileşim: {len(inter):,} · oturum: {inter['session_id'].nunique():,}")
    print(f"60 dk'da kırpılan: {inter['clipped'].sum():,} ({inter['clipped'].mean():.2%})")
    print(f"süresi 0 olan: {(inter['duration_min'] == 0).sum():,}")
