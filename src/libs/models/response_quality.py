from pydantic import BaseModel


class BackendResponseQualityResponse(BaseModel):
    avg_ping_ms: float  # TODO cur | prev ... даты ... ?
    drop_pct: int


class ResponseQualityWidgetContext(BaseModel):
    avg_ping_ms: str
    drop_pct: str
