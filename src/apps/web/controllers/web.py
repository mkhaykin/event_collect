# src/apps/web/web.py
from litestar import Controller, get
from litestar.response import Redirect, Template


class WebUiController(Controller):
    tags = ["Web UI Pages"]

    @get("/")
    async def home_page(self) -> Template:
        return Template(
            template_name="default.html",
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
            template_name="default.html",
            context={
                "title": "Доступность устройств",
                "initial_page": "availability",
            },
        )

    @get("/collection")
    async def collection_page(self) -> Template:
        return Template(
            template_name="default.html",
            context={
                "title": "Сбор данных",
                "initial_page": "collection",
            },
        )

    @get("/events")
    async def events_page(self) -> Template:
        return Template(
            template_name="default.html",
            context={
                "title": "Сбор данных",
                "initial_page": "events",
            },
        )

    @get("/reports")
    async def reports_page(self) -> Template:
        return Template(
            template_name="default.html",
            context={
                "title": "Отчеты",
                "initial_page": "reports",
            },
        )

    @get("/notifications")
    async def notifications_page(self) -> Template:
        return Template(
            template_name="default.html",
            context={
                "title": "Уведомления",
                "initial_page": "notifications",
            },
        )

    @get("/settings")
    async def settings_page(self) -> Template:
        return Template(
            template_name="default.html",
            context={
                "title": "Настройки",
                "initial_page": "settings",
            },
        )
