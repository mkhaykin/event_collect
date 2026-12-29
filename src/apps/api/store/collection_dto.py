from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class CollectionDbFilter:
    date_from: datetime
    date_to: datetime
    statuses: tuple[int, ...] = ()
    device_uids: tuple[str, ...] = ()
    search: str = ""
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True, slots=True)
class CollectionRowResult:
    device_uid: str
    device_ip: str
    is_success: bool
    error_message: str
    started_at: datetime
    finished_at: datetime
    collected_rows: int
    collected_bytes: int


@dataclass(frozen=True, slots=True)
class CollectionDetailResult:
    device_uid: str
    device_ip: str
    is_success: bool
    error_message: str
    started_at: datetime
    finished_at: datetime
    collected_rows: int
    collected_bytes: int
    payload: str
