from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class EventsGridDbFilter:
    date_from: datetime
    date_to: datetime
    levels: tuple[int, ...] = ()
    channels: tuple[str, ...] = ()
    computers: tuple[str, ...] = ()
    event_ids: tuple[int, ...] = ()
    search: str = ""
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True, slots=True)
class EventGridRowResult:
    event_record_id: int
    time_created: datetime
    level: int
    computer: str
    channel: str
    event_id: int
    provider_name: str
    message: str


@dataclass(frozen=True, slots=True)
class EventDetailResult:
    event_record_id: int
    time_created: datetime
    collected_at: datetime
    level: int
    computer: str
    channel: str
    event_id: int
    provider_name: str
    message: str
    user_id: str
    process_id: int
    thread_id: int
    task: int
    opcode: int
    version: int
    collector_host: str
    script_version: str
    event_data: str
    user_data: str
    provider_guid: str
    keywords: str
    activity_id: str
    related_activity_id: str
    binary_data: str
