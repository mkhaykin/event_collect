from datetime import datetime
from typing import Annotated

from litestar import Controller, Request, get
from litestar.di import Provide
from litestar.exceptions import ValidationException
from litestar.params import Dependency
from pydantic import ValidationError

from apps.api.services.collection_api_service import CollectionApiService
from apps.api.store.collection_storage import CollectionStorage
from libs.models.collection_api_response import (
    CollectionDetailResponse,
    CollectionFilterOptionsResponse,
    CollectionResponse,
)
from libs.models.collection_request_params import (
    CollectionFilterRequestParams,
    CollectionRequestParams,
)


def provide_collection_params(request: Request) -> CollectionRequestParams:
    raw: dict[str, object] = dict(request.query_params)
    raw["is_success"] = list(map(int, request.query_params.getall("is_success", [])))
    raw["device_uid"] = request.query_params.getall("device_uid", [])
    try:
        return CollectionRequestParams.model_validate(raw)
    except ValidationError as exc:
        raise ValidationException(detail=str(exc.errors())) from exc


class CollectionApiController(Controller):
    path = "/api/v1"
    tags = ["Backend JSON Metrics API"]

    dependencies = {
        "storage": Provide(CollectionStorage, sync_to_thread=False),
        "service": Provide(CollectionApiService, sync_to_thread=False),
        "params": Provide(provide_collection_params, sync_to_thread=False),
    }

    @get("/collection")
    async def get_collection_data(
        self,
        service: CollectionApiService,
        params: Annotated[CollectionRequestParams, Dependency(skip_validation=True)],
    ) -> CollectionResponse:
        """Возвращает страницу результатов сбора данных."""
        return await service.get_collection_grid(params=params)

    @get("/collection/filters")
    async def get_collection_filters(
        self,
        service: CollectionApiService,
        hours_delta: int = 24,
        global_date: datetime | None = None,
    ) -> CollectionFilterOptionsResponse:
        """Возвращает список устройств, встречавшихся в collect_results за период."""
        params = CollectionFilterRequestParams(
            hours_delta=hours_delta,
            global_date=global_date,
        )
        return await service.get_filter_options(params=params)

    @get("/collection/{device_uid:str}")
    async def get_collection_detail(
        self,
        service: CollectionApiService,
        device_uid: str,
        started_at: int,
    ) -> CollectionDetailResponse:
        """Возвращает детальную информацию о запуске сбора данных."""
        return await service.get_run_detail(
            device_uid=device_uid,
            started_at_ms=started_at,
        )
