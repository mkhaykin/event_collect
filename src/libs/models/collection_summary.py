from pydantic import BaseModel, computed_field


class BackendCollectionSummaryResponse(BaseModel):
    total_bytes: int
    speed_pct: int


class CollectionSummaryWidgetContext(BaseModel):
    total_bytes: int
    speed_pct: int

    @computed_field
    def total_gb(self) -> str:
        return str(round(self.total_bytes / 1024 / 1024, 2))
