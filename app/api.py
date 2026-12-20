"""/api uç noktaları (TRD §4). Hata mesajları Türkçe, kibar ve eyleme yöneliktir."""

from datetime import datetime, timedelta

import numpy as np
from fastapi import APIRouter, HTTPException

import config
from app import artifacts
from app.schemas import SandboxRequest, ScoreResponse
from app.scoring import FEATURES, WHATIF_STEPS, compute_features, predict_risk, whatif_features

router = APIRouter(prefix="/api")
EPOCH = datetime(1970, 1, 1)
CATEGORY_LABELS = {"social_video": "Sosyal medya / video", "messaging": "Mesajlaşma", "browser": "Tarayıcı", "other": "Diğer"}
TO_DISPLAY = {lsapp: name for name, lsapp in config.SANDBOX_APPS.items()}


def iso(minutes: float) -> str:
    return (EPOCH + timedelta(minutes=float(minutes))).isoformat(timespec="seconds")


def display(app: str | None) -> str | None:
    """Sandbox'taki 6 uygulama kısa adıyla, diğerleri LSApp adıyla döner."""
    return TO_DISPLAY.get(app, app) if app else None


def score(start, end, social, names, t: float, warmup: bool) -> ScoreResponse:
    """t anındaki skor, 4 özellik ve devam eden uygulamanın What-If eğrisi."""
    keep = np.flatnonzero(start < t)  # t'den sonra başlayanlar henüz yaşanmadı
    start, end, social = start[keep], np.minimum(end[keep], t), social[keep]
    current = names[keep[-1]] if keep.size else None
    if current:
        X = whatif_features(start, end, social, t, current)
    else:  # hiç kullanım yok: eğri sabit kalır
        X = np.repeat(compute_features(start, end, social, t)[None, :], len(WHATIF_STEPS), axis=0)
    risk, ood = predict_risk(artifacts.load()["model"], X)
    return ScoreResponse(
        time=iso(t),
        risk=round(float(risk[0]), 1),
        features=dict(zip(FEATURES, (round(float(v), 3) for v in X[0]))),
        whatif={"step_min": config.WHATIF_STEP_MIN, "curve": [round(float(r), 1) for r in risk]},
        warmup=warmup,
        ood=bool(ood[0]),
        current_app=display(current),
    )


def get_user(user_id: int) -> dict:
    user = artifacts.load()["live"].get(user_id)
    if user is None:
        raise HTTPException(404, "Bu kullanıcı bulunamadı. Lütfen listeden bir test kullanıcısı seçin.")
    return user


@router.get("/meta")
def meta() -> dict:
    return {
        "threshold": {"default": config.THRESHOLD_DEFAULT, "min": config.THRESHOLD_MIN, "max": config.THRESHOLD_MAX},
        "whatif": {"horizon_min": config.WHATIF_HORIZON_MIN, "step_min": config.WHATIF_STEP_MIN},
        "apps": [
            {"app": name, "category": config.APP_CATEGORY[lsapp], "category_label": CATEGORY_LABELS[config.APP_CATEGORY[lsapp]]}
            for name, lsapp in config.SANDBOX_APPS.items()
        ],
        "bands": {"offset": config.BAND_OFFSET, "rule": "düşük < eşik − 20 ≤ orta < eşik ≤ yüksek"},
    }


@router.get("/live/users")
def live_users() -> list[dict]:
    return [
        {"user_id": u["user_id"], "day_start": iso(u["day_start"] / 60), "day_end": iso(u["day_end"] / 60),
         "warmup": u["warmup"], "events": u["events"], "ood_share": u["ood_share"], "peak_risk": max(u["timeline"]["risk"])}
        for u in artifacts.load()["live"].values()
    ]


@router.get("/live/{user_id}")
def live_user(user_id: int) -> dict:
    user = get_user(user_id)
    w, day_start = user["window"], user["day_start"] / 60
    return {
        "user_id": user_id,
        "warmup": user["warmup"],
        "day_start": iso(day_start),
        "day_end": iso(user["day_end"] / 60),
        "events": [
            {"start": iso(s), "end": iso(e), "app": display(n), "minutes": round(float(e - s), 2)}
            for s, e, n in zip(w.start, w.end, w.names) if s >= day_start
        ],
        "timeline": {"start": iso(day_start), **user["timeline"]},
    }


@router.get("/live/{user_id}/score", response_model=ScoreResponse)
def live_score(user_id: int, t: str) -> ScoreResponse:
    user = get_user(user_id)
    lo, hi = user["day_start"] / 60, user["day_end"] / 60
    try:
        t_min = (datetime.fromisoformat(t) - EPOCH).total_seconds() / 60
    except ValueError:
        raise HTTPException(422, "Zaman biçimi anlaşılamadı. Örnek: 2018-01-17T21:40:00")
    if not lo <= t_min <= hi:
        raise HTTPException(422, f"Zaman, oynatılan günün içinde olmalı: {iso(lo)} – {iso(hi)}.")
    w = user["window"]
    warmup = t_min - config.WINDOW_HOURS * 60 < user["first_record"] / 60
    return score(w.start, w.end, w.social, w.names, t_min, warmup)


@router.get("/sandbox/profiles")
def sandbox_profiles() -> list[dict]:
    data = artifacts.load()
    profiles = [
        {"profile_id": p["profile_id"], "label": p["label"], "short": p["short"], "kind": "profile", "risk": p["risk"],
         "time": iso(p["anchor"] / 60)}
        for p in data["profiles"].values()
    ]
    users = [
        {"profile_id": f"user-{u['user_id']}", "label": f"Test kullanıcısı {u['user_id']}", "kind": "user",
         "risk": u["timeline"]["risk"][-1], "time": iso(u["day_end"] / 60)}
        for u in data["live"].values()
    ]
    return profiles + users


@router.post("/sandbox/score", response_model=ScoreResponse)
def sandbox_score(request: SandboxRequest) -> ScoreResponse:
    data = artifacts.load()
    if request.profile_id.startswith("user-") and request.profile_id[5:].isdigit():
        user = data["live"].get(int(request.profile_id[5:]))
        base, t0 = (user["window"], user["day_end"] / 60) if user else (None, None)
    else:
        profile = data["profiles"].get(request.profile_id)
        base, t0 = (profile["window"], profile["anchor"] / 60) if profile else (None, None)
    if base is None:
        raise HTTPException(404, "Bu profil bulunamadı. Lütfen listeden bir başlangıç profili seçin.")

    keep = base.start < t0  # profil penceresi t0'da biter
    starts, ends = list(base.start[keep]), list(np.minimum(base.end[keep], t0))
    names = [n for n, k in zip(base.names, keep) if k]
    cursor = t0
    for step in request.steps:  # her adım açık uygulamanın kullanımı; uygulama yoksa yalnızca zaman geçer
        if step.app:
            starts.append(cursor)
            ends.append(cursor + step.minutes)
            names.append(config.SANDBOX_APPS[step.app])
        cursor += step.minutes
    w = artifacts.Window([[s * 60, e * 60, n] for s, e, n in zip(starts, ends, names)])
    return score(w.start, w.end, w.social, w.names, cursor, warmup=False)


@router.get("/model/summary")
def model_summary() -> dict:
    return artifacts.load()["summary"]
