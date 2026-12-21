from datetime import datetime

from litestar import Controller, get
from litestar.response import Template


class WebUiCollectionController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    @get("/collection-grid")
    async def get_collection_grid(
        self,
        global_period: str = "1d",  # noqa: ARG002
        global_anchor_utc: datetime | None = None,  # noqa: ARG002
    ) -> Template:
        """Рендерит устройства."""
        grid_context = {
            "items": [
                {
                    "device_uid": "dc-corp-01",
                    "device_ip": "192.168.10.10",
                    "started_at": "2026-12-21 21:00:00.120",
                    "started_at_ms": 1797886800120,
                    "status_label": "Успешно",
                    "status_color": "emerald",
                    "duration": "1.42 с",
                    "rows_formatted": "10 450",
                    "volume_formatted": "14.8 МБ",
                    "error_message": "",
                },
                {
                    "device_uid": "web-srv-03",
                    "device_ip": "192.168.250.121",
                    "started_at": "2026-12-21 20:55:00.005",
                    "started_at_ms": 1797886500005,
                    "status_label": "Ошибка",
                    "status_color": "rose",
                    "duration": "30.01 с",
                    "rows_formatted": "—",
                    "volume_formatted": "—",
                    "error_message": "WinRMConnectionError: Timeout waiting for host response",
                },
                {
                    "device_uid": "sql-node-01",
                    "device_ip": "192.168.10.25",
                    "started_at": "2026-12-21 20:50:01.310",
                    "started_at_ms": 1797886201310,
                    "status_label": "Успешно",
                    "status_color": "emerald",
                    "duration": "0.85 с",
                    "rows_formatted": "3 120",
                    "volume_formatted": "4.1 МБ",
                    "error_message": "",
                },
            ],
            "page": 1,
            "total_pages": 1,
            "offset": 0,
            "total_count": 3,
        }

        return Template(
            template_name="blocks/collection_grid.html",
            context=grid_context,
        )

    @get("/collection-filter")
    async def get_collection_grid_filter(
        self,
    ) -> Template:
        """Рендерит панель фильтров (справочники из API)."""
        filter_options = {
            "statuses": [
                {"value": "1", "label": "Успешно"},
                {"value": "0", "label": "Ошибка"},
            ],
            "devices": [
                {"value": "dc-corp-01", "label": "dc-corp-01"},
                {"value": "sql-node-01", "label": "sql-node-01"},
                {"value": "web-srv-03", "label": "web-srv-03"},
            ],
        }

        return Template(
            template_name="blocks/collection_filter.html",
            context=filter_options,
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
