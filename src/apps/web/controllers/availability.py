from datetime import datetime, timezone

from litestar import Controller, get
from litestar.di import Provide
from litestar.response import Template

from apps.api.controllers.metrics import GLOBAL_PERIODS
from apps.web.services.availability_service import (
    AvailabilityContext,
    AvailabilityQueryParams,
    AvailabilityService,
)


class WebUiAvailabilityController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    dependencies = {"service": Provide(AvailabilityService, sync_to_thread=False)}

    @get("/availability-grid")
    async def get_events_grid(
        self,
        service: AvailabilityService,
        global_period: str = "1d",  # noqa: ARG002
        global_anchor_utc: datetime | None = None,  # noqa: ARG002
    ) -> Template:
        # 1. собирает переданные параметры в dataclass (time machine + filter)
        # 2. дергает сервис, передавая ему уже модельку параметров,
        #   получает итоговый контекстный объект AvailabilityContext
        hours_delta = GLOBAL_PERIODS[global_period]

        global_date: datetime = datetime.now(tz=timezone.utc).replace(tzinfo=None)
        if global_anchor_utc is not None:
            global_date = global_anchor_utc.replace(tzinfo=None)

        params = AvailabilityQueryParams(
            hours_delta=hours_delta,
            global_date=global_date,
        )
        context: AvailabilityContext = await service.get_availability(params)  # noqa: F841

        """Рендерит устройства."""
        grid_context = {
            "devices": [
                {
                    "uid": "web-srv-03",
                    "name": "web-server-03",
                    "ip": "192.168.250.121",
                    "status_label": "Offline",
                    "status_color": "rose",
                    "latency": "—",
                    "packet_loss": "100%",
                    "has_loss": True,
                    "duration": "18m",
                    "state_changed_at": "2026-12-21 19:17:04",
                    "error_message": "ICMP Request timed out (100% loss)",
                },
                {
                    "uid": "dc-corp-01",
                    "name": "DC-01.corp.local",
                    "ip": "192.168.10.10",
                    "status_label": "Online",
                    "status_color": "emerald",
                    "latency": "2.4 ms",
                    "packet_loss": "0%",
                    "has_loss": False,
                    "duration": "14d 6h",
                    "state_changed_at": "2026-12-07 13:02:11",
                    "error_message": "",
                },
            ],
            "page": 1,
            "total_pages": 1,
            "offset": 0,
            "total_count": 2,
        }
        return Template(
            template_name="blocks/availability_grid.html",
            context=grid_context,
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
