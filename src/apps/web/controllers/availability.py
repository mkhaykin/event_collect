import logging
from datetime import datetime
from typing import Annotated, Literal

from litestar import Controller, get
from litestar.di import Provide
from litestar.params import Parameter
from litestar.response import Template
from pydantic import ValidationError

from apps.web.services.availability_service import (
    AvailabilityRequestParams,
    AvailabilityService,
)
from apps.web.services.models.availability_device_detail import (
    AvailabilityDetailContext,
)
from apps.web.services.models.availability_devices import AvailabilityContext
from libs.models.availability_request_params import (
    AvailabilityDetailRequestParams,
)
from libs.normalize import (
    normalize_period,
    normalize_utc_naive,
)
from libs.null_logger import NullLogger


class WebUiAvailabilityController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    dependencies = {
        "service": Provide(AvailabilityService, sync_to_thread=False),
    }

    @get("/availability-grid")
    async def get_events_grid(  # noqa: PLR0913, PLR0917
        self,
        service: AvailabilityService,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
        status: Annotated[
            list[Literal["online", "offline"]] | None,
            Parameter(query="status", default=None, required=False),
        ] = None,
        q: str | None = None,
        page: int = 1,
        *,
        logger: logging.Logger | None = None,
    ) -> Template:
        _logger = logger or NullLogger(__name__)

        hours_delta = normalize_period(global_period)
        global_date = normalize_utc_naive(global_anchor_utc)

        try:
            params = AvailabilityRequestParams(
                hours_delta=hours_delta,
                global_date=global_date,
                status=status or [],
                q=q or "",
                page=page,
            )
        except ValidationError:
            _logger.exception("Ошибка сборки параметров")
            raise

        context: AvailabilityContext = await service.get_availability(params)

        return Template(
            template_name="blocks/availability_grid.html",
            context=context.model_dump(),
        )

    @get("/availability-filter")
    async def get_events_grid_filter(
        self,
    ) -> Template:
        """Рендерит панель фильтров (справочники из API)."""
        filter_options = {
            "statuses": [
                {"value": "online", "label": "Online"},
                {"value": "offline", "label": "Offline"},
            ],
        }

        return Template(
            template_name="blocks/availability_filter.html",
            context=filter_options,
        )

    @get("/availability-detail/{device_uid:str}")
    async def get_events_grid_detail(
        self,
        service: AvailabilityService,
        device_uid: str,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
        *,
        logger: logging.Logger | None = None,
    ) -> Template:
        """Рендерит модальное окно деталей события."""
        _logger = logger or NullLogger(__name__)

        hours_delta = normalize_period(global_period)
        global_date = normalize_utc_naive(global_anchor_utc)

        try:
            params = AvailabilityDetailRequestParams(
                hours_delta=hours_delta,
                global_date=global_date,
                device_uid=device_uid,
            )
        except ValidationError:
            _logger.exception("Не смог собрать параметры: %s, %s, %s", hours_delta, global_date, device_uid)
            raise

        context: AvailabilityDetailContext = await service.get_availability_detail(params)

        return Template(
            template_name="blocks/availability_detail.html",
            context=context.model_dump(),
        )
