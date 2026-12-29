import logging
from collections.abc import Sequence
from typing import Any

from clickhouse_connect.driver.asyncclient import AsyncClient

from apps.api.store.availability_dto import (
    AvailabilityDbFilter,
    AvailabilityDetailDbFilter,
    AvailabilityRowResult,
    DeviceSummaryResult,
    LatencyPointResult,
    StateTransitionResult,
)
from apps.api.store.fetch import CompiledQuery, build_col_index, fetch_all
from libs.null_logger import NullLogger

_SORT_COLUMNS: dict[str, str] = {
    "uid": "uid",
}


class AvailabilityStorage:
    def __init__(
        self,
        ch_client: AsyncClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._client = ch_client
        self._logger = logger or NullLogger(__name__)

    async def get_devices(
        self,
        flt: AvailabilityDbFilter,
    ) -> list[AvailabilityRowResult]:
        self._logger.warning("фильтр %s", flt)
        query = _build_availability_query(flt)
        self._logger.debug("stmt: %s", query.stmt)
        self._logger.debug("params: %s", query.params)

        return await fetch_all(
            self._client,
            query,
            _map_availability_rows,
            logger=self._logger,
        )

    async def get_device_summary(
        self,
        flt: AvailabilityDetailDbFilter,
    ) -> DeviceSummaryResult | None:
        query = _build_device_summary_query(flt)
        rows = await fetch_all(
            self._client,
            query,
            _map_device_summary,
            logger=self._logger,
        )
        return rows[0] if rows else None

    async def get_device_latency_series(
        self,
        flt: AvailabilityDetailDbFilter,
    ) -> list[LatencyPointResult]:
        query = _build_latency_series_query(flt)
        return await fetch_all(
            self._client,
            query,
            _map_latency_series,
            logger=self._logger,
        )

    async def get_device_transitions(
        self,
        flt: AvailabilityDetailDbFilter,
    ) -> list[StateTransitionResult]:
        query = _build_transitions_query(flt)
        return await fetch_all(
            self._client,
            query,
            _map_transitions,
            logger=self._logger,
        )


def _build_availability_query(flt: AvailabilityDbFilter) -> CompiledQuery:
    clauses: list[str] = []

    params: dict[str, Any] = {
        "date_from": flt.date_from,
        "date_to": flt.date_to,
        "limit": flt.limit,
        "offset": flt.offset,
    }

    if flt.search:
        clauses.append(
            "("
            " positionCaseInsensitiveUTF8(P.uid, {search:String}) > 0"
            " OR positionCaseInsensitiveUTF8(toString(P.ip), {search:String}) > 0"
            " OR positionCaseInsensitiveUTF8(P.error_message, {search:String}) > 0"
            ")",
        )
        params["search"] = flt.search

    if flt.statuses:
        clauses.append("status IN {statuses:Array(String)}")
        params["statuses"] = list(flt.statuses)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_col = _SORT_COLUMNS.get(flt.sort_by, "status")
    order_dir = "DESC" if flt.sort_dir == "DESC" else "ASC"

    stmt = f"""
          WITH
              {{ date_from:DateTime }} AS date_from
              , {{ date_to:DateTime }} AS date_to
              , last_switch_bounds AS (
                    SELECT
                        device_uid,
                        maxIf(timestamp, status = 'offline') AS last_offline_at,
                        maxIf(timestamp, status = 'online') AS last_online_at
                    FROM device_states
                    WHERE timestamp <= date_to
                    GROUP BY device_uid
              )
              , current_streak_starts AS (
                    SELECT
                        S.device_uid AS device_uid,
                        minIf(
                            S.timestamp,
                            S.status = 'online' AND S.timestamp > B.last_offline_at
                        ) AS online_since,
                        minIf(
                            S.timestamp,
                            S.status = 'offline' AND S.timestamp > B.last_online_at
                        ) AS offline_since
                    FROM device_states AS S
                    INNER JOIN last_switch_bounds AS B ON S.device_uid = B.device_uid
                    WHERE S.timestamp <= date_to
                    GROUP BY S.device_uid
              )
              , latest_probes AS (
                  SELECT
                      uid,
                      argMax(ip, timestamp) AS ip,
                      if(argMax(is_success, timestamp) = 1, 'online', 'offline') AS status,
                      argMax(latency_ms, timestamp) AS latency_ms,
                      argMax(packet_loss, timestamp) AS packet_loss,
                      argMax(error_message, timestamp) AS error_message,
                      max(timestamp) AS last_probe_at
                  FROM my_database.device_probes
                  WHERE timestamp > date_from AND timestamp <= date_to
                  GROUP BY uid
              )
          SELECT
              P.uid AS uid
              , P.ip AS ip
              , P.status AS status
              , P.latency_ms AS latency_ms
              , P.packet_loss AS packet_loss
              , P.error_message AS error_message
              , P.last_probe_at AS last_probe_at
              , nullIf(
                if(P.status = 'online', CSS.online_since, CSS.offline_since),
                toDateTime64(0, 3, 'UTC')
              ) AS state_changed_at
              , if(
                isNotNull(state_changed_at),
                greatest(0, dateDiff('second', state_changed_at, date_to)),
                NULL
              ) AS duration_seconds
          FROM latest_probes AS P
              LEFT JOIN current_streak_starts AS CSS ON P.uid = CSS.device_uid
            {where}
        ORDER BY {order_col} {order_dir}, uid ASC
        LIMIT {{limit:UInt32}} OFFSET {{offset:UInt32}}
    """  # noqa: S608

    return CompiledQuery(stmt=stmt, params=params)


def _map_availability_rows(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[AvailabilityRowResult]:
    col_idx = build_col_index(column_names)
    return [
        AvailabilityRowResult(
            uid=row[col_idx["uid"]],
            name=row[col_idx["uid"]],
            ip=str(row[col_idx["ip"]]),
            status=row[col_idx["status"]],
            latency_ms=float(row[col_idx["latency_ms"]]),
            packet_loss=float(row[col_idx["packet_loss"]]),
            last_probe_at=row[col_idx["last_probe_at"]],
            state_changed_at=row[col_idx["state_changed_at"]],
            error_message=row[col_idx["error_message"]],
            duration_seconds=row[col_idx["duration_seconds"]],
        )
        for row in result_rows
    ]


def _build_device_summary_query(flt: AvailabilityDetailDbFilter) -> CompiledQuery:
    params: dict[str, Any] = {
        "uid": flt.uid,
        "date_from": flt.date_from,
        "date_to": flt.date_to,
    }
    stmt = """
        SELECT
            uid AS uid,
            argMax(toString(ip), timestamp) AS ip,
            if(argMax(is_success, timestamp) = 1, 'online', 'offline') AS status,
            round(100.0 * countIf(is_success = 1) / count(), 2) AS sla_pct,
            avgIf(latency_ms, is_success = 1) AS avg_latency_ms,
            round(avg(packet_loss), 2) AS avg_packet_loss
        FROM device_probes
        WHERE uid = {uid:String}
          AND timestamp > {date_from:DateTime64(3, 'UTC')}
          AND timestamp <= {date_to:DateTime64(3, 'UTC')}
        GROUP BY uid
    """
    return CompiledQuery(stmt=stmt, params=params)


def _map_device_summary(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[DeviceSummaryResult]:
    col_idx = build_col_index(column_names)
    return [
        DeviceSummaryResult(
            uid=row[col_idx["uid"]],
            ip=row[col_idx["ip"]],
            status=row[col_idx["status"]],
            sla_pct=float(row[col_idx["sla_pct"]]),
            avg_latency_ms=(
                float(row[col_idx["avg_latency_ms"]]) if row[col_idx["avg_latency_ms"]] is not None else None
            ),
            avg_packet_loss=float(row[col_idx["avg_packet_loss"]]),
        )
        for row in result_rows
    ]


def _build_latency_series_query(flt: AvailabilityDetailDbFilter) -> CompiledQuery:
    total_minutes = max(1, int((flt.date_to - flt.date_from).total_seconds() // 60))
    bucket_minutes = max(1, total_minutes // 48)

    params: dict[str, Any] = {
        "uid": flt.uid,
        "date_from": flt.date_from,
        "date_to": flt.date_to,
        "bucket_minutes": flt.bucket_minutes or bucket_minutes,
    }
    stmt = """
        SELECT
            toStartOfInterval(timestamp, INTERVAL {bucket_minutes:UInt32} MINUTE) AS bucket_at,
            round(coalesce(avgIf(latency_ms, is_success = 1), 0.0), 2) AS avg_latency_ms
        FROM device_probes
        WHERE uid = {uid:String}
          AND timestamp > {date_from:DateTime64(3, 'UTC')}
          AND timestamp <= {date_to:DateTime64(3, 'UTC')}
        GROUP BY bucket_at
        ORDER BY bucket_at ASC
    """
    return CompiledQuery(stmt=stmt, params=params)


def _map_latency_series(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[LatencyPointResult]:
    col_idx = build_col_index(column_names)
    return [
        LatencyPointResult(
            bucket_at=row[col_idx["bucket_at"]],
            avg_latency_ms=float(row[col_idx["avg_latency_ms"]]),
        )
        for row in result_rows
    ]


def _build_transitions_query(flt: AvailabilityDetailDbFilter) -> CompiledQuery:
    params: dict[str, Any] = {
        "uid": flt.uid,
        "date_from": flt.date_from,
        "date_to": flt.date_to,
    }
    stmt = """
        WITH
            {date_from:DateTime64(3, 'UTC')} AS date_from,
            {date_to:DateTime64(3, 'UTC')} AS date_to,
            ordered_states AS (
                SELECT
                    timestamp,
                    toString(status) AS status,
                    lagInFrame(toString(status), 1, '') OVER (
                        ORDER BY timestamp ASC
                        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
                    ) AS prev_status
                FROM device_states
                WHERE device_uid = {uid:String}
                  AND timestamp <= date_to
            ),
            deduped_switches AS (
                SELECT
                    timestamp AS changed_at,
                    status,
                    leadInFrame(timestamp, 1, date_to) OVER (
                        ORDER BY timestamp ASC
                        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
                    ) AS next_changed_at,
                    row_number() OVER (ORDER BY timestamp DESC) AS rev_rn
                FROM ordered_states
                WHERE status != prev_status
            )
        SELECT
            S.changed_at AS changed_at,
            S.status AS status,
            greatest(0, dateDiff('second', S.changed_at, S.next_changed_at)) AS duration_seconds,
            toUInt8(S.rev_rn = 1) AS is_current,
            if(
                S.status = 'offline',
                coalesce(
                    (
                        SELECT argMin(error_message, timestamp)
                        FROM device_probes
                        WHERE uid = {uid:String}
                          AND is_success = 0
                          AND timestamp >= S.changed_at - INTERVAL 5 MINUTE
                          AND timestamp <= S.next_changed_at
                    ),
                    ''
                ),
                ''
            ) AS reason
        FROM deduped_switches AS S
        WHERE S.changed_at > date_from OR S.rev_rn = 1
        ORDER BY S.changed_at DESC
    """
    return CompiledQuery(stmt=stmt, params=params)


def _map_transitions(
    column_names: Sequence[str],
    result_rows: Sequence[Sequence[Any]],
) -> list[StateTransitionResult]:
    col_idx = build_col_index(column_names)
    return [
        StateTransitionResult(
            changed_at=row[col_idx["changed_at"]],
            status=row[col_idx["status"]],
            duration_seconds=int(row[col_idx["duration_seconds"]]),
            is_current=bool(row[col_idx["is_current"]]),
            reason=row[col_idx["reason"]],
        )
        for row in result_rows
    ]
