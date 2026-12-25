import httpx

DEFAULT_API_TIMEOUT = httpx.Timeout(
    connect=1.0,
    read=3.0,
    write=2.0,
    pool=2.0,
)

HEAVY_EVENTS_TIMEOUT = httpx.Timeout(
    connect=1.0,
    read=10.0,
    write=2.0,
    pool=2.0,
)
