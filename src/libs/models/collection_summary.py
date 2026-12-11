from pydantic import BaseModel, computed_field


class BackendCollectionSummaryResponse(BaseModel):
    total_rows: int = -1
    total_bytes: int = -1
    # TODO добавить сюда предыдущий период


class CollectionSummaryWidgetContext(BaseModel):
    total_bytes: int
    total_rows: int

    @computed_field
    def total_bytes_str(self) -> str:
        value: float = self.total_bytes
        dev = 1024

        for text in ("bytes", "Kb", "Mb", "Gb", "Tb"):
            if value < dev:
                return str(round(value, 2)) + " " + text
            value /= dev
        return str(round(value, 2)) + " Pb"
