import logging
from datetime import timedelta

from litestar.exceptions import NotFoundException

from apps.api.store.collection_dto import CollectionDbFilter
from apps.api.store.collection_storage import CollectionStorage
from libs.models.collection_api_response import (
    CollectionDetailResponse,
    CollectionFilterOptionsResponse,
    CollectionItem,
    CollectionResponse,
)
from libs.models.collection_request_params import (
    CollectionFilterRequestParams,
    CollectionRequestParams,
)
from libs.normalize import normalize_utc_naive
from libs.null_logger import NullLogger


class CollectionApiService:
    def __init__(
        self,
        storage: CollectionStorage,
        logger: logging.Logger | None = None,
    ) -> None:
        self._storage = storage
        self._logger = logger or NullLogger(__name__)

    async def get_collection_grid(
        self,
        params: CollectionRequestParams,
    ) -> CollectionResponse:
        date_to = normalize_utc_naive(params.global_date)
        date_from = date_to - timedelta(hours=params.hours_delta)
        self._logger.warning("params: %s", params)
        db_filter = CollectionDbFilter(
            date_from=date_from,
            date_to=date_to,
            statuses=tuple(params.is_success),
            device_uids=tuple(params.device_uid),
            search=params.q.strip(),
            limit=params.page_size,
            offset=(params.page - 1) * params.page_size,
        )

        rows = await self._storage.get_runs(db_filter)
        total_count = await self._storage.count_runs(db_filter)

        items = [
            CollectionItem(
                device_uid=row.device_uid,
                device_ip=row.device_ip,
                is_success=row.is_success,
                error_message=row.error_message,
                started_at=row.started_at,
                finished_at=row.finished_at,
                collected_rows=row.collected_rows,
                collected_bytes=row.collected_bytes,
            )
            for row in rows
        ]
        return CollectionResponse(
            date_from=date_from,
            date_to=date_to,
            total_count=total_count,
            items=items,
        )

    async def get_filter_options(
        self,
        params: CollectionFilterRequestParams,
    ) -> CollectionFilterOptionsResponse:
        date_to = normalize_utc_naive(params.global_date)
        date_from = date_to - timedelta(hours=params.hours_delta)
        devices = await self._storage.get_device_uids(date_from, date_to)
        return CollectionFilterOptionsResponse(devices=devices)

    async def get_run_detail(
        self,
        device_uid: str,
        started_at_ms: int,
    ) -> CollectionDetailResponse:
        row = await self._storage.get_run_detail(device_uid, started_at_ms)
        if row is None:
            raise NotFoundException(
                detail=f"Запуск сбора для {device_uid} не найден.",
            )
        return CollectionDetailResponse(
            device_uid=row.device_uid,
            device_ip=row.device_ip,
            is_success=row.is_success,
            error_message=row.error_message,
            started_at=row.started_at,
            finished_at=row.finished_at,
            collected_rows=row.collected_rows,
            collected_bytes=row.collected_bytes,
            payload=row.payload,
        )
