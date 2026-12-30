import logging

from apps.web.httpx_timeout import HEAVY_EVENTS_TIMEOUT
from apps.web.services.backend_client import BackendClient
from apps.web.services.models.events import (
    EventDetailContext,
    EventRowContext,
    EventsFilterOptions,
    EventsGridContext,
    FilterOption,
)
from libs.models.events_api import (
    EventDetailRequestParams,
    EventDetailResponse,
    EventsFilterOptionsResponse,
    EventsFilterRequestParams,
    EventsGridRequestParams,
    EventsGridResponse,
)
from libs.null_logger import NullLogger


class EventsService:
    def __init__(
        self,
        backend_client: BackendClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._backend_client = backend_client
        self._logger = logger or NullLogger(__name__)

    async def get_events_filters(
        self,
        params: EventsFilterRequestParams,
    ) -> EventsFilterOptions:
        answer = await self._backend_client.get(
            "/events/filters",
            params=params,
            model=EventsFilterOptionsResponse,
        )
        return EventsFilterOptions(
            levels=[
                FilterOption(value="1", label="Critical"),
                FilterOption(value="2", label="Error"),
                FilterOption(value="3", label="Warning"),
                FilterOption(value="4", label="Info"),
            ],
            channels=[FilterOption(value=ch, label=ch) for ch in answer.channels],
            computers=[FilterOption(value=host, label=host) for host in answer.computers],
        )

    async def get_events_grid(
        self,
        params: EventsGridRequestParams,
    ) -> EventsGridContext:
        answer = await self._backend_client.get(
            "/events",
            params=params,
            model=EventsGridResponse,
            timeout=HEAVY_EVENTS_TIMEOUT,
        )
        events = [EventRowContext.model_validate(item) for item in answer.items]
        offset = (params.page - 1) * params.page_size
        total_pages = max(
            1,
            (answer.total_count + params.page_size - 1) // params.page_size,
        )
        return EventsGridContext(
            events=events,
            page=params.page,
            total_pages=total_pages,
            offset=offset,
            total_count=answer.total_count,
        )

    async def get_event_detail(
        self,
        event_record_id: int,
        params: EventDetailRequestParams,
    ) -> EventDetailContext:
        answer = await self._backend_client.get(
            f"/events/{event_record_id}",
            params=params,
            model=EventDetailResponse,
        )
        return EventDetailContext.model_validate(answer)
