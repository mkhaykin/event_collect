import logging
from datetime import datetime
from typing import Annotated, Literal

from litestar import Controller, get
from litestar.di import Provide
from litestar.params import Parameter
from litestar.response import Template
from pydantic import ValidationError

from apps.web.services.availability_service import (
    AvailabilityContext,
    AvailabilityRequestParams,
    AvailabilityService,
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

        context: AvailabilityContext = await service.get_availability(params)  # noqa: F841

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
        device_uid: str,  # noqa: ARG002
    ) -> Template:
        """Рендерит модальное окно деталей события."""
        detail_context = {
            "device": {
                "uid": "web-srv-03",
                "name": "web-server-03",
                "ip": "192.168.250.121",
                "status_label": "Offline",
                "status_color": "rose",
                "sla_pct": "98.75",
                "avg_latency": "14.2 ms",
                "avg_loss": "1.2%",
                "outages_count": 1,
            },
            "chart_labels": ["14:00", "15:00", "16:00", "17:00", "18:00", "19:00"],
            "chart_data": [12.1, 13.5, 11.8, 15.0, 14.2, 0.0],
            "transitions": [
                {
                    "timestamp": "2026-12-21 19:17:04",
                    "status_label": "Offline",
                    "status_color": "rose",
                    "duration": "18m (текущий)",
                    "reason": "ICMP Request timed out",
                },
                {
                    "timestamp": "2026-12-10 04:12:00",
                    "status_label": "Online",
                    "status_color": "emerald",
                    "duration": "11d 15h",
                    "reason": "Восстановление отклика",
                },
            ],
        }
        return Template(
            template_name="blocks/availability_detail.html",
            context=detail_context,
        )
