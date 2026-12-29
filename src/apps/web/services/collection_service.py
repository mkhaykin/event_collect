import logging
from datetime import timezone

from pydantic import BaseModel, ConfigDict, Field, computed_field

from apps.web.services.backend_client import BackendClient
from libs.format import format_bytes
from libs.models.collection_api_response import (
    CollectionFilterOptionsResponse,
    CollectionItem,
    CollectionResponse,
)
from libs.models.collection_request_params import (
    CollectionFilterRequestParams,
    CollectionRequestParams,
)
from libs.null_logger import NullLogger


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


class CollectionService:
    def __init__(
        self,
        backend_client: BackendClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._backend_client = backend_client
        self._logger = logger or NullLogger(__name__)

    async def get_collection_grid(
        self,
        params: CollectionRequestParams,
    ) -> CollectionGridContext:
        answer = await self._backend_client.get(
            "/collection",
            params=params,
            model=CollectionResponse,
        )
        items = [CollectionRowContext.model_validate(item) for item in answer.items]
        offset = (params.page - 1) * params.page_size
        total_pages = max(
            1,
            (answer.total_count + params.page_size - 1) // params.page_size,
        )
        return CollectionGridContext(
            runs=items,
            page=params.page,
            total_pages=total_pages,
            offset=offset,
            total_count=answer.total_count,
        )

    async def get_collection_filters(
        self,
        params: CollectionFilterRequestParams,
    ) -> CollectionFilterOptions:
        answer = await self._backend_client.get(
            "/collection/filters",
            params=params,
            model=CollectionFilterOptionsResponse,
        )
        result = CollectionFilterOptions(
            statuses=[
                FilterOption(value="1", label="Успешно"),
                FilterOption(value="0", label="Ошибка"),
            ],
            devices=[FilterOption(value=uid, label=uid) for uid in answer.devices],
        )
        self._logger.debug(f"get_collection_filters: {result}")
        return result
