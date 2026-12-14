"""API şemaları (TRD §4). Skor yanıtı Canlı Akış ve Sandbox için aynıdır."""

from typing import Literal

from pydantic import BaseModel, Field

SandboxApp = Literal["YouTube", "Instagram", "Facebook", "Twitter", "WhatsApp", "Chrome"]


class Features(BaseModel):
    night_ratio: float
    switch_rate: float
    mean_session_min: float
    last_hour_min: float
    social_video_ratio: float
    total_min_24h: float


class WhatIf(BaseModel):
    step_min: int
    curve: list[float]


class ScoreResponse(BaseModel):
    time: str
    risk: float
    features: Features
    whatif: WhatIf
    warmup: bool
    ood: bool
    current_app: str | None


class SandboxStep(BaseModel):
    app: SandboxApp | None = None  # None: uygulama kapalı, zaman kullanım olmadan ilerler
    minutes: int = Field(gt=0, le=240)


class SandboxRequest(BaseModel):
    profile_id: str
    steps: list[SandboxStep] = Field(default_factory=list, max_length=500)
