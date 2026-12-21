# src/apps/api/controllers/metrics.py
import logging
from collections import defaultdict
from datetime import datetime
from typing import Literal

from litestar import Controller, get
from litestar.di import Provide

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
from libs.null_logger import NullLogger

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

    dependencies = {
        "store": Provide(ClickhouseBackend, sync_to_thread=False),
    }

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
        store: ClickhouseBackend,
        global_period: PERIODS_TYPE = "1h",  # noqa: ARG002
        global_date: datetime | None = None,  # noqa: ARG002
        logger: logging.Logger | None = None,
    ) -> BackendDeviceTableResponse:
        """Возвращает срез качества ответов устройств."""
        _logger = logger or NullLogger(__name__)

        result = await store.get_device_table(
            hours_delta=GLOBAL_PERIODS[global_period],
            global_date=global_date,
        )

        if not result:
            # TODO ... не то
            return BackendDeviceTableResponse(devices=[])

        devices = []
        for item in result:
            try:
                device = DeviceItem(
                    uid=str(item.uid),
                    ip=str(item.ip),
                    uptime_sec=item.uptime_seconds,
                    last_ping_ms=item.latency_ms,
                    last_check=int(item.last_probe_at.timestamp()),
                )
                devices.append(device)
            except:
                _logger.exception("чет сломалось .... для %s", item)
                raise

        try:
            ans = BackendDeviceTableResponse(devices=devices)
        except:
            _logger.exception("еще чет сломалось .... для %s", devices)
            raise
        return ans

    @get("/recent_events")
    async def get_recent_events_data(
        self,
        store: ClickhouseBackend,
        global_date: datetime | None = None,
        logger: logging.Logger | None = None,
    ) -> BackendRecentEventsResponse:
        """Возвращает срез качества ответов устройств."""
        _logger = logger or NullLogger(__name__)
        try:
            result = await store.get_recent_events(
                global_date=global_date,
            )
        except:
            _logger.exception("не смог получить данные")
            raise

        if not result:
            # TODO ... не то
            return BackendRecentEventsResponse(events=[])

        events = []
        for item in result.items:
            try:
                events.append(
                    EventItem(
                        timestamp=int(item.time_created.timestamp()),
                        host=item.computer_name,
                        ip="127.0.0.1",  # TODO, убрать, тут сейчас его нет ...
                        level=item.level,
                        msg=item.message,
                    ),
                )
            except:
                _logger.exception("Ошибка валидации элемента %s", item)
                raise

        return BackendRecentEventsResponse(
            events=events,
        )

    @get("/events_categories")
    async def get_events_categories_data(
        self,
        store: ClickhouseBackend,
        global_period: PERIODS_TYPE = "1h",
        global_date: datetime | None = None,
        logger: logging.Logger | None = None,
    ) -> BackendEventsCategoriesResponse:
        """Возвращает срез категорий ошибок."""
        _logger = logger or NullLogger(__name__)

        result = await store.get_events_categories(
            hours_delta=GLOBAL_PERIODS[global_period],
            global_date=global_date,
        )

        if not result:
            # TODO ... не то
            return BackendEventsCategoriesResponse(categories=[])

        cat = [
            EventsCategoriesItem(
                level=item.level,
                count=item.event_count,
            )
            for item in result.items
        ]

        return BackendEventsCategoriesResponse(
            categories=cat,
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
