from datetime import datetime
from typing import Annotated

from litestar import Controller, get
from litestar.di import Provide
from litestar.params import Parameter
from litestar.response import Template

from apps.web.services.events_service import EventsService
from libs.models.events_api import (
    EventDetailRequestParams,
    EventLevelCode,
    EventsFilterRequestParams,
    EventsGridRequestParams,
)
from libs.normalize import normalize_period, normalize_utc_naive


class WebUiEventsController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    dependencies = {
        "service": Provide(EventsService, sync_to_thread=False),
    }

    @get("/events-filter")
    async def get_events_grid_filter(
        self,
        service: EventsService,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """Рендерит панель фильтров журнала событий."""
        params = EventsFilterRequestParams(
            hours_delta=normalize_period(global_period),
            global_date=normalize_utc_naive(global_anchor_utc),
        )
        options = await service.get_events_filters(params)
        print(options)
        return Template(
            template_name="blocks/events_grid_filter.html",
            context={"filter_options": options.model_dump()},
        )

    @get("/events-grid")
    async def get_events_grid(  # noqa: PLR0913, PLR0917
        self,
        service: EventsService,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
        level: Annotated[
            list[EventLevelCode] | None,
            Parameter(query="level", default=None, required=False),
        ] = None,
        channel: Annotated[
            list[str] | None,
            Parameter(query="channel", default=None, required=False),
        ] = None,
        computer: Annotated[
            list[str] | None,
            Parameter(query="computer", default=None, required=False),
        ] = None,
        event_id: Annotated[
            list[int] | None,
            Parameter(query="event_id", default=None, required=False),
        ] = None,
        q: str | None = None,
        page: int = 1,
    ) -> Template:
        """Рендерит таблицу журнала событий Windows."""
        params = EventsGridRequestParams(
            hours_delta=normalize_period(global_period),
            global_date=normalize_utc_naive(global_anchor_utc),
            level=level or [],
            channel=channel or [],
            computer=computer or [],
            event_id=event_id or [],
            q=(q or "").strip(),
            page=page,
        )
        context = await service.get_events_grid(params)
        return Template(
            template_name="blocks/events_grid.html",
            context=context.model_dump(),
        )

    @get("/event-detail/{record_id:int}")
    async def get_event_modal(
        self,
        service: EventsService,
        record_id: int,
        computer: str,
    ) -> Template:
        """Рендерит модальное окно деталей события Windows."""
        params = EventDetailRequestParams(computer=computer)
        detail = await service.get_event_detail(record_id, params)
        return Template(
            template_name="blocks/events_grid_detail.html",
            context={"event": detail.model_dump()},
        )
