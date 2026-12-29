from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CollectionRequestParams(BaseModel):
    hours_delta: int = Field(default=24, ge=1, le=24 * 31)
    global_date: datetime | None = None
    is_success: list[Literal[0, 1]] = Field(default_factory=list)
    device_uid: list[str] = Field(default_factory=list)
    q: str = Field(default="", max_length=200)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=500)


class CollectionFilterRequestParams(BaseModel):
    hours_delta: int = Field(default=24, ge=1, le=24 * 31)
    global_date: datetime | None = None
