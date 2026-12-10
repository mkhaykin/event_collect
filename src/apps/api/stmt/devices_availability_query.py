from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class GetDevicesAvailabilityQuery:
    stmt: str
    params: dict[str, Any]


def get_devices_availability_query(
    hours_delta: int = 1,
    global_date: datetime | None = None,
) -> GetDevicesAvailabilityQuery:
    params = {
        "hours_delta": hours_delta,
        "global_date_passed": global_date is not None,
        "global_date": global_date or datetime.fromisocalendar(1977, 1, 1),
    }
    result = GetDevicesAvailabilityQuery(
        # TODO нет уверенности, что нужен ip
        stmt="""
WITH
IF({global_date_passed:Bool}, {global_date:DateTime}, now()) AS end_curr,
end_curr - INTERVAL {hours_delta:UInt32} HOUR as end_prev,
end_curr - INTERVAL 2 * {hours_delta:UInt32} HOUR as start_prev,
-- список устройств которые опрашивали хза последние 2 периода (так пытаемся избавиться от зомби)
active_devices AS (
    SELECT uid, argMax(ip, timestamp) as ip
    FROM my_database.device_probes
    WHERE timestamp >= start_prev AND timestamp < end_curr
    GROUP BY uid
),
-- последнее состояние каждого хоста на конец ПРЕДЫДУЩЕГО периода
prev_states AS (
    SELECT device_uid, argMax(status, timestamp) as status
    FROM my_database.device_states
    WHERE timestamp < end_prev
    GROUP BY device_uid
),
-- последнее состояние каждого хоста на конец ТЕКУЩЕГО периода
curr_states AS (
    SELECT device_uid, argMax(status, timestamp) as status
    FROM my_database.device_states
    WHERE timestamp < end_curr
    GROUP BY device_uid
),
-- собираем статусы
last_device_state AS (SELECT
    A.uid as device_uid,
    A.ip as ip,
    -- Если статуса в таблице нет, считаем по умолчанию оффлайн
    coalesce(C.status, 'offline') as curr_status,
    coalesce(P.status, 'offline') as prev_status
FROM active_devices A
LEFT JOIN curr_states C ON A.uid = C.device_uid
LEFT JOIN prev_states P ON A.uid = P.device_uid
)
-- обогащаем датами
SELECT
    start_prev as prev_from,
    end_prev as prev_to,
    end_prev as cur_from,
    end_curr as cur_to,
    countIf(last_device_state.curr_status = 'online') as cur_online,
    countIf(last_device_state.curr_status = 'offline') as cur_offline,
    countIf(last_device_state.prev_status = 'online') as prev_online,
    countIf(last_device_state.prev_status = 'offline') as prev_offline
FROM last_device_state;
    """,
        params=params,
    )

    return result
