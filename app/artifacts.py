"""Açılışta artifacts/ klasörünü bir kez belleğe yükler (TRD §1). Sunucu durumsuzdur; bu veri salt okunur."""

import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np

import config
from app.scoring import APP_INDEX

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"


class Window:
    """Bir kullanıcının etkileşimleri: dakika cinsinden sıralı diziler ve uygulama adları."""

    def __init__(self, rows: list):
        rows = sorted(rows, key=lambda r: r[0])
        self.start = np.array([r[0] / 60 for r in rows], dtype=float)
        self.end = np.array([r[1] / 60 for r in rows], dtype=float)
        self.names = [r[2] for r in rows]
        self.app = np.array([APP_INDEX[n] for n in self.names], dtype=int)
        self.social = np.array([config.APP_CATEGORY[n] == "social_video" for n in self.names], dtype=bool)


@lru_cache(maxsize=1)
def load() -> dict:
    """Model, özet, canlı akış kullanıcıları ve Sandbox profilleri."""
    live = {}
    for path in sorted((ARTIFACTS / "live").glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        item["window"] = Window(item.pop("interactions"))
        live[item["user_id"]] = item
    profiles = {}
    for item in json.loads((ARTIFACTS / "profiles.json").read_text(encoding="utf-8")):
        item["window"] = Window(item.pop("interactions"))
        profiles[item["profile_id"]] = item
    return {
        "model": joblib.load(ARTIFACTS / "model.joblib"),
        "summary": json.loads((ARTIFACTS / "model_summary.json").read_text(encoding="utf-8")),
        "live": live,
        "profiles": profiles,
    }
