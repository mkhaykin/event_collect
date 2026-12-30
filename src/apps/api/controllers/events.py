from datetime import datetime
from typing import Annotated

from litestar import Controller, Request, get
from litestar.di import Provide
from litestar.exceptions import ValidationException
from litestar.params import Dependency
from pydantic import ValidationError

from apps.api.services.events_api_service import EventsApiService
from apps.api.store.events_storage import EventsStorage
from libs.models.events_api import (
    EventDetailResponse,
    EventsFilterOptionsResponse,
    EventsFilterRequestParams,
    EventsGridRequestParams,
    EventsGridResponse,
)


def provide_events_grid_params(request: Request) -> EventsGridRequestParams:
    raw: dict[str, object] = dict(request.query_params)
    raw["level"] = list(map(int, request.query_params.getall("level", [])))
    raw["channel"] = request.query_params.getall("channel", [])
    raw["computer"] = request.query_params.getall("computer", [])
    raw["event_id"] = request.query_params.getall("event_id", [])
    try:
        return EventsGridRequestParams.model_validate(raw)
    except ValidationError as exc:
        raise ValidationException(detail=str(exc.errors())) from exc


class EventsApiController(Controller):
    path = "/api/v1"
    tags = ["Backend JSON Metrics API"]

    dependencies = {
        "storage": Provide(EventsStorage, sync_to_thread=False),
        "service": Provide(EventsApiService, sync_to_thread=False),
        "grid_params": Provide(provide_events_grid_params, sync_to_thread=False),
    }

    @get("/events/filters")
    async def get_events_filters(
        self,
        service: EventsApiService,
        hours_delta: int = 24,
        global_date: datetime | None = None,
    ) -> EventsFilterOptionsResponse:
        """Возвращает справочники каналов и компьютеров за период."""
        params = EventsFilterRequestParams(
            hours_delta=hours_delta,
            global_date=global_date,
        )
        return await service.get_filter_options(params=params)

    @get("/events")
    async def get_events_grid(
        self,
        service: EventsApiService,
        grid_params: Annotated[EventsGridRequestParams, Dependency(skip_validation=True)],
    ) -> EventsGridResponse:
        """Возвращает страницу журнала событий Windows."""
        return await service.get_events_grid(params=grid_params)

    @get("/events/{event_record_id:int}")
    async def get_event_detail(
        self,
        service: EventsApiService,
        event_record_id: int,
        computer: str,
    ) -> EventDetailResponse:
        """Возвращает полную карточку события Windows."""
        return await service.get_event_detail(
            event_record_id=event_record_id,
            computer=computer,
        )
