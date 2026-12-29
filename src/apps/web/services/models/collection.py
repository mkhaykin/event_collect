from datetime import timezone

from pydantic import BaseModel, ConfigDict, Field, computed_field

from libs.format import format_bytes, format_payload_json
from libs.models.collection_api_response import CollectionItem


class CollectionRowContext(CollectionItem):
    model_config = ConfigDict(from_attributes=True)

    @computed_field(alias="started_at")
    def started_at_text(self) -> str:
        return self.started_at.strftime("%Y-%m-%d %H:%M:%S")

    @computed_field
    def started_at_ms(self) -> int:
        dt_utc = (
            self.started_at.replace(tzinfo=timezone.utc)
            if self.started_at.tzinfo is None
            else self.started_at.astimezone(timezone.utc)
        )
        return int(dt_utc.timestamp() * 1000)

    @computed_field
    def status_label(self) -> str:
        return "Успешно" if self.is_success else "Ошибка"

    @computed_field
    def status_color(self) -> str:
        return "emerald" if self.is_success else "rose"

    @computed_field
    def duration(self) -> int:
        elapsed = max(0.0, (self.finished_at - self.started_at).total_seconds())
        return int(elapsed)

    @computed_field
    def duration_text(self) -> str:
        elapsed = max(0.0, (self.finished_at - self.started_at).total_seconds())
        return f"{elapsed:.2f} с"

    @computed_field
    def rows_text(self) -> str:
        if self.collected_rows < 0:
            return "—"
        return f"{self.collected_rows:,}".replace(",", " ")

    @computed_field
    def volume_text(self) -> str:
        return format_bytes(self.collected_bytes)


class CollectionGridContext(BaseModel):
    runs: list[CollectionRowContext] = Field(default_factory=list)
    page: int
    total_pages: int
    offset: int
    total_count: int


class FilterOption(BaseModel):
    value: str
    label: str


class CollectionFilterOptions(BaseModel):
    statuses: list[FilterOption]
    devices: list[FilterOption]


class CollectionDetailContext(CollectionRowContext):
    payload: str

    @computed_field
    def finished_at_text(self) -> str:
        return self.finished_at.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

    @computed_field
    def duration_detail_text(self) -> str:
        elapsed = max(0.0, (self.finished_at - self.started_at).total_seconds())
        return f"{elapsed:.3f} с"

    @computed_field
    def payload_text(self) -> str:
        return format_payload_json(self.payload)
