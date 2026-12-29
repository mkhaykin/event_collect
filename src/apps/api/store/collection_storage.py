import logging
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from clickhouse_connect.driver.asyncclient import AsyncClient

from apps.api.store.collection_dto import (
    CollectionDbFilter,
    CollectionDetailResult,
    CollectionRowResult,
)
from apps.api.store.fetch import CompiledQuery, build_col_index, fetch_all
from libs.null_logger import NullLogger


class CollectionStorage:
    def __init__(
        self,
        ch_client: AsyncClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._client = ch_client
        self._logger = logger or NullLogger(__name__)

    async def get_runs(
        self,
        flt: CollectionDbFilter,
    ) -> list[CollectionRowResult]:
        query = _build_collection_grid_query(flt)
        return await fetch_all(
            self._client,
            query,
            _map_collection_rows,
            logger=self._logger,
        )

    async def count_runs(
        self,
        flt: CollectionDbFilter,
    ) -> int:
        query = _build_collection_count_query(flt)
        rows = await fetch_all(
            self._client,
            query,
            _map_total_count,
            logger=self._logger,
        )
        return rows[0] if rows else 0

    async def get_device_uids(
        self,
        date_from: datetime,
        date_to: datetime,
    ) -> list[str]:
        query = _build_collection_devices_query(date_from, date_to)
        return await fetch_all(
            self._client,
            query,
            _map_device_uids,
            logger=self._logger,
        )

    async def get_run_detail(
        self,
        device_uid: str,
        started_at_ms: int,
    ) -> CollectionDetailResult | None:
        query = _build_collection_detail_query(device_uid, started_at_ms)
        rows = await fetch_all(
            self._client,
            query,
            _map_collection_detail,
            logger=self._logger,
        )
        return rows[0] if rows else None


def _build_optional_filters(
    flt: CollectionDbFilter,
) -> tuple[str, dict[str, Any]]:
    parts: list[str] = []
    params: dict[str, Any] = {
        "date_from": flt.date_from,
        "date_to": flt.date_to,
    }

    if flt.statuses:
        parts.append("AND is_success IN {statuses:Array(UInt8)}")
        params["statuses"] = list(flt.statuses)

    if flt.device_uids:
        parts.append("AND device_uid IN {device_uids:Array(String)}")
        params["device_uids"] = list(flt.device_uids)

    if flt.search:
        parts.append(
            "AND (positionCaseInsensitiveUTF8(toString(device_ip), {search:String}) > 0"
            " OR positionCaseInsensitiveUTF8(error_message, {search:String}) > 0)",
        )
        params["search"] = flt.search

    return "\n  ".join(parts), params


def _build_collection_grid_query(flt: CollectionDbFilter) -> CompiledQuery:
    optional_sql, params = _build_optional_filters(flt)
    params["limit"] = flt.limit
    params["offset"] = flt.offset

    # Значения передаются через серверные параметры ClickHouse,
    # optional_sql содержит только константные предикаты.
    stmt = f"""  # noqa: S608
        SELECT
            device_uid AS device_uid,
            toString(device_ip) AS device_ip,
            is_success AS is_success,
            error_message AS error_message,
            started_at AS started_at,
            finished_at AS finished_at,
            collected_rows AS collected_rows,
            collected_bytes AS collected_bytes
        FROM collect_results
        WHERE started_at > {{date_from:DateTime64(3, 'UTC')}}
          AND started_at <= {{date_to:DateTime64(3, 'UTC')}}
          {optional_sql}
        ORDER BY started_at DESC, device_uid ASC
        LIMIT {{limit:UInt32}} OFFSET {{offset:UInt32}}
    """  # noqa: S608
    return CompiledQuery(stmt=stmt, params=params)


def _build_collection_count_query(flt: CollectionDbFilter) -> CompiledQuery:
    optional_sql, params = _build_optional_filters(flt)

    stmt = f"""  # noqa: S608
        SELECT
            count() AS total
        FROM collect_results
        WHERE started_at > {{date_from:DateTime64(3, 'UTC')}}
          AND started_at <= {{date_to:DateTime64(3, 'UTC')}}
          {optional_sql}
    """  # noqa: S608
    return CompiledQuery(stmt=stmt, params=params)


def _map_collection_rows(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[CollectionRowResult]:
    col_idx = build_col_index(column_names)
    return [
        CollectionRowResult(
            device_uid=row[col_idx["device_uid"]],
            device_ip=row[col_idx["device_ip"]],
            is_success=bool(row[col_idx["is_success"]]),
            error_message=row[col_idx["error_message"]],
            started_at=row[col_idx["started_at"]],
            finished_at=row[col_idx["finished_at"]],
            collected_rows=int(row[col_idx["collected_rows"]]),
            collected_bytes=int(row[col_idx["collected_bytes"]]),
        )
        for row in result_rows
    ]


def _map_total_count(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[int]:
    col_idx = build_col_index(column_names)
    return [int(row[col_idx["total"]]) for row in result_rows]


def _build_collection_devices_query(
    date_from: datetime,
    date_to: datetime,
) -> CompiledQuery:
    stmt = """
        SELECT DISTINCT
            device_uid AS device_uid
        FROM collect_results
        WHERE started_at > {date_from:DateTime64(3, 'UTC')}
          AND started_at <= {date_to:DateTime64(3, 'UTC')}
        ORDER BY device_uid ASC
    """
    return CompiledQuery(
        stmt=stmt,
        params={
            "date_from": date_from,
            "date_to": date_to,
        },
    )


def _map_device_uids(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[str]:
    col_idx = build_col_index(column_names)
    return [row[col_idx["device_uid"]] for row in result_rows]


def _build_collection_detail_query(
    device_uid: str,
    started_at_ms: int,
) -> CompiledQuery:
    stmt = """
        SELECT
            device_uid AS device_uid,
            toString(device_ip) AS device_ip,
            is_success AS is_success,
            error_message AS error_message,
            started_at AS started_at,
            finished_at AS finished_at,
            collected_rows AS collected_rows,
            collected_bytes AS collected_bytes,
            payload AS payload
        FROM collect_results
        WHERE device_uid = {device_uid:String}
          AND started_at = fromUnixTimestamp64Milli({started_at_ms:Int64})
        LIMIT 1
    """
    return CompiledQuery(
        stmt=stmt,
        params={
            "device_uid": device_uid,
            "started_at_ms": started_at_ms,
        },
    )


def _map_collection_detail(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[CollectionDetailResult]:
    col_idx = build_col_index(column_names)
    return [
        CollectionDetailResult(
            device_uid=row[col_idx["device_uid"]],
            device_ip=row[col_idx["device_ip"]],
            is_success=bool(row[col_idx["is_success"]]),
            error_message=row[col_idx["error_message"]],
            started_at=row[col_idx["started_at"]],
            finished_at=row[col_idx["finished_at"]],
            collected_rows=int(row[col_idx["collected_rows"]]),
            collected_bytes=int(row[col_idx["collected_bytes"]]),
            payload=row[col_idx["payload"]],
        )
        for row in result_rows
    ]
