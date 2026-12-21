from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class GetDeviceTableQuery:
    stmt: str
    params: dict[str, Any]


def get_device_table_query(
    hours_delta: int = 1,
    global_date: datetime | None = None,
    limit: int = 10,
) -> GetDeviceTableQuery:
    params = {
        "hours_delta": hours_delta,
        "global_date_passed": global_date is not None,
        "global_date": global_date or datetime.fromisocalendar(1977, 1, 1),
        "limit": limit,
    }
    result = GetDeviceTableQuery(
        stmt="""
WITH
IF({global_date_passed:Bool}, {global_date:DateTime}, now()) AS end_curr,
end_curr - INTERVAL {hours_delta:UInt32} HOUR as end_prev,
end_curr - INTERVAL 2 * {hours_delta:UInt32} HOUR as start_prev,
-- 2. Активные устройства и метрики их последнего пинга на момент e_curr
latest_probes AS (
    SELECT
        uid,
        argMax(ip, timestamp) AS ip,
        argMax(latency_ms, timestamp) AS last_latency_ms,
        argMax(is_success, timestamp) AS last_probe_ok,
        max(timestamp) AS last_probe_at
    FROM my_database.device_probes
    WHERE timestamp >= end_prev AND timestamp <= end_curr
    GROUP BY uid
),

-- время последнего падения (offline) для каждого хоста
-- нужно, так как online может повторяться при перезапуске служб
last_offline AS (
    SELECT
        device_uid,
        max(timestamp) AS offline_at
    FROM my_database.device_states
    WHERE timestamp <= end_curr AND status = 'offline'
    GROUP BY device_uid
),

-- 3. Последнее зафиксированное состояние и момент перехода (для расчёта аптайма)
    latest_states AS (
        SELECT
            S.device_uid AS device_uid,
            argMax(S.status, S.timestamp) AS status,
            minIf(
                S.timestamp,
                S.status = 'online' AND S.timestamp > coalesce(O.offline_at, toDateTime64(0, 3, 'UTC'))
            ) AS state_changed_at
        FROM my_database.device_states AS S
        LEFT JOIN last_offline AS O ON S.device_uid = O.device_uid
        WHERE S.timestamp <= end_curr
        GROUP BY S.device_uid
    )

-- 4. Финальная сборка строк для таблицы пула
SELECT
    P.uid AS uid,
    P.ip AS ip,

    -- Последний отклик (если последняя проба упала, отдаём -1 для отрисовки прочерка)
    if(P.last_probe_ok = 1, round(P.last_latency_ms, 1), -1) AS latency_ms,

    -- Статус на выбранный момент времени
    coalesce(S.status, 'offline') AS status,

    -- Время последнего опроса в миллисекундах (для лёгкого маппинга в int на бэкенде)
    P.last_probe_at AS last_probe_at,

    -- Аптайм в секундах: разница между выбранным временем и моментом перехода в online
    if(
        coalesce(S.status, 'offline') = 'online' AND S.state_changed_at IS NOT NULL,
        dateDiff('second', S.state_changed_at, end_curr),
        0
    ) AS uptime_seconds,
    end_prev as date_from,
    end_curr as date_to

FROM latest_probes P
LEFT JOIN latest_states S ON P.uid = S.device_uid
ORDER BY status ASC, uid ASC  -- Сначала выводим проблемные (offline) хосты, затем остальные
LIMIT {limit:UInt32};
    """,
        params=params,
    )

    return result
