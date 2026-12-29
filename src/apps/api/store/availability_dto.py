from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class AvailabilityDbFilter:
    date_from: datetime
    date_to: datetime
    statuses: tuple[str, ...] = ()
    search: str = ""
    sort_by: str = "status"
    sort_dir: str = "ASC"
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True, slots=True)
class AvailabilityRowResult:
    uid: str
    name: str
    ip: str
    status: str
    latency_ms: float
    packet_loss: float
    last_probe_at: datetime
    state_changed_at: datetime | None
    duration_seconds: int | None
    error_message: str
