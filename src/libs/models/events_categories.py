from pydantic import BaseModel, computed_field

from libs.models.event_level import EventLevel


class EventsCategoriesItem(BaseModel):
    level: int
    count: int


class BackendEventsCategoriesResponse(BaseModel):
    categories: list[EventsCategoriesItem]


class EventsCategoriesItemContext(BaseModel):
    level: EventLevel
    count: int
    pct: str

    @computed_field
    def level_info(self) -> str:
        return self.level.name

    @computed_field
    def color(self) -> str:
        return self.level.color


class EventsCategoriesContext(BaseModel):
    total_count: int
    categories: list[EventsCategoriesItemContext]
