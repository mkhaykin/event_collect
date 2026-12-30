import logging
from datetime import datetime, timedelta, timezone

from litestar.exceptions import NotFoundException

from apps.api.store.events_dto import EventsGridDbFilter
from apps.api.store.events_storage import EventsStorage
from libs.models.events_api import (
    EventDetailResponse,
    EventGridItem,
    EventsFilterOptionsResponse,
    EventsFilterRequestParams,
    EventsGridRequestParams,
    EventsGridResponse,
)
from libs.null_logger import NullLogger


def _normalize_utc_naive(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.now(tz=timezone.utc).replace(tzinfo=None)
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


class EventsApiService:
    def __init__(
        self,
        storage: EventsStorage,
        logger: logging.Logger | None = None,
    ) -> None:
        self._storage = storage
        self._logger = logger or NullLogger(__name__)

    async def get_filter_options(
        self,
        params: EventsFilterRequestParams,
    ) -> EventsFilterOptionsResponse:
        date_to = _normalize_utc_naive(params.global_date)
        date_from = date_to - timedelta(hours=params.hours_delta)
        channels = await self._storage.get_distinct_values("channel", date_from, date_to)
        computers = await self._storage.get_distinct_values("computer", date_from, date_to)
        return EventsFilterOptionsResponse(
            channels=channels,
            computers=computers,
        )

    async def get_events_grid(
        self,
        params: EventsGridRequestParams,
    ) -> EventsGridResponse:
        date_to = _normalize_utc_naive(params.global_date)
        date_from = date_to - timedelta(hours=params.hours_delta)

        db_filter = EventsGridDbFilter(
            date_from=date_from,
            date_to=date_to,
            levels=tuple(params.level),
            channels=tuple(params.channel),
            computers=tuple(params.computer),
            event_ids=tuple(params.event_id),
            search=params.q.strip(),
            limit=params.page_size,
            offset=(params.page - 1) * params.page_size,
        )

        rows = await self._storage.get_events(db_filter)
        total_count = await self._storage.count_events(db_filter)

        items = [
            EventGridItem(
                event_record_id=row.event_record_id,
                time_created=row.time_created,
                level=row.level,
                computer=row.computer,
                channel=row.channel,
                event_id=row.event_id,
                provider_name=row.provider_name,
                message=row.message,
            )
            for row in rows
        ]
        return EventsGridResponse(
            date_from=date_from,
            date_to=date_to,
            total_count=total_count,
            items=items,
        )

    async def get_event_detail(
        self,
        event_record_id: int,
        computer: str,
    ) -> EventDetailResponse:
        row = await self._storage.get_event_detail(event_record_id, computer)
        if row is None:
            raise NotFoundException(
                detail=f"Событие {event_record_id} на {computer} не найдено.",
            )
        return EventDetailResponse(
            event_record_id=row.event_record_id,
            time_created=row.time_created,
            collected_at=row.collected_at,
            level=row.level,
            computer=row.computer,
            channel=row.channel,
            event_id=row.event_id,
            provider_name=row.provider_name,
            message=row.message,
            user_id=row.user_id,
            process_id=row.process_id,
            thread_id=row.thread_id,
            task=row.task,
            opcode=row.opcode,
            version=row.version,
            collector_host=row.collector_host,
            script_version=row.script_version,
            event_data=row.event_data,
            user_data=row.user_data,
            provider_guid=row.provider_guid,
            keywords=row.keywords,
            activity_id=row.activity_id,
            related_activity_id=row.related_activity_id,
            binary_data=row.binary_data,
        )
