from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class GetEventCategoriesQuery:
    stmt: str
    params: dict[str, Any]


def get_event_categories_query(
    hours_delta: int = 1,
    global_date: datetime | None = None,
) -> GetEventCategoriesQuery:
    params = {
        "hours_delta": hours_delta,
        "global_date_passed": global_date is not None,
        "global_date": global_date or datetime.fromisocalendar(1977, 1, 1),
    }
    result = GetEventCategoriesQuery(
        stmt="""
WITH
IF({global_date_passed:Bool}, {global_date:DateTime}, now()) AS end_curr,
end_curr - INTERVAL {hours_delta:UInt32} HOUR as end_prev,
end_curr - INTERVAL 2 * {hours_delta:UInt32} HOUR as start_prev,
-- пока только за текущий период
SELECT
    start_prev as prev_from,
    end_prev as prev_to,
    end_prev as cur_from,
    end_curr as cur_to,
    `system.level` as level,
    count(`system.event_id`) as count_events
FROM my_database.device_events
WHERE `system.time_created` > end_prev AND `system.time_created` <= end_curr
GROUP BY `system.level`;
    """,
        params=params,
    )

    return result
