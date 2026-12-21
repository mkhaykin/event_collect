from pydantic import BaseModel


class BackendResponseQualityResponse(BaseModel):
    avg_ping_ms: float | None  # TODO cur | prev ... даты ...
    drop_pct: int | None  # TODO убрать, изменение высчитывать в контексте


class ResponseQualityWidgetContext(BaseModel):
    avg_ping_ms: str
    drop_pct: str

    # TODO лучше сюда добавить computed_field
