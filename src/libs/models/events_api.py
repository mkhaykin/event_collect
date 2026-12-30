from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

type EventLevelCode = Literal[0, 1, 2, 3, 4, 5]


class EventsFilterRequestParams(BaseModel):
    hours_delta: int = Field(default=24, ge=1, le=24 * 31)
    global_date: datetime | None = None


class EventsFilterOptionsResponse(BaseModel):
    channels: list[str]
    computers: list[str]


class EventsGridRequestParams(BaseModel):
    hours_delta: int = Field(default=24, ge=1, le=24 * 31)
    global_date: datetime | None = None
    level: list[EventLevelCode] = Field(default_factory=list)
    channel: list[str] = Field(default_factory=list)
    computer: list[str] = Field(default_factory=list)
    event_id: list[int] = Field(default_factory=list)
    q: str = Field(default="", max_length=200)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=500)


class EventGridItem(BaseModel):
    event_record_id: int
    time_created: datetime
    level: int
    computer: str
    channel: str
    event_id: int
    provider_name: str
    message: str


class EventsGridResponse(BaseModel):
    date_from: datetime
    date_to: datetime
    total_count: int
    items: list[EventGridItem]


class EventDetailRequestParams(BaseModel):
    computer: str = Field(min_length=1, max_length=255)


class EventDetailResponse(EventGridItem):
    collected_at: datetime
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
