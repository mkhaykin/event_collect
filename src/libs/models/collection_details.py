from pydantic import BaseModel


# TODO это виджет. И не факт, что такой нужен ...
class BackendCollectionDetailsPeriodsResponse(BaseModel):
    values: list[float]


class CollectionDetailsPeriodsContext(BaseModel):
    chart_data: list[float]
    chart_labels: list[str]


class BackendCollectionDetailsSourcesResponse(BaseModel):
    values: list[float]


class CollectionDetailsSourcesContext(BaseModel):
    chart_data: list[float]
    chart_labels: list[str]


class BackendCollectionDetailsTypesResponse(BaseModel):
    values: list[int]


class CollectionDetailsTypesContext(BaseModel):
    chart_data: list[int]
    chart_labels: list[str]
