from enum import Enum


class EventLevel(int, Enum):
    """Перечисление уровней логирования со связанными свойствами."""

    CRITICAL = 1
    ERROR = 2
    WARNING = 3
    INFO = 4
    DEBUG = 5

    @property
    def info(self) -> str:
        mapping = {
            self.CRITICAL: "Критично",
            self.ERROR: "Ошибка",
            self.WARNING: "Предупреждение",
            self.INFO: "Информация",
            self.DEBUG: "Отладка",
        }
        return mapping.get(self, "unknown")

    @property
    def color(self) -> str:
        mapping = {
            self.CRITICAL: "#ef4444",  # rose-500
            self.ERROR: "#f97316",  # orange-500
            self.WARNING: "#eab308",  # amber-500
            self.INFO: "#3b82f6",  # blue-500
            self.DEBUG: "green",
        }
        return mapping.get(self, "green")

    @property
    def badge_color(self) -> str:
        mapping = {
            self.CRITICAL: "rose",  # rose-500
            self.ERROR: "amber",  # orange-500
            self.WARNING: "#sky",  # amber-500
            self.INFO: "green",  # blue-500
            self.DEBUG: "green",
        }
        return mapping.get(self, "green")
