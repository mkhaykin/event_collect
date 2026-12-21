from datetime import datetime

from pydantic import BaseModel, computed_field


class DeviceItem(BaseModel):
    uid: str
    ip: str
    uptime_sec: int | None
    last_ping_ms: float | None
    last_check: int | None


class BackendDeviceTableResponse(BaseModel):
    devices: list[DeviceItem]


# TODO добавить поле, когда последний раз отвечали корректно.
#  Сейчас есть только то, когда опрашивали. Может быть время downtime?
class DeviceItemContext(BaseModel):
    uid: str
    ip: str
    uptime_sec: int | None
    last_ping_ms: float | None
    last_check: int | None

    def is_online(self) -> bool:
        return self.uptime_sec is not None and self.uptime_sec > 0

    @computed_field
    def last_ping_ms_str(self) -> str:
        if self.last_ping_ms is not None:
            return f"{round(self.last_ping_ms, 2):.2f}"
        return ""

    @computed_field
    def last_check_str(self) -> str:
        if self.last_check:
            return datetime.fromtimestamp(self.last_check).strftime("%Y-%m-%d %H:%M:%S")
        return ""

    @computed_field
    def uptime(self) -> "str":
        if self.uptime_sec is None:
            return "—"

        days, seconds = divmod(self.uptime_sec, 86400)
        ans = []
        if days:
            ans.append((days, "days"))

        hours, seconds = divmod(seconds, 3600)
        if hours:
            ans.append((hours, "h"))

        minutes, seconds = divmod(seconds, 60)
        if minutes:
            ans.append((minutes, "m"))

        if seconds:
            ans.append((seconds, "sec"))

        return ", ".join(f"{str(n)} {p}" for (n, p) in ans)

    @computed_field
    def status(self) -> "str":
        return "online" if self.is_online() else "offline"

    @computed_field
    def status_color(self) -> "str":
        return "emerald" if self.is_online() else "rose"


class DeviceTableContext(BaseModel):
    devices: list[DeviceItemContext]
    header: list[str] = [
        "uid",
        "ip",
        "uptime_sec",
        "uptime",
        "last_ping_ms",
        "last_check",
        "status",
        "status_color",
    ]
