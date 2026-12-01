# src/apps/web/web.py
from litestar import Controller, get
from litestar.response import Redirect, Template


class WebUiController(Controller):
    tags = ["Web UI Pages"]

    @get("/")
    async def home_page(self) -> Template:
        return Template(
            template_name="base.html",
            context={
                "title": "Обзор",
                "initial_page": "overview",
            },
        )

    @get("/overview")
    async def overview_page(self) -> Redirect:
        return Redirect("/")

    @get("/availability")
    async def availability_page(self) -> Template:
        return Template(
            template_name="base.html",
            context={
                "title": "Доступность устройств",
                "initial_page": "availability",
            },
        )

    @get("/collection")
    async def collection_page(self) -> Template:
        return Template(
            template_name="base.html",
            context={
                "title": "Сбор данных",
                "initial_page": "collection",
            },
        )

    @get("/events")
    async def events_page(self) -> Template:
        return Template(
            template_name="base.html",
            context={
                "title": "События",
                "initial_page": "events",
            },
        )

    @get("/reports")
    async def reports_page(self) -> Template:
        return Template(template_name="empty.html", context={"title": "Отчеты"})

    @get("/notifications")
    async def notifications_page(self) -> Template:
        return Template(template_name="empty.html", context={"title": "Уведомления"})

    @get("/settings")
    async def settings_page(self) -> Template:
        return Template(template_name="empty.html", context={"title": "Настройки"})

    # TODO вынести в отдельный Контроллер
    @get("/pages/overview")
    async def htmx_overview_content(self) -> Template:
        return Template(template_name="pages/overview_content.html")

    @get("/pages/availability")
    async def htmx_availability_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Доступность устройств"})

    @get("/pages/collection")
    async def htmx_collection_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Сбор данных"})

    @get("/pages/events")
    async def htmx_events_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "События"})

    @get("/pages/reports")
    async def htmx_reports_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Отчеты"})

    @get("/pages/notifications")
    async def htmx_notifications_content(self) -> Template:
        return Template(template_name="pages/empty_content.html", context={"title": "Уведомления"})
