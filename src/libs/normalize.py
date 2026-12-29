from collections import defaultdict
from datetime import datetime, timezone
from typing import Literal

PERIODS_TYPE = Literal["1h", "1d", "1w", "1m"]

# TODO месяц пока считаем не корректно. Извиняет только то, что в веб морде месяц вообще убрал ...
GLOBAL_PERIODS: defaultdict[str, int] = defaultdict(
    lambda: 1,
    {
        "1h": 1,
        "1d": 24,
        "1w": 24 * 7,
        "1m": 24 * 30,
    },
)


def normalize_period(
    period: str = "1d",
) -> int:
    return GLOBAL_PERIODS[period]


def normalize_utc_naive(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.now(tz=timezone.utc).replace(tzinfo=None)
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt
