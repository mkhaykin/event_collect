import datetime
import logging
from dataclasses import dataclass
from uuid import UUID

from clickhouse_connect.driver import AsyncClient

from apps.api.stmt.collection_summary_query import get_collection_summary_query
from apps.api.stmt.device_table_query import get_device_table_query
from apps.api.stmt.devices_availability_query import (
    get_devices_availability_query,
)
from apps.api.stmt.events_categories_query import get_event_categories_query
from apps.api.stmt.recent_events_query import get_recent_events_query
from apps.api.stmt.response_quality_query import get_response_quality_query
from libs.null_logger import NullLogger


@dataclass(frozen=True, slots=True)
class DevicesAvailabilityResult:
    prev_from: str
    prev_to: str
    prev_online: int
    prev_offline: int

    cur_from: str
    cur_to: str
    cur_online: int
    cur_offline: int


@dataclass(frozen=True, slots=True)
class ResponseQualityResult:
    prev_from: str
    prev_to: str
    prev_avg_latency_ms: float

    cur_from: str
    cur_to: str
    cur_avg_latency_ms: float


@dataclass(frozen=True, slots=True)
class CollectionSummaryResult:
    # TODO разбить на 2 подобъекта ... иначе как-то фиково выглядит ...
    prev_from: str
    prev_to: str
    prev_collected_rows: int
    prev_collected_bytes: int

    cur_from: str
    cur_to: str
    cur_collected_rows: int
    cur_collected_bytes: int


@dataclass(frozen=True, slots=True)
class EventsCategoriesItem:
    level: int
    event_count: int


@dataclass(frozen=True, slots=True)
class EventsCategoriesResult:
    # TODO отказаться от такого подхода.
    #  И возвращать плоский список
    cur_from: str
    cur_to: str
    items: list[EventsCategoriesItem]


@dataclass(frozen=True, slots=True)
class RecentEventItem:
    time_created: datetime.datetime
    computer_name: str
    level: int
    message: str


@dataclass(frozen=True, slots=True)
class RecentEventsResult:
    cur_to: str
    items: list[RecentEventItem]


@dataclass(frozen=True, slots=True)
class DeviceTableResult:
    uid: UUID
    ip: str
    latency_ms: float
    status: str
    last_probe_at: datetime.datetime
    uptime_seconds: int

    date_from: datetime.datetime
    date_to: datetime.datetime


class ClickhouseBackend:
    def __init__(
        self,
        ch_client: AsyncClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._client = ch_client
        self._logger = logger or NullLogger(__name__)

    async def get_devices_availability(
        self,
        hours_delta: int = 1,
        global_date: datetime.datetime | None = None,
    ) -> DevicesAvailabilityResult | None:
        query = get_devices_availability_query(hours_delta, global_date)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except:
            self._logger.exception("Ошибка запроса")
            raise

        for row in rows.result_rows:
            return DevicesAvailabilityResult(
                prev_from=row[0],
                prev_to=row[1],
                cur_from=row[2],
                cur_to=row[3],
                cur_online=row[4],
                cur_offline=row[5],
                prev_online=row[6],
                prev_offline=row[7],
            )
        return None

    async def get_response_quality(
        self,
        hours_delta: int = 1,
        global_date: datetime.datetime | None = None,
    ) -> ResponseQualityResult | None:
        query = get_response_quality_query(hours_delta, global_date)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except:
            self._logger.exception("Ошибка запроса")
            raise

        for row in rows.result_rows:
            return ResponseQualityResult(
                prev_from=row[0],
                prev_to=row[1],
                cur_from=row[2],
                cur_to=row[3],
                prev_avg_latency_ms=row[4],
                cur_avg_latency_ms=row[5],
            )
        return None

    async def get_collection_summary(
        self,
        hours_delta: int = 1,
        global_date: datetime.datetime | None = None,
    ) -> CollectionSummaryResult | None:
        query = get_collection_summary_query(hours_delta, global_date)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except Exception:
            self._logger.exception("Ошибка запроса")
            raise

        for row in rows.result_rows:
            return CollectionSummaryResult(
                prev_from=row[0],
                prev_to=row[1],
                cur_from=row[2],
                cur_to=row[3],
                prev_collected_rows=row[4],
                prev_collected_bytes=row[5],
                cur_collected_rows=row[6],
                cur_collected_bytes=row[7],
            )
        return None

    async def get_events_categories(
        self,
        hours_delta: int = 1,
        global_date: datetime.datetime | None = None,
    ) -> EventsCategoriesResult | None:  # TODO в list!
        query = get_event_categories_query(hours_delta, global_date)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except Exception:
            self._logger.exception("Ошибка запроса")
            raise

        if not rows.result_rows:
            return None

        items = []
        for row in rows.result_rows:
            cur_from = row[2]
            cur_to = row[3]
            items.append(
                EventsCategoriesItem(
                    level=row[4],
                    event_count=row[5],
                ),
            )
        # TODO плохо
        return EventsCategoriesResult(
            cur_from=cur_from,
            cur_to=cur_to,
            items=items,
        )

    async def get_recent_events(
        self,
        global_date: datetime.datetime | None = None,
        limit: int = 10,
    ) -> RecentEventsResult | None:  # TODO в list!
        query = get_recent_events_query(global_date, limit)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except Exception:
            self._logger.exception("Ошибка запроса")
            raise

        if not rows.result_rows:
            return None

        items = []
        for row in rows.result_rows:
            cur_to = row[0]
            items.append(
                RecentEventItem(
                    time_created=row[1],
                    computer_name=row[2],
                    level=row[3],
                    message=row[4],
                ),
            )
        # TODO плохо
        return RecentEventsResult(
            cur_to=cur_to,
            items=items,
        )

    async def get_device_table(
        self,
        hours_delta: int = 1,
        global_date: datetime.datetime | None = None,
        limit: int = 10,
    ) -> list[DeviceTableResult]:
        query = get_device_table_query(hours_delta, global_date, limit)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except Exception:
            self._logger.exception("Ошибка запроса")
            raise

        if not rows.result_rows:
            return []

        items = []
        for row in rows.result_rows:
            try:
                items.append(
                    DeviceTableResult(
                        uid=row[0],
                        ip=row[1],
                        latency_ms=row[2],
                        status=row[3],
                        last_probe_at=row[4],
                        uptime_seconds=row[5],
                        date_from=row[6],
                        date_to=row[7],
                    ),
                )
            except Exception:
                self._logger.exception("Ошибка сборки модели")
                raise

        return items
