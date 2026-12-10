# libs/collector/config.py
import json
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class CollectResult:
    """
    Стандартизированная модель результатов сбора данных.
    Возвращается из BaseCollectAction.
    Используется для сохранения результатов выполнения в ClickHouse
    """

    device_uid: str
    device_ip: str

    is_success: bool
    error_message: str = ""

    started_at: int = field(default_factory=lambda: int(time.time() * 1000))
    finished_at: int = field(default_factory=lambda: int(time.time() * 1000))

    collected_rows: int = field(default=-1)
    collected_bytes: int = field(default=-1)

    payload: dict[str, Any] = field(default_factory=dict)

    @property
    def table_name(self) -> str:
        return "collect_results"

    def to_row(self) -> tuple:
        return (
            self.device_uid,
            self.device_ip,
            self.is_success,
            self.error_message,
            self.started_at,
            self.finished_at,
            self.collected_rows,
            self.collected_bytes,
            json.dumps(self.payload),
        )

    @classmethod
    def get_columns(cls) -> tuple[str, ...]:
        return (
            "device_uid",
            "device_ip",
            "is_success",
            "error_message",
            "started_at",
            "finished_at",
            "collected_rows",
            "collected_bytes",
            "payload",
        )

    @property
    def execution_time_sec(self) -> float:
        return max(0.0, (self.finished_at - self.started_at) / 1000.0)


@dataclass(frozen=True, slots=True)
class DeviceOnlineCommand:
    """Внутренняя команда на постановку устройства в расписание."""

    device_uid: str
    received_at: float = time.time()


@dataclass(frozen=True, slots=True)
class DeviceOfflineCommand:
    """Внутренняя command на удаление устройства из расписания."""

    device_uid: str
    received_at: float = time.time()


@dataclass(frozen=True, slots=True)
class DeviceUpdatedCommand:
    """Внутренняя command на обновление конфигурации устройства и переделки расписания."""

    device_uid: str
    received_at: float = time.time()


@dataclass(frozen=True, slots=True)
class JobFinishedCommand:
    """Команда завершения выполнения задачи сбора для обновления JobScheduler."""

    task_uid: str
    is_success: bool
    result: CollectResult | None = None
