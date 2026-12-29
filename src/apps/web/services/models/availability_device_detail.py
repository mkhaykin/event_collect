from typing import Any

from pydantic import ConfigDict, computed_field

from libs.models.availability_detail import AvailabilityDetailResponse


def _format_duration(seconds: int) -> str:
    days, rem = divmod(seconds, 86_400)
    hours, rem = divmod(rem, 3_600)
    minutes = rem // 60
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


class AvailabilityDetailContext(AvailabilityDetailResponse):
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    def device(self) -> dict[str, Any]:
        is_online = self.status == "online"
        outages_count = sum(1 for tr in self.transitions if tr.status == "offline")
        return {
            "uid": self.uid,
            "name": self.name,
            "ip": self.ip,
            "status_label": "Online" if is_online else "Offline",
            "status_color": "emerald" if is_online else "rose",
            "sla_pct": f"{self.sla_pct:.2f}",
            "avg_latency": (f"{self.avg_latency_ms:.1f} ms" if self.avg_latency_ms is not None else "—"),
            "avg_loss": f"{self.avg_packet_loss:.1f}%",
            "outages_count": outages_count,
        }

    @computed_field
    def chart_labels(self) -> list[str]:
        return [pt.bucket_at.strftime("%H:%M") for pt in self.latency_points]

    @computed_field
    def chart_data(self) -> list[float | None]:
        return [
            None if pt.avg_latency_ms is None else round(pt.avg_latency_ms, 2) for pt in self.latency_points
        ]

    @computed_field
    def chart_theme(self) -> dict[str, str]:
        return {
            "border": "#38bdf8",
            "fill": "rgba(56, 189, 248, 0.08)",
            "tick": "#64748b",
            "grid": "#334155",
        }

    @computed_field(alias="transitions")
    def transitions_view(self) -> list[dict[str, str]]:
        rows: list[dict[str, str]] = []
        for tr in self.transitions:
            is_online = tr.status == "online"
            dur = _format_duration(tr.duration_seconds)
            if tr.is_current:
                dur = f"{dur} (текущий)"
            default_reason = "Восстановление отклика" if is_online else ""
            rows.append(
                {
                    "timestamp": tr.changed_at.strftime("%Y-%m-%d %H:%M:%S"),
                    "status_label": "Online" if is_online else "Offline",
                    "status_color": "emerald" if is_online else "rose",
                    "duration": dur,
                    "reason": tr.reason or default_reason,
                },
            )
        return rows
