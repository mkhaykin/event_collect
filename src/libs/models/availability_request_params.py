from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AvailabilityRequestParams(BaseModel):
    hours_delta: int = Field(ge=1, le=24 * 31)
    global_date: datetime | None = None
    status: list[Literal["online", "offline"]] = Field(default_factory=list)
    q: str = Field(default="", max_length=200)
    sort_by: Literal["uid", "status", "latency_ms"] = "status"
    sort_dir: Literal["asc", "desc"] = "asc"
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=500)


class AvailabilityDetailRequestParams(BaseModel):
    hours_delta: int = Field(ge=1, le=24 * 31)
    global_date: datetime | None = None
    device_uid: str
