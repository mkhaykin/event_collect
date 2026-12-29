import logging
from urllib.parse import quote

from apps.web.services.backend_client import BackendClient
from apps.web.services.models.collection import (
    CollectionDetailContext,
    CollectionFilterOptions,
    CollectionGridContext,
    CollectionRowContext,
    FilterOption,
)
from libs.models.collection_api_response import (
    CollectionDetailRequestParams,
    CollectionDetailResponse,
    CollectionFilterOptionsResponse,
    CollectionResponse,
)
from libs.models.collection_request_params import (
    CollectionFilterRequestParams,
    CollectionRequestParams,
)
from libs.null_logger import NullLogger


class CollectionService:
    def __init__(
        self,
        backend_client: BackendClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._backend_client = backend_client
        self._logger = logger or NullLogger(__name__)

    async def get_collection_grid(
        self,
        params: CollectionRequestParams,
    ) -> CollectionGridContext:
        answer = await self._backend_client.get(
            "/collection",
            params=params,
            model=CollectionResponse,
        )
        items = [CollectionRowContext.model_validate(item) for item in answer.items]
        offset = (params.page - 1) * params.page_size
        total_pages = max(
            1,
            (answer.total_count + params.page_size - 1) // params.page_size,
        )
        return CollectionGridContext(
            runs=items,
            page=params.page,
            total_pages=total_pages,
            offset=offset,
            total_count=answer.total_count,
        )

    async def get_collection_filters(
        self,
        params: CollectionFilterRequestParams,
    ) -> CollectionFilterOptions:
        answer = await self._backend_client.get(
            "/collection/filters",
            params=params,
            model=CollectionFilterOptionsResponse,
        )
        result = CollectionFilterOptions(
            statuses=[
                FilterOption(value="1", label="Успешно"),
                FilterOption(value="0", label="Ошибка"),
            ],
            devices=[FilterOption(value=uid, label=uid) for uid in answer.devices],
        )
        self._logger.debug(f"get_collection_filters: {result}")
        return result

    async def get_collection_detail(
        self,
        device_uid: str,
        params: CollectionDetailRequestParams,
    ) -> CollectionDetailContext:
        encoded_uid = quote(device_uid, safe="")
        answer = await self._backend_client.get(
            f"/collection/{encoded_uid}",
            params=params,
            model=CollectionDetailResponse,
        )
        return CollectionDetailContext.model_validate(answer)
