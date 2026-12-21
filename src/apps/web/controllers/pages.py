# src/apps/web/web.py
from litestar import Controller, get
from litestar.response import Template


class WebHtmxPagesController(Controller):
    tags = ["Web HTMX pages"]

    path = "/pages"

    @get("/overview")
    async def htmx_overview_content(self) -> Template:
        return Template(template_name="pages/overview_content.html")

    @get("/availability")
    async def htmx_availability_content(self) -> Template:
        return Template(
            template_name="pages/availability_content.html",
            context={"title": "Доступность устройств"},
        )

    @get("/collection")
    async def htmx_collection_content(self) -> Template:
        return Template(
            template_name="pages/collection_content.html",
            context={"title": "Сбор данных"},
        )

    @get("/events")
    async def htmx_events_content(self) -> Template:
        return Template(template_name="pages/events_content.html", context={"title": "События"})

    @get("/reports")
    async def htmx_reports_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Отчеты"})

    @get("/notifications")
    async def htmx_notifications_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Уведомления"})

    @get("/settings")
    async def htmx_settings_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Настройки"})
