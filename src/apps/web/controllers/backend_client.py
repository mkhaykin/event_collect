# src/apps/web/backend_client.py
import logging
from datetime import datetime

import httpx
from litestar.exceptions import ServiceUnavailableException
from pydantic import BaseModel, ValidationError

from libs.models.availability import BackendAvailabilityResponse
from libs.models.collection_details import (
    BackendCollectionDetailsPeriodsResponse,
    BackendCollectionDetailsSourcesResponse,
    BackendCollectionDetailsTypesResponse,
)
from libs.models.collection_summary import BackendCollectionSummaryResponse
from libs.models.device_table import BackendDeviceTableResponse
from libs.models.events_categories import BackendEventsCategoriesResponse
from libs.models.recent_events import BackendRecentEventsResponse
from libs.models.response_quality import BackendResponseQualityResponse
from libs.null_logger import NullLogger


class BackendMetricsClient:
    # TODO Клиент анемичный, почти полная копипаста методов.
    #  Напрашивается на переделку, но пока не до этого
    def __init__(
        self,
        base_url: str = "http://api:8000/api/v1/metrics",
        *,
        timeout: int = 3,
        logger: logging.Logger | None = None,
    ) -> None:
        self._base_url = base_url
        self._timeout = timeout
        self._logger = logger or NullLogger(__name__)

    async def _get[T: BaseModel](
        self,
        url: str,
        params: dict,
        model: type[T],
    ) -> T:
        async with httpx.AsyncClient(
            base_url=self._base_url,
            timeout=self._timeout,
        ) as client:
            try:
                response = await client.get(
                    url,
                    params=params,
                )
                json_response = response.json()
                response.raise_for_status()

            except (httpx.HTTPError, httpx.TimeoutException):
                self._logger.exception(
                    "Ошибка запроса к бэку %s, params %s",
                    url,
                    str(params),
                )

                raise ServiceUnavailableException(
                    detail="Внутренний сервис метрик временно недоступен.",
                ) from None

        try:
            return model.model_validate(json_response)
        except ValidationError:
            self._logger.exception(
                "Ошибка сборки модели %s из %s",
                model.__class__.__name__,
                json_response,
            )
            raise

    async def get_availability(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendAvailabilityResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/availability",
            params=params,
            model=BackendAvailabilityResponse,
        )

    async def get_response_quality(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendResponseQualityResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/response_quality",
            params=params,
            model=BackendResponseQualityResponse,
        )

    async def get_collection_summary(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendCollectionSummaryResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/collection_summary",
            params=params,
            model=BackendCollectionSummaryResponse,
        )

    async def get_device_table(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendDeviceTableResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/device_table",
            params=params,
            model=BackendDeviceTableResponse,
        )

    async def get_recent_events(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendRecentEventsResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/recent_events",
            params=params,
            model=BackendRecentEventsResponse,
        )

    async def get_events_categories(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendEventsCategoriesResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/events_categories",
            params=params,
            model=BackendEventsCategoriesResponse,
        )

    async def get_collection_details_periods(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendCollectionDetailsPeriodsResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/collection_details_periods",
            params=params,
            model=BackendCollectionDetailsPeriodsResponse,
        )

    async def get_collection_details_sources(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendCollectionDetailsSourcesResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/collection_details_sources",
            params=params,
            model=BackendCollectionDetailsSourcesResponse,
        )

    async def get_collection_details_types(
        self,
        period: str = "1d",
        date: datetime | None = None,
    ) -> BackendCollectionDetailsTypesResponse:
        params = {
            "global_period": period,
        }
        if date:
            params.update({"global_date": date.replace(tzinfo=None).isoformat()})

        return await self._get(
            "/collection_details_types",
            params=params,
            model=BackendCollectionDetailsTypesResponse,
        )
