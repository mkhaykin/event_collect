import logging
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from clickhouse_connect.driver.asyncclient import AsyncClient

from apps.api.store.events_dto import (
    EventDetailResult,
    EventGridRowResult,
    EventsGridDbFilter,
)
from apps.api.store.fetch import CompiledQuery, build_col_index, fetch_all
from libs.null_logger import NullLogger


class EventsStorage:
    def __init__(
        self,
        ch_client: AsyncClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._client = ch_client
        self._logger = logger or NullLogger(__name__)

    async def get_distinct_values(
        self,
        column: str,
        date_from: datetime,
        date_to: datetime,
    ) -> list[str]:
        query = _build_distinct_column_query(column, date_from, date_to)
        return await fetch_all(
            self._client,
            query,
            _map_single_string_column,
            logger=self._logger,
        )

    async def get_events(
        self,
        flt: EventsGridDbFilter,
    ) -> list[EventGridRowResult]:
        query = _build_events_grid_query(flt)
        return await fetch_all(
            self._client,
            query,
            _map_events_grid_rows,
            logger=self._logger,
        )

    async def count_events(
        self,
        flt: EventsGridDbFilter,
    ) -> int:
        query = _build_events_count_query(flt)
        rows = await fetch_all(
            self._client,
            query,
            _map_total_count,
            logger=self._logger,
        )
        return rows[0] if rows else 0

    async def get_event_detail(
        self,
        event_record_id: int,
        computer: str,
    ) -> EventDetailResult | None:
        query = _build_event_detail_query(event_record_id, computer)
        rows = await fetch_all(
            self._client,
            query,
            _map_event_detail,
            logger=self._logger,
        )
        return rows[0] if rows else None


_ALLOWED_DISTINCT_COLUMNS: dict[str, str] = {
    "channel": "`system.channel`",
    "computer": "`system.computer`",
}


def _build_distinct_column_query(
    column: str,
    date_from: datetime,
    date_to: datetime,
) -> CompiledQuery:
    col_sql = _ALLOWED_DISTINCT_COLUMNS[column]
    # col_sql выбирается строго из белого списка _ALLOWED_DISTINCT_COLUMNS.
    stmt = f"""
        SELECT DISTINCT
            {col_sql} AS val
        FROM device_events
        WHERE `system.time_created` > {{date_from:DateTime64(6, 'UTC')}}
          AND `system.time_created` <= {{date_to:DateTime64(6, 'UTC')}}
          AND {col_sql} != ''
        ORDER BY val ASC
    """  # noqa: S608
    return CompiledQuery(
        stmt=stmt,
        params={"date_from": date_from, "date_to": date_to},
    )


def _map_single_string_column(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[str]:
    col_idx = build_col_index(column_names)
    return [row[col_idx["val"]] for row in result_rows]


def _build_optional_filters(
    flt: EventsGridDbFilter,
) -> tuple[str, dict[str, Any]]:
    parts: list[str] = []
    params: dict[str, Any] = {
        "date_from": flt.date_from,
        "date_to": flt.date_to,
    }

    if flt.levels:
        parts.append("AND `system.level` IN {levels:Array(UInt8)}")
        params["levels"] = list(flt.levels)

    if flt.channels:
        parts.append("AND `system.channel` IN {channels:Array(String)}")
        params["channels"] = list(flt.channels)

    if flt.computers:
        parts.append("AND `system.computer` IN {computers:Array(String)}")
        params["computers"] = list(flt.computers)

    if flt.event_ids:
        parts.append("AND `system.event_id` IN {event_ids:Array(UInt32)}")
        params["event_ids"] = list(flt.event_ids)

    if flt.search:
        parts.append("AND positionCaseInsensitiveUTF8(`message`, {search:String}) > 0")
        params["search"] = flt.search

    return "\n  ".join(parts), params


def _build_events_grid_query(flt: EventsGridDbFilter) -> CompiledQuery:
    optional_sql, params = _build_optional_filters(flt)
    params["limit"] = flt.limit
    params["offset"] = flt.offset

    # Все пользовательские значения передаются через серверные параметры ClickHouse.
    stmt = f"""
        SELECT
            `system.event_record_id` AS event_record_id,
            `system.time_created` AS time_created,
            `system.level` AS level,
            `system.computer` AS computer,
            `system.channel` AS channel,
            `system.event_id` AS event_id,
            `system.provider.name` AS provider_name,
            `message` AS message
        FROM device_events
        WHERE `system.time_created` > {{date_from:DateTime64(6, 'UTC')}}
          AND `system.time_created` <= {{date_to:DateTime64(6, 'UTC')}}
          {optional_sql}
        ORDER BY `system.time_created` DESC, `system.event_record_id` DESC
        LIMIT {{limit:UInt32}} OFFSET {{offset:UInt32}}
    """  # noqa: S608
    return CompiledQuery(stmt=stmt, params=params)


def _build_events_count_query(flt: EventsGridDbFilter) -> CompiledQuery:
    optional_sql, params = _build_optional_filters(flt)

    stmt = f"""
        SELECT
            count() AS total
        FROM device_events
        WHERE `system.time_created` > {{date_from:DateTime64(6, 'UTC')}}
          AND `system.time_created` <= {{date_to:DateTime64(6, 'UTC')}}
          {optional_sql}
    """  # noqa: S608
    return CompiledQuery(stmt=stmt, params=params)


def _map_events_grid_rows(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[EventGridRowResult]:
    col_idx = build_col_index(column_names)
    return [
        EventGridRowResult(
            event_record_id=int(row[col_idx["event_record_id"]]),
            time_created=row[col_idx["time_created"]],
            level=int(row[col_idx["level"]]),
            computer=row[col_idx["computer"]],
            channel=row[col_idx["channel"]],
            event_id=int(row[col_idx["event_id"]]),
            provider_name=row[col_idx["provider_name"]],
            message=row[col_idx["message"]],
        )
        for row in result_rows
    ]


def _map_total_count(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[int]:
    col_idx = build_col_index(column_names)
    return [int(row[col_idx["total"]]) for row in result_rows]


def _build_event_detail_query(
    event_record_id: int,
    computer: str,
) -> CompiledQuery:
    stmt = """
        SELECT
            `system.event_record_id` AS event_record_id,
            `system.time_created` AS time_created,
            `collected_at` AS collected_at,
            `system.level` AS level,
            `system.computer` AS computer,
            `system.channel` AS channel,
            `system.event_id` AS event_id,
            `system.provider.name` AS provider_name,
            `message` AS message,
            `system.security.user_id` AS user_id,
            `system.execution.process_id` AS process_id,
            `system.execution.thread_id` AS thread_id,
            `system.task` AS task,
            `system.opcode` AS opcode,
            `system.version` AS version,
            `meta.collector_host` AS collector_host,
            `meta.script_version` AS script_version,
            `event_data` AS event_data,
            `user_data` AS user_data,
            `system.provider.guid` AS provider_guid,
            `system.keywords` AS keywords,
            `system.correlation.activity_id` AS activity_id,
            `system.correlation.related_activity_id` AS related_activity_id,
            `binary_data` AS binary_data
        FROM device_events
        WHERE `system.event_record_id` = {event_record_id:UInt64}
          AND `system.computer` = {computer:String}
        ORDER BY `system.time_created` DESC
        LIMIT 1
    """
    return CompiledQuery(
        stmt=stmt,
        params={
            "event_record_id": event_record_id,
            "computer": computer,
        },
    )


def _map_event_detail(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[EventDetailResult]:
    col_idx = build_col_index(column_names)
    return [
        EventDetailResult(
            event_record_id=int(row[col_idx["event_record_id"]]),
            time_created=row[col_idx["time_created"]],
            collected_at=row[col_idx["collected_at"]],
            level=int(row[col_idx["level"]]),
            computer=row[col_idx["computer"]],
            channel=row[col_idx["channel"]],
            event_id=int(row[col_idx["event_id"]]),
            provider_name=row[col_idx["provider_name"]],
            message=row[col_idx["message"]],
            user_id=row[col_idx["user_id"]],
            process_id=int(row[col_idx["process_id"]]),
            thread_id=int(row[col_idx["thread_id"]]),
            task=int(row[col_idx["task"]]),
            opcode=int(row[col_idx["opcode"]]),
            version=int(row[col_idx["version"]]),
            collector_host=row[col_idx["collector_host"]],
            script_version=row[col_idx["script_version"]],
            event_data=row[col_idx["event_data"]],
            user_data=row[col_idx["user_data"]],
            provider_guid=row[col_idx["provider_guid"]],
            keywords=row[col_idx["keywords"]],
            activity_id=row[col_idx["activity_id"]],
            related_activity_id=row[col_idx["related_activity_id"]],
            binary_data=row[col_idx["binary_data"]],
        )
        for row in result_rows
    ]
