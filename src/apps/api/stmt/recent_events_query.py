from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class GetRecentEventsQuery:
    stmt: str
    params: dict[str, Any]


def get_recent_events_query(
    global_date: datetime | None = None,
    limit: int = 10,
) -> GetRecentEventsQuery:
    params = {
        "global_date_passed": global_date is not None,
        "global_date": global_date or datetime.fromisocalendar(1977, 1, 1),
        "limit": limit,
    }
    result = GetRecentEventsQuery(
        stmt="""
WITH
IF({global_date_passed:Bool}, {global_date:DateTime}, now()) AS end_curr,
-- пока только за текущий период
SELECT
    end_curr as cur_to,
    `system.time_created` as time_created,
    `system.computer` as computer_name,
    `system.level` as level,
    message as message
FROM my_database.device_events
WHERE `system.time_created` <= end_curr
ORDER BY `system.time_created` DESC
LIMIT {limit:UInt32};
    """,
        params=params,
    )

    return result
