# src/apps/api/controllers/metrics.py
from datetime import datetime

from litestar import Controller, get
from litestar.di import Provide

from apps.api.clickhouse_backend import ClickhouseBackend
from libs.models.availability import BackendAvailabilityResponse


class AvailableApiController(Controller):
    path = "/api/v1/"
    tags = ["Backend JSON Metrics API"]

    dependencies = {
        "store": Provide(ClickhouseBackend, sync_to_thread=False),
    }

    @get("/availability")
    async def get_availability_data(
        self,
        store: ClickhouseBackend,
        hours_delta: int,
        global_date: datetime,
    ) -> BackendAvailabilityResponse:
        """Возвращает срез состояния пула устройств."""
        result = await store.get_devices_availability(
            hours_delta=hours_delta,
            global_date=global_date,
        )
        if not result:
            # TODO ... не то
            return BackendAvailabilityResponse(online_count=0, offline_count=0)

        return BackendAvailabilityResponse(
            online_count=result.cur_online,
            offline_count=result.cur_offline,
        )
