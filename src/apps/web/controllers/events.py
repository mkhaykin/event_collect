from datetime import datetime

from litestar import Controller, get
from litestar.response import Template


class WebUiEventsController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    @get("/events-grid")
    async def get_events_grid(
        self,
        global_period: str = "1d",  # noqa: ARG002
        global_anchor_utc: datetime | None = None,  # noqa: ARG002
    ) -> Template:
        """Рендерит события."""
        view_context = {
            "events": [
                {
                    "event_record_id": 1045921,
                    "time_created": "2026-12-21 16:14:02.418",
                    "level_label": "Error",
                    "level_color": "rose",
                    "computer": "DC-01.corp.local",
                    "channel": "Security",
                    "event_id": 4625,
                    "provider_name": "Microsoft-Windows-Security-Auditing",
                    "message": "Учетной записи не удалось выполнить вход в систему. "
                    "Субъект: ИД безопасности: S-1-0-0, "
                    "Имя учетной записи: admin_test",
                },
                {
                    "event_record_id": 1045920,
                    "time_created": "2026-12-21 16:12:45.102",
                    "level_label": "Warning",
                    "level_color": "amber",
                    "computer": "SQL-NODE-01",
                    "channel": "Application",
                    "event_id": 18456,
                    "provider_name": "MSSQLSERVER",
                    "message": "Login failed for user 'sa'. Причина: пароль не "
                    "совпадает с паролем указанного имени входа. "
                    "[КЛИЕНТ: 10.20.14.88]",
                },
                {
                    "event_record_id": 1045919,
                    "time_created": "2026-12-21 16:10:11.890",
                    "level_label": "Critical",
                    "level_color": "rose",
                    "computer": "SRV-APP-02",
                    "channel": "System",
                    "event_id": 41,
                    "provider_name": "Microsoft-Windows-Kernel-Power",
                    "message": "Система перезагрузилась, завершив работу с ошибками. "
                    "Возможные причины ошибки: система перестала отвечать "
                    "на запросы или произошло критическое сбойное "
                    "отключение питания.",
                },
                {
                    "event_record_id": 1045918,
                    "time_created": "2026-12-21 16:08:30.005",
                    "level_label": "Info",
                    "level_color": "sky",
                    "computer": "DC-01.corp.local",
                    "channel": "System",
                    "event_id": 7036,
                    "provider_name": "Service Control Manager",
                    "message": "Служба 'Центр обновления Windows' перешла в состояние Остановлена.",
                },
            ],
            "page": 1,
            "total_pages": 12,
            "offset": 0,
            "total_count": 238,
        }
        return Template(
            template_name="blocks/events_grid.html",
            context=view_context,
        )

    @get("/events-filter")
    async def get_events_grid_filter(
        self,
    ) -> Template:
        """Рендерит панель фильтров (справочники из API)."""
        filter_options = {
            "levels": [
                {"value": "1", "label": "Critical"},
                {"value": "2", "label": "Error"},
                {"value": "3", "label": "Warning"},
                {"value": "4", "label": "Info"},
            ],
            "channels": [
                {"value": "Security", "label": "Security"},
                {"value": "System", "label": "System"},
                {"value": "Application", "label": "Application"},
            ],
            "computers": [
                {"value": "DC-01.corp.local", "label": "DC-01.corp.local"},
                {"value": "SRV-APP-02", "label": "SRV-APP-02"},
                {"value": "SQL-NODE-01", "label": "SQL-NODE-01"},
            ],
        }

        return Template(
            template_name="blocks/events_grid_filter.html",
            context=filter_options,
        )

    @get("/event-detail/{record_id:int}")
    async def get_events_grid_detail(
        self,
        record_id: int,  # noqa: ARG002
        computer: str,  # noqa: ARG002
    ) -> Template:
        """Рендерит модальное окно деталей события."""
        detail_options = {
            "event": {
                "event_record_id": 1045921,
                "event_id": 4625,
                "level_label": "Error",
                "level_color": "rose",
                "computer": "DC-01.corp.local",
                "channel": "Security",
                "provider_name": "Microsoft-Windows-Security-Auditing",
                "time_created": "2026-12-21 16:14:02.418124",
                "collected_at": "2026-12-21 16:14:05.110",
                "user_id": "S-1-5-18",
                "process_id": 684,
                "thread_id": 4120,
                "task": 12544,
                "opcode": 0,
                "version": 0,
                "collector_host": "win-collector-01.corp.local",
                "script_version": "v1.4.2",
                "message": (
                    "Учетной записи не удалось выполнить вход в систему.\n\n"
                    "Субъект:\n"
                    "\tИД безопасности:\t\tS-1-5-18\n"
                    "\tИмя учетной записи:\t\tDC-01$\n"
                    "\tДомен учетной записи:\t\tCORP\n\n"
                    "Сведения об ошибке:\n"
                    "\tПричина ошибки:\t\tНеизвестное имя пользователя или неверный пароль.\n"
                    "\tСостояние:\t\t\t0xC000006D\n"
                    "\tПодсостояние:\t\t0xC0000064"
                ),
                "event_data": (
                    "{\n"
                    '  "SubjectUserSid": "S-1-5-18",\n'
                    '  "SubjectUserName": "DC-01$",\n'
                    '  "TargetUserName": "admin_test",\n'
                    '  "TargetDomainName": "CORP",\n'
                    '  "Status": "0xc000006d",\n'
                    '  "SubStatus": "0xc0000064",\n'
                    '  "LogonType": "3",\n'
                    '  "IpAddress": "10.20.14.88",\n'
                    '  "IpPort": "54321"\n'
                    "}"
                ),
                "user_data": "{}",
                "provider_guid": "{54849625-5478-4994-A5BA-3E3B0328C30D}",
                "keywords": "0x8010000000000000",
                "activity_id": "{A1B2C3D4-E5F6-7890-1234-567890ABCDEF}",
                "related_activity_id": "",
                "binary_data": "0000: 45 72 72 6F 72 20 4C 6F   Error Lo\n"
                "0008: 67 6F 6E 20 46 61 69 6C   gon Fail",
            },
        }

        return Template(
            template_name="blocks/events_grid_detail.html",
            context=detail_options,
        )
