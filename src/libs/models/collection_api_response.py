from datetime import datetime

from pydantic import BaseModel


class CollectionItem(BaseModel):
    device_uid: str
    device_ip: str
    is_success: bool
    error_message: str
    started_at: datetime
    finished_at: datetime
    collected_rows: int
    collected_bytes: int


class CollectionResponse(BaseModel):
    date_from: datetime
    date_to: datetime
    total_count: int
    items: list[CollectionItem]


class CollectionFilterOptionsResponse(BaseModel):
    devices: list[str]
