from pydantic import BaseModel, ConfigDict, Field, computed_field

from libs.models.availability_api_response import AvailabilityDeviceItem


class AvailabilityDeviceContext(AvailabilityDeviceItem):
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    def status_label(self) -> "str":
        return self.status

    @computed_field
    def status_label_color(self) -> "str":
        return "emerald" if self.status == "online" else "rose"

    @computed_field
    def latency(self) -> str:
        return str(round(self.latency_ms * 100))

    @computed_field
    def packet_loss_text(self) -> str:
        return f"{str(round(self.packet_loss))} %"

    @computed_field
    def duration_text(self) -> str:
        if self.duration_seconds is None:
            return "-"

        days, rem = divmod(self.duration_seconds, 86_400)
        hours, rem = divmod(rem, 3_600)
        minutes = rem // 60
        if days:
            return f"{days}d {hours}h"
        if hours:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"

    @computed_field
    def state_changed_at_text(self) -> str:
        if self.state_changed_at is None:
            return "-"

        return self.state_changed_at.strftime("%Y-%m-%d %H:%M")

    @computed_field
    def last_probe_at_text(self) -> str:
        return self.last_probe_at.strftime("%Y-%m-%d %H:%M")


class AvailabilityContext(BaseModel):
    # Это то, что мы будем возвращать на Контроллер
    page: int
    total_pages: int
    offset: int
    total_count: int
    devices: list[AvailabilityDeviceContext] = Field(default_factory=list)
