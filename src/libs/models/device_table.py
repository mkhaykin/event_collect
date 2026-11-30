from pydantic import BaseModel, computed_field


class DeviceItem(BaseModel):
    uid: str
    ip: str
    uptime_sec: int | None
    last_ping_ms: int | None
    last_check: str | None


class BackendDeviceTableResponse(BaseModel):
    devices: list[DeviceItem]


class DeviceItemContext(BaseModel):
    uid: str
    ip: str
    uptime_sec: int | None
    last_ping_ms: int | None
    last_check: str | None

    def is_online(self) -> bool:
        return self.uptime_sec is not None and self.uptime_sec > 0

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
