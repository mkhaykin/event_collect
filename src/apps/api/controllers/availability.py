# src/apps/api/controllers/metrics.py
from http import HTTPStatus
from typing import Annotated

from litestar import Controller, Request, get
from litestar.di import Provide
from litestar.exceptions import HTTPException, ValidationException
from litestar.params import Dependency
from pydantic import ValidationError

from apps.api.services.available_api_service import (
    AvailableApiService,
)
from apps.api.store.availability_storage import AvailabilityStorage
from libs.models.availability_api_response import AvailabilityDevicesResponse
from libs.models.availability_detail import AvailabilityDetailResponse
from libs.models.availability_request_params import (
    AvailabilityDetailRequestParams,
    AvailabilityRequestParams,
)


def provide_availability_params(request: Request) -> AvailabilityRequestParams:
    logger = request.logger
    raw: dict[str, object] = dict(request.query_params)
    raw["status"] = request.query_params.getall("status", [])
    try:
        ans = AvailabilityRequestParams.model_validate(raw)
        logger.debug("параметры: %s", ans)
    except ValidationError as exc:
        logger.exception("Не могу собрать модель параметров")
        raise ValidationException(detail=str(exc.errors())) from exc

    return ans


def provide_availability_device_params(request: Request) -> AvailabilityDetailRequestParams:
    logger = request.logger
    raw: dict[str, object] = dict(request.query_params)
    try:
        ans = AvailabilityDetailRequestParams.model_validate(raw)
        logger.debug("параметры: %s", ans)
    except ValidationError as exc:
        logger.exception("Не могу собрать модель параметров")
        raise ValidationException(detail=str(exc.errors())) from exc

    return ans


class AvailableApiController(Controller):
    path = "/api/v1/"
    tags = ["Backend JSON Metrics API"]

    dependencies = {
        "service": Provide(AvailableApiService, sync_to_thread=False),
        "storage": Provide(AvailabilityStorage, sync_to_thread=False),
        "params": Provide(provide_availability_params, sync_to_thread=False),
        "device_params": Provide(provide_availability_device_params, sync_to_thread=False),
    }

    @get("/availability")
    async def get_availability_data(
        self,
        service: AvailableApiService,
        params: Annotated[AvailabilityRequestParams, Dependency(skip_validation=True)],
    ) -> AvailabilityDevicesResponse:
        """Возвращает срез состояния пула устройств."""
        return await service.get_availability(
            params=params,
        )

    @get("/availability-detail")
    async def get_availability_detail_data(
        self,
        service: AvailableApiService,
        device_params: Annotated[AvailabilityDetailRequestParams, Dependency(skip_validation=True)],
    ) -> AvailabilityDetailResponse:
        """Возвращает состояния устройств."""
        result = await service.get_availability_detail(
            params=device_params,
        )

        if result is None:
            raise HTTPException(status_code=HTTPStatus.NOT_FOUND)

        return result
