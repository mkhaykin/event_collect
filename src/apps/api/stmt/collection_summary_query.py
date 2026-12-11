from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class GetCollectionSummaryQuery:
    stmt: str
    params: dict[str, Any]


def get_collection_summary_query(
    hours_delta: int = 1,
    global_date: datetime | None = None,
) -> GetCollectionSummaryQuery:
    params = {
        "hours_delta": hours_delta,
        "global_date_passed": global_date is not None,
        "global_date": global_date or datetime.fromisocalendar(1977, 1, 1),
    }
    result = GetCollectionSummaryQuery(
        stmt="""
WITH
IF({global_date_passed:Bool}, {global_date:DateTime}, now()) AS end_curr,
end_curr - INTERVAL {hours_delta:UInt32} HOUR as end_prev,
end_curr - INTERVAL 2 * {hours_delta:UInt32} HOUR as start_prev,
-- текущий период
cur_collected AS (
    SELECT
        sum(collected_rows) as sum_collected_rows,
        sum(collected_bytes) as sum_collected_bytes
    FROM my_database.collect_results
    WHERE finished_at > end_prev AND finished_at <= end_curr
),
-- предыдущий период
prev_collected AS (
    SELECT
        sum(collected_rows) as sum_collected_rows,
        sum(collected_bytes) as sum_collected_bytes
    FROM my_database.collect_results
    WHERE finished_at > start_prev AND finished_at <= end_prev
)
-- обогащаем датами
SELECT
    start_prev as prev_from,
    end_prev as prev_to,
    end_prev as cur_from,
    end_curr as cur_to,
    prev_collected.sum_collected_rows as prev_sum_collected_rows,
    prev_collected.sum_collected_bytes as prev_sum_collected_bytes,
    cur_collected.sum_collected_rows as cur_sum_collected_rows,
    cur_collected.sum_collected_bytes as cur_sum_collected_bytes
FROM cur_collected, prev_collected;
    """,
        params=params,
    )

    return result
