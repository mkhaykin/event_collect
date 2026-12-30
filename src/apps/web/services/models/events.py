import json

from pydantic import BaseModel, ConfigDict, Field, computed_field

from libs.models.events_api import EventDetailResponse, EventGridItem

_LEVEL_META: dict[int, tuple[str, str]] = {
    1: ("Critical", "rose"),
    2: ("Error", "rose"),
    3: ("Warning", "amber"),
    4: ("Info", "sky"),
    0: ("Info", "sky"),
    5: ("Verbose", "slate"),
}


def _format_json_or_raw(raw: str) -> str:
    stripped = raw.strip()
    if not stripped:
        return "{}"
    try:
        parsed = json.loads(stripped)
    except ValueError:
        return raw
    return json.dumps(parsed, ensure_ascii=False, indent=2)


class FilterOption(BaseModel):
    value: str
    label: str


class EventsFilterOptions(BaseModel):
    levels: list[FilterOption]
    channels: list[FilterOption]
    computers: list[FilterOption]


class EventRowContext(EventGridItem):
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    def time_created_text(self) -> str:
        return self.time_created.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

    @computed_field
    def level_label(self) -> str:
        return _LEVEL_META.get(self.level, ("Info", "sky"))[0]

    @computed_field
    def level_color(self) -> str:
        return _LEVEL_META.get(self.level, ("Info", "sky"))[1]


class EventsGridContext(BaseModel):
    events: list[EventRowContext] = Field(default_factory=list)
    page: int
    total_pages: int
    offset: int
    total_count: int


class EventDetailContext(EventDetailResponse):
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    def time_created_text(self) -> str:
        return self.time_created.strftime("%Y-%m-%d %H:%M:%S.%f")

    @computed_field
    def collected_at_text(self) -> str:
        return self.collected_at.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

    @computed_field
    def level_label(self) -> str:
        return _LEVEL_META.get(self.level, ("Info", "sky"))[0]

    @computed_field
    def level_color(self) -> str:
        return _LEVEL_META.get(self.level, ("Info", "sky"))[1]

    @computed_field
    def event_data_text(self) -> str:
        return _format_json_or_raw(self.event_data)

    @computed_field
    def user_data_text(self) -> str:
        return _format_json_or_raw(self.user_data)
