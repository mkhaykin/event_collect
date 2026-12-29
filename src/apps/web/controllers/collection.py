from datetime import datetime
from typing import Annotated, Literal

from litestar import Controller, get
from litestar.di import Provide
from litestar.params import Parameter
from litestar.response import Template

from apps.web.services.collection_service import CollectionService
from libs.models.collection_request_params import (
    CollectionFilterRequestParams,
    CollectionRequestParams,
)
from libs.normalize import normalize_period, normalize_utc_naive


class WebUiCollectionController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    dependencies = {
        "service": Provide(CollectionService, sync_to_thread=False),
    }

    @get("/collection-grid")
    async def get_collection_grid(  # noqa: PLR0913, PLR0917
        self,
        service: CollectionService,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
        is_success: Annotated[
            list[Literal[0, 1]] | None,
            Parameter(query="is_success", default=None, required=False),
        ] = None,
        device_uid: Annotated[
            list[str] | None,
            Parameter(query="device_uid", default=None, required=False),
        ] = None,
        q: str | None = None,
        page: int = 1,
    ) -> Template:
        """Рендерит грид результатов сбора данных."""
        params = CollectionRequestParams(
            hours_delta=normalize_period(global_period),
            global_date=normalize_utc_naive(global_anchor_utc),
            is_success=is_success or [],
            device_uid=device_uid or [],
            q=(q or "").strip(),
            page=page,
        )
        context = await service.get_collection_grid(params)
        return Template(
            template_name="blocks/collection_grid.html",
            context=context.model_dump(),
        )

    @get("/collection-filter")
    async def get_collection_grid_filter(
        self,
        service: CollectionService,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """Рендерит панель фильтров (справочники из API)."""
        params = CollectionFilterRequestParams(
            hours_delta=normalize_period(global_period),
            global_date=normalize_utc_naive(global_anchor_utc),
        )
        context = await service.get_collection_filters(params)

        return Template(
            template_name="blocks/collection_filter.html",
            context={"filter_options": context.model_dump()},
        )

    @get("/collection-detail/{device_uid:str}")
    async def get_collection_grid_detail(
        self,
        started_at: int,  # noqa: ARG002
        device_uid: str,  # noqa: ARG002
    ) -> Template:
        """Рендерит модальное окно деталей события."""
        detail_context = {
            "item": {
                "device_uid": "web-srv-03",
                "device_ip": "192.168.250.121",
                "status_label": "Ошибка",
                "status_color": "rose",
                "started_at": "2026-12-21 20:55:00.005",
                "finished_at": "2026-12-21 20:55:30.015",
                "duration": "30.010 с",
                "collected_rows": -1,
                "collected_bytes": -1,
                "rows_formatted": "—",
                "volume_formatted": "—",
                "error_message": "WinRMConnectionError: Timeout waiting for host "
                "192.168.250.121:5985 response after 30s",
                "payload": (
                    "{\n"
                    '  "collector": "win_events",\n'
                    '  "channels": ["Security", "System", "Application"],\n'
                    '  "batch_size": 10000,\n'
                    '  "session_id": "8f14e45f-ea9c-4b2a-91c2-11092a8b4f01"\n'
                    "}"
                ),
            },
        }

        return Template(
            template_name="blocks/collection_detail.html",
            context=detail_context,
        )
