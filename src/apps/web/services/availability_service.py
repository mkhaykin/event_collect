import logging

from pydantic import ValidationError

from apps.web.services.backend_client import BackendClient
from apps.web.services.models.availability_device_detail import (
    AvailabilityDetailContext,
)
from apps.web.services.models.availability_devices import (
    AvailabilityContext,
    AvailabilityDeviceContext,
)
from libs.models.availability_api_response import (
    AvailabilityDevicesResponse,
)
from libs.models.availability_detail import AvailabilityDetailResponse
from libs.models.availability_request_params import (
    AvailabilityDetailRequestParams,
    AvailabilityRequestParams,
)
from libs.null_logger import NullLogger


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
        params: AvailabilityRequestParams,
    ) -> AvailabilityContext:
        self._logger.debug("web params: %s", params)

        answer = await self._backend_client.get(  # noqa: F841
            "/availability",
            params=params,
            model=AvailabilityDevicesResponse,
        )

        devices = [AvailabilityDeviceContext.model_validate(item) for item in answer.items]

        return AvailabilityContext(
            devices=devices,
            page=1,
            offset=(params.page - 1) * params.page_size,
            total_pages=max(1, (len(devices) + params.page_size - 1) // params.page_size),
            total_count=len(devices),
        )

    async def get_availability_detail(
        self,
        params: AvailabilityDetailRequestParams,
    ) -> AvailabilityDetailContext:
        self._logger.debug("web params: %s", params)

        answer: AvailabilityDetailResponse = await self._backend_client.get(  # noqa: F841
            "/availability-detail",
            params=params,
            model=AvailabilityDetailResponse,
        )

        try:
            result = AvailabilityDetailContext.model_validate(answer)
        except ValidationError:
            self._logger.exception("Не смог собрать модель из %s", answer)
            raise

        return result
