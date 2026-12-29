# src/apps/web/services/backend_client.py
import logging
from typing import Any

import httpx
from httpx._client import USE_CLIENT_DEFAULT, UseClientDefault
from litestar.exceptions import ServiceUnavailableException
from pydantic import BaseModel, ValidationError

from libs.null_logger import NullLogger


class BackendClient:
    _http_client: httpx.AsyncClient
    _logger: logging.Logger

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        logger: logging.Logger | None = None,
    ) -> None:
        self._logger = logger or NullLogger(__name__)
        self._http_client = http_client

    async def get[T: BaseModel](
        self,
        url: str,
        params: dict | BaseModel,  # TODO оставить только BaseModel!
        model: type[T],
        *,
        timeout: httpx.Timeout | UseClientDefault = USE_CLIENT_DEFAULT,
    ) -> T:
        query_params: dict[str, Any]
        if isinstance(params, (BaseModel,)):
            query_params = params.model_dump(
                mode="json",
                exclude_none=True,
                exclude_defaults=True,
            )
        elif isinstance(params, dict):
            query_params = params
        else:
            raise NotImplementedError()

        try:
            response = await self._http_client.get(
                url,
                params=query_params,
                timeout=timeout,
            )
            response.raise_for_status()
            json_response = response.json()

        except (httpx.HTTPError, ValueError):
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
            # TODO наверное стоит переписать на свои эксепшены. И ловить их на миддле
            raise
