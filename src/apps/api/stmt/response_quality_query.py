from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class GetResponseQualityQuery:
    stmt: str
    params: dict[str, Any]


def get_response_quality_query(
    hours_delta: int = 1,
    global_date: datetime | None = None,
) -> GetResponseQualityQuery:
    params = {
        "hours_delta": hours_delta,
        "global_date_passed": global_date is not None,
        "global_date": global_date or datetime.fromisocalendar(1977, 1, 1),
    }
    result = GetResponseQualityQuery(
        stmt="""
WITH
IF({global_date_passed:Bool}, {global_date:DateTime}, now()) AS end_curr,
end_curr - INTERVAL {hours_delta:UInt32} HOUR as end_prev,
end_curr - INTERVAL 2 * {hours_delta:UInt32} HOUR as start_prev,
-- текущий период
cur_probes AS (
    SELECT avg(latency_ms) as avg_latency_ms
    FROM my_database.device_probes
    WHERE timestamp > end_prev AND timestamp <= end_curr
),
-- предыдущий период
prev_probes AS (
    SELECT avg(latency_ms) as avg_latency_ms
    FROM my_database.device_probes
    WHERE timestamp > start_prev AND timestamp <= end_prev
)
-- обогащаем датами
SELECT
    start_prev as prev_from,
    end_prev as prev_to,
    end_prev as cur_from,
    end_curr as cur_to,
    prev_probes.avg_latency_ms as prev_avg_latency_ms,
    cur_probes.avg_latency_ms as cur_avg_latency_ms
FROM prev_probes, cur_probes
    """,
        params=params,
    )

    return result
