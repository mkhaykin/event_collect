# src/apps/api/controllers/metrics.py
from collections import defaultdict
from datetime import datetime
from typing import Literal

from litestar import Controller, Request, get
from litestar.di import Provide
from pydantic import ValidationError

from apps.api.clickhouse_backend import ClickhouseBackend
from libs.models.availability import BackendAvailabilityResponse
from libs.models.collection_details import (
    BackendCollectionDetailsPeriodsResponse,
    BackendCollectionDetailsSourcesResponse,
    BackendCollectionDetailsTypesResponse,
)
from libs.models.collection_summary import BackendCollectionSummaryResponse
from libs.models.device_table import BackendDeviceTableResponse, DeviceItem
from libs.models.events_categories import (
    BackendEventsCategoriesResponse,
    EventsCategoriesItem,
)
from libs.models.recent_events import BackendRecentEventsResponse, EventItem
from libs.models.response_quality import BackendResponseQualityResponse

PERIODS_TYPE = Literal["1h", "1d", "1w", "1m"]

# TODO месяц пока считаем не корректно. Извиняет только то, что в веб морде месяц вообще убрал ...
GLOBAL_PERIODS: defaultdict[str, int] = defaultdict(
    lambda: 1,
    {
        "1h": 1,
        "1d": 24,
        "1w": 24 * 7,
        "1m": 24 * 30,
    },
)


class MetricsApiController(Controller):
    path = "/api/v1/metrics"
    tags = ["Backend JSON Metrics API"]

    dependencies = {"store": Provide(ClickhouseBackend.factory, sync_to_thread=False)}

    @get("/availability")
    async def get_availability_data(
        self,
        store: ClickhouseBackend,
        global_period: PERIODS_TYPE = "1h",
        global_date: datetime | None = None,
    ) -> BackendAvailabilityResponse:
        """Возвращает срез состояния пула устройств."""
        result = await store.get_devices_availability(
            hours_delta=GLOBAL_PERIODS[global_period],
            global_date=global_date,
        )
        if not result:
            # TODO ... не то
            return BackendAvailabilityResponse(online_count=0, offline_count=0)

        return BackendAvailabilityResponse(
            online_count=result.cur_online,
            offline_count=result.cur_offline,
        )

    @get("/response_quality")
    async def get_response_quality_data(
        self,
        store: ClickhouseBackend,
        global_period: PERIODS_TYPE = "1h",
        global_date: datetime | None = None,
    ) -> BackendResponseQualityResponse:
        """Возвращает срез качества ответов устройств."""
        result = await store.get_response_quality(
            hours_delta=GLOBAL_PERIODS[global_period],
            global_date=global_date,
        )

        if not result:
            # TODO ... не то
            return BackendResponseQualityResponse(avg_ping_ms=-1, drop_pct=-1)

        return BackendResponseQualityResponse(
            avg_ping_ms=result.cur_avg_latency_ms,
            drop_pct=0,
        )

    @get("/collection_summary")
    async def get_collection_summary_data(
        self,
        store: ClickhouseBackend,
        global_period: PERIODS_TYPE = "1h",
        global_date: datetime | None = None,
    ) -> BackendCollectionSummaryResponse:
        """Возвращает срез качества ответов устройств."""
        result = await store.get_collection_summary(
            hours_delta=GLOBAL_PERIODS[global_period],
            global_date=global_date,
        )

        if not result:
            # TODO ... не то
            return BackendCollectionSummaryResponse()

        return BackendCollectionSummaryResponse(
            total_bytes=result.cur_collected_bytes,
            total_rows=result.cur_collected_rows,
        )

    @get("/device_table")
    async def get_device_table_data(
        self,
        request: Request,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
    ) -> BackendDeviceTableResponse:
        """Возвращает срез качества ответов устройств."""
        _logger = request.logger
        mock_devices = [
            {
                "uid": "PC-201",
                "ip": "192.168.1.50",
                "last_ping_ms": 4,
                "uptime_sec": 1227600,
                "last_check": "10:28:15",
            },
            {
                "uid": "SRV-DB-01",
                "ip": "10.0.4.12",
                "last_ping_ms": 1,
                "uptime_sec": 11066400 + 56,
                "last_check": "10:29:01",
            },
            {
                "uid": "PC-205",
                "ip": "192.168.1.55",
                "last_ping_ms": None,
                "uptime_sec": None,
                "last_check": "09:15:32",
            },
            {
                "uid": "ROUTER-GW",
                "ip": "192.168.1.1",
                "last_ping_ms": 2,
                "uptime_sec": 29588400 + 78,
                "last_check": "10:28:59",
            },
        ]
        devices = []
        for mock_device in mock_devices:
            try:
                device = DeviceItem.model_validate(mock_device)
            except ValidationError:
                _logger.exception("Ошибка валидации элемента %s", mock_device)
            else:
                devices.append(device)

        return BackendDeviceTableResponse(
            devices=devices,
        )

    @get("/recent_events")
    async def get_recent_events_data(
        self,
        request: Request,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
    ) -> BackendRecentEventsResponse:
        """Возвращает срез качества ответов устройств."""
        _logger = request.logger
        mock_events = [
            {
                "timestamp": int(datetime.strptime("2026-11-30 10:28", "%Y-%m-%d %H:%M").timestamp()),
                "level": 1,  # "Критично",
                "host": "some_host",
                "ip": "127.0.0.1",
                "msg": "Устройство PC-205 перешло в статус OFFLINE",
            },
            {
                "timestamp": int(datetime.strptime("2026-11-30 10:15", "%Y-%m-%d %H:%M").timestamp()),
                "level": 2,  # "Ошибка",
                "host": "some_host",
                "ip": "127.0.0.1",
                "msg": "SRV-DB-01: Обнаружен брутфорс! 5000 отказов входа (ID 4625)",
            },
            {
                "timestamp": int(datetime.strptime("2026-11-30 09:42", "%Y-%m-%d %H:%M").timestamp()),
                "level": 3,  # "Предупреждение",
                "host": "some_host",
                "ip": "127.0.0.1",
                "msg": "some warning",
            },
            {
                "timestamp": int(datetime.strptime("2026-11-30 09:42", "%Y-%m-%d %H:%M").timestamp()),
                "level": 4,  # "Информация",
                "host": "some_host",
                "ip": "127.0.0.1",
                "msg": "info ...",
            },
            {
                "timestamp": int(datetime.strptime("2026-11-30 09:42", "%Y-%m-%d %H:%M").timestamp()),
                "level": 5,  # "?Отладка",
                "host": "some_host",
                "ip": "127.0.0.1",
                "msg": "what???",
            },
        ]
        events = []
        for mock_event in mock_events:
            try:
                device = EventItem.model_validate(mock_event)
            except ValidationError:
                _logger.exception("Ошибка валидации элемента %s", mock_event)
            else:
                events.append(device)

        return BackendRecentEventsResponse(
            events=events,
        )

    @get("/events_categories")
    async def get_events_categories_data(
        self,
        request: Request,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
    ) -> BackendEventsCategoriesResponse:
        """Возвращает срез качества ответов устройств."""
        _logger = request.logger
        mock_categories = [
            {"level": 1, "count": 218, "pct": 17.5, "color": "#ef4444"},  # Красный (rose-500)
            {"level": 2, "count": 386, "pct": 30.9, "color": "#f97316"},  # Оранжевый (orange-500)
            {"level": 3, "count": 312, "pct": 25.0, "color": "#eab308"},  # Желтый (amber-500)
            {"level": 4, "count": 332, "pct": 26.6, "color": "#3b82f6"},  # Синий (blue-500)
        ]

        categories = []
        for mock_category in mock_categories:
            try:
                category = EventsCategoriesItem.model_validate(mock_category)
            except ValidationError:
                _logger.exception("Ошибка валидации элемента %s", mock_category)
            else:
                categories.append(category)

        return BackendEventsCategoriesResponse(
            categories=categories,
        )

    @get("/collection_details_periods")
    async def get_collection_details_periods_data(
        self,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
    ) -> BackendCollectionDetailsPeriodsResponse:
        mock_data = [12.4, 15.1, 11.2, 18.4, 22.1, 14.8, 19.3]

        return BackendCollectionDetailsPeriodsResponse(
            values=mock_data,
        )

    @get("/collection_details_sources")
    async def get_collection_details_sources_data(
        self,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
    ) -> BackendCollectionDetailsSourcesResponse:
        mock_data = [45.2, 30.1, 15.4, 9.3]

        return BackendCollectionDetailsSourcesResponse(
            values=mock_data,
        )

    @get("/collection_details_types")
    async def get_collection_details_types_data(
        self,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
    ) -> BackendCollectionDetailsTypesResponse:
        mock_data = [120, 85, 45, 10]

        return BackendCollectionDetailsTypesResponse(
            values=mock_data,
        )
