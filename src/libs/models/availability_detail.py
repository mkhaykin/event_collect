from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class AvailabilityLatencyPoint(BaseModel):
    bucket_at: datetime
    avg_latency_ms: float | None


class AvailabilityTransitionItem(BaseModel):
    changed_at: datetime
    status: Literal["online", "offline"]
    duration_seconds: int
    is_current: bool
    reason: str


class AvailabilityDetailResponse(BaseModel):
    uid: str
    name: str
    ip: str
    status: Literal["online", "offline"]
    sla_pct: float
    avg_latency_ms: float | None
    avg_packet_loss: float
    latency_points: list[AvailabilityLatencyPoint]
    transitions: list[AvailabilityTransitionItem]
