from pydantic import BaseModel


class BackendResponseQualityResponse(BaseModel):
    avg_ping_ms: int
    drop_pct: int


class ResponseQualityWidgetContext(BaseModel):
    avg_ping_ms: int
    drop_pct: int
