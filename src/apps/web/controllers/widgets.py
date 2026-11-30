# src/apps/web/widgets.py
from litestar import Controller, get
from litestar.di import Provide
from litestar.response import Template

from apps.web.controllers.backend_client import BackendMetricsClient
from libs.models.availability import (
    AvailabilityWidgetContext,
    BackendAvailabilityResponse,
)
from libs.models.collection_summary import (
    BackendCollectionSummaryResponse,
    CollectionSummaryWidgetContext,
)
from libs.models.device_table import (
    BackendDeviceTableResponse,
    DeviceItemContext,
    DeviceTableContext,
)
from libs.models.event_level import EventLevel
from libs.models.events_categories import (
    BackendEventsCategoriesResponse,
    EventsCategoriesContext,
    EventsCategoriesItemContext,
)
from libs.models.recent_events import (
    BackendRecentEventsResponse,
    EventItemContext,
    RecentEventsContext,
)
from libs.models.response_quality import (
    BackendResponseQualityResponse,
    ResponseQualityWidgetContext,
)


class WebUiWidgetsController(Controller):
    path = "/components"
    tags = ["Web UI HTMX Components"]

    dependencies = {"metrics_client": Provide(BackendMetricsClient, sync_to_thread=False)}

    @get("/availability")
    async def get_availability_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_date: str | None = None,
    ) -> Template:
        """СТРОКА 1: Рендерит доступность устройств."""
        dto: BackendAvailabilityResponse = await metrics_client.get_availability(
            period=global_period,
            date=global_date,
        )
        view_context = AvailabilityWidgetContext(
            online_count=dto.online_count,
            offline_count=dto.offline_count,
        )

        return Template(template_name="widgets/device_availability.html", context=view_context.model_dump())

    @get("/response-quality")
    async def get_response_quality_widget(  # TODO переименовать в компоненты
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_date: str | None = None,
    ) -> Template:
        """СТРОКА 1: Рендерит качество отклика."""
        dto: BackendResponseQualityResponse = await metrics_client.get_response_quality(
            period=global_period,
            date=global_date,
        )
        view_context = ResponseQualityWidgetContext(
            avg_ping_ms=dto.avg_ping_ms,
            drop_pct=dto.drop_pct,
        )
        return Template(template_name="widgets/response_quality.html", context=view_context.model_dump())

    @get("/collection-summary")
    async def get_collection_summary_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",  # noqa: ARG002
        global_date: str = "",  # noqa: ARG002
    ) -> Template:
        """СТРОКА 1: Рендерит информацию по сбору данных."""
        dto: BackendCollectionSummaryResponse = await metrics_client.get_collection_summary(
            period=global_period,
            date=global_date,
        )
        view_context = CollectionSummaryWidgetContext(
            total_bytes=dto.total_bytes,
            speed_pct=dto.speed_pct,
        )
        return Template(template_name="widgets/data_collection.html", context=view_context.model_dump())

    @get("/device-table")
    async def get_device_table_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_date: str = "",
    ) -> Template:
        """СТРОКА 2: Рендерит расширенную таблицу хостов."""
        dto: BackendDeviceTableResponse = await metrics_client.get_device_table(
            period=global_period,
            date=global_date,
        )
        view_context = DeviceTableContext(
            devices=[
                DeviceItemContext(
                    uid=device.uid,
                    ip=device.ip,
                    uptime_sec=device.uptime_sec,
                    last_ping_ms=device.last_ping_ms,
                    last_check=device.last_check,
                )
                for device in dto.devices
            ],
        )
        return Template(template_name="widgets/device_table.html", context=view_context.model_dump())

    @get("/collection-details")
    async def get_collection_details_component(
        self,
        global_period: str = "1d",  # noqa: ARG002
        global_date: str = "",  # noqa: ARG002
        tab: str = "periods",  # Варианты: periods, sources, types
    ) -> Template:
        """СТРОКА 2: Детализация объема сбора логов с динамическими табами."""
        # TODO подумать и переделать ...
        if tab == "sources":
            # Вариант Б: По источникам (Круговая диаграмма)
            mock_data = [45.2, 30.1, 15.4, 9.3]  # % распределения по серверам
            return Template(
                template_name="widgets/collection_details_sources.html",
                context={"chart_data": mock_data, "active_tab": "sources"},
            )

        elif tab == "types":
            # Вариант В: По типам (Столбчатая диаграмма)
            mock_data = [120, 85, 45, 10]  # Количество тысяч событий
            return Template(
                template_name="widgets/collection_details_types.html",
                context={"chart_data": mock_data, "active_tab": "types"},
            )

        # Вариант А (Дефолт): По периодам (Линейный график)
        mock_data = [12.4, 15.1, 11.2, 18.4, 22.1, 14.8, 19.3]
        return Template(
            template_name="widgets/collection_details_periods.html",
            context={"chart_data": mock_data, "active_tab": "periods"},
        )

    @get("/events-categories")
    async def get_events_categories_component(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_date: str | None = None,
    ) -> Template:
        """СТРОКА 3: Детальное соотношение логов Windows по категориям."""
        dto: BackendEventsCategoriesResponse = await metrics_client.get_events_categories(
            period=global_period,
            date=global_date,
        )

        count = sum(item.count for item in dto.categories)
        view_context = EventsCategoriesContext(
            total_count=count,
            categories=[
                EventsCategoriesItemContext(
                    level=EventLevel(category.level),
                    count=category.count,
                    pct=str(round(100 * category.count / count, 2)) if category.count else "-",
                )
                for category in dto.categories
            ],
        )
        return Template(template_name="widgets/events_categories.html", context=view_context.model_dump())

    @get("/recent-events")
    async def get_recent_events_component(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_date: str | None = None,
    ) -> Template:
        """СТРОКА 3: Рендерит ленту последних системных алертов."""
        dto: BackendRecentEventsResponse = await metrics_client.get_recent_events(
            period=global_period,
            date=global_date,
        )

        view_context = RecentEventsContext(
            events=[
                EventItemContext(
                    timestamp=event.timestamp,
                    level=EventLevel(event.level),
                    host=event.host,
                    ip=event.ip,
                    msg=event.msg,
                )
                for event in dto.events
            ],
        )
        return Template(template_name="widgets/recent_events.html", context=view_context.model_dump())
