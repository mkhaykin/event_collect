import logging
from datetime import datetime

from pydantic import BaseModel

from apps.web.services.backend_client import BackendClient
from libs.null_logger import NullLogger


class AvailabilityContext(BaseModel):
    # Это то, что мы будем возвращать на Контроллер
    ...


class AvailabilityResponse(BaseModel):
    # Это то, что мы будем получать от API (общая модель, тут для компактности)
    ...


class AvailabilityQueryParams(BaseModel):
    # это подготовленные параметры
    global_date: datetime
    hours_delta: int


class AvailabilityService:
    _backend_client: BackendClient
    _logger: logging.Logger

    def __init__(
        self,
        backend_client: BackendClient,
        *,
        logger: logging.Logger | None = None,
    ) -> None:
        self._logger = logger or NullLogger(__name__)
        self._backend_client = backend_client

    async def get_availability(
        self,
        params: AvailabilityQueryParams,
    ) -> AvailabilityContext:
        answer = await self._backend_client.get(  # noqa: F841
            "/availability",
            params=params.model_dump(),
            model=AvailabilityResponse,
        )
        # тут собираем ответ используя answer
        result = AvailabilityContext()
        return result
