from datetime import datetime, timezone

from pydantic import BaseModel, computed_field

from libs.models.event_level import EventLevel


class EventItem(BaseModel):
    """
    {
        "time": "09:42",
        "level": "Предупреждение",
        "badge_color": "sky",
        "msg": "PC-201: Обогащение чекпоинта восстановлено из ClickHouse",
    },
    """

    timestamp: int
    level: int
    host: str
    ip: str
    msg: str


class BackendRecentEventsResponse(BaseModel):
    events: list[EventItem]


class EventItemContext(BaseModel):
    timestamp: int
    level: EventLevel
    host: str
    ip: str
    msg: str

    @computed_field
    def time(self) -> str:
        dt = datetime.fromtimestamp(self.timestamp, tz=timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    @computed_field
    def level_info(self) -> str:
        return self.level.name

    @computed_field
    def badge_color(self) -> str:
        return self.level.badge_color


class RecentEventsContext(BaseModel):
    events: list[EventItemContext]
    header: list[str] = [
        "time",
        "level",
        "host",
        "ip",
        "msg",
        "badge_color",
    ]
