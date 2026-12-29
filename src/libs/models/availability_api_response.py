from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class AvailabilityDeviceItem(BaseModel):
    uid: str
    name: str
    ip: str
    status: Literal["online", "offline"]
    latency_ms: float
    packet_loss: float
    last_probe_at: datetime
    state_changed_at: datetime | None
    duration_seconds: int | None
    error_message: str


class AvailabilityDevicesResponse(BaseModel):
    date_from: datetime
    date_to: datetime
    items: list[AvailabilityDeviceItem]
