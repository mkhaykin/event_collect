import logging
from datetime import timedelta

from apps.api.store.availability_dto import (
    AvailabilityDbFilter,
    AvailabilityDetailDbFilter,
)
from apps.api.store.availability_storage import (
    AvailabilityStorage,
)
from libs.models.availability_api_response import (
    AvailabilityDeviceItem,
    AvailabilityDevicesResponse,
)
from libs.models.availability_detail import (
    AvailabilityDetailResponse,
    AvailabilityLatencyPoint,
    AvailabilityTransitionItem,
)
from libs.models.availability_request_params import (
    AvailabilityDetailRequestParams,
    AvailabilityRequestParams,
)
from libs.normalize import normalize_utc_naive
from libs.null_logger import NullLogger


class AvailableApiService:
    def __init__(
        self,
        storage: AvailabilityStorage,
        logger: logging.Logger | None = None,
    ) -> None:
        self._logger = logger or NullLogger(__name__)
        self._storage = storage

    async def get_availability(
        self,
        params: AvailabilityRequestParams,
    ) -> AvailabilityDevicesResponse:
        date_to = normalize_utc_naive(params.global_date)
        date_from = date_to - timedelta(hours=params.hours_delta)
        self._logger.debug("params: %s", params)

        db_filter = AvailabilityDbFilter(
            date_from=date_from,
            date_to=date_to,
            statuses=tuple(params.status),
            search=params.q.strip(),
            sort_by=params.sort_by,
            sort_dir=params.sort_dir.upper(),
            limit=params.page_size,
            offset=(params.page - 1) * params.page_size,
        )

        rows = await self._storage.get_devices(db_filter)

        items = [
            AvailabilityDeviceItem(
                uid=row.uid,
                name=row.name,
                ip=row.ip,
                status="online" if row.status == "online" else "offline",
                latency_ms=row.latency_ms,
                packet_loss=row.packet_loss,
                last_probe_at=row.last_probe_at,
                state_changed_at=row.state_changed_at,
                error_message=row.error_message,
                duration_seconds=row.duration_seconds,
            )
            for row in rows
        ]
        return AvailabilityDevicesResponse(
            date_from=date_from,
            date_to=date_to,
            items=items,
        )

    async def get_availability_detail(
        self,
        params: AvailabilityDetailRequestParams,
    ) -> AvailabilityDetailResponse | None:
        self._logger.debug("params: %s", params)

        date_to = normalize_utc_naive(params.global_date)
        date_from = date_to - timedelta(hours=params.hours_delta)

        db_filter = AvailabilityDetailDbFilter(
            date_from=date_from,
            date_to=date_to,
            uid=params.device_uid,
        )

        device = await self._storage.get_device_summary(db_filter)
        if device is None:
            return None

        latency_rows = await self._storage.get_device_latency_series(db_filter)
        latency = [
            AvailabilityLatencyPoint(
                bucket_at=latency_row.bucket_at,
                avg_latency_ms=latency_row.avg_latency_ms,
            )
            for latency_row in latency_rows
        ]

        transitions_rows = await self._storage.get_device_transitions(db_filter)
        transitions = [
            AvailabilityTransitionItem(
                changed_at=transition_row.changed_at,
                status="online" if transition_row.status == "online" else "offline",
                duration_seconds=transition_row.duration_seconds,
                is_current=transition_row.is_current,
                reason=transition_row.reason,
            )
            for transition_row in transitions_rows
        ]

        return AvailabilityDetailResponse(
            uid=device.uid,
            name=str(device.uid),  # TODO исправить когда затянем имя
            ip=device.ip,
            status="online" if device.status == "online" else "offline",
            sla_pct=device.sla_pct,
            avg_latency_ms=device.avg_latency_ms,
            avg_packet_loss=device.avg_packet_loss,
            latency_points=latency,
            transitions=transitions,
        )
