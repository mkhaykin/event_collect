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


@dataclass(frozen=True, slots=True)
class AvailabilityDetailDbFilter:
    uid: str
    date_from: datetime
    date_to: datetime
    bucket_minutes: int | None = None


@dataclass(frozen=True, slots=True)
class DeviceSummaryResult:
    uid: str
    ip: str
    status: str
    sla_pct: float
    avg_latency_ms: float | None
    avg_packet_loss: float


@dataclass(frozen=True, slots=True)
class LatencyPointResult:
    bucket_at: datetime
    avg_latency_ms: float


@dataclass(frozen=True, slots=True)
class StateTransitionResult:
    changed_at: datetime
    status: str
    duration_seconds: int
    is_current: bool
    reason: str
