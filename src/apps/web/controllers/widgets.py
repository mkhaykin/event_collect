# src/apps/web/widgets.py
from datetime import datetime
from typing import Literal

from litestar import Controller, get
from litestar.di import Provide
from litestar.response import Template

from apps.web.controllers.backend_client import BackendMetricsClient
from libs.models.availability import (
    AvailabilityWidgetContext,
    BackendAvailabilityResponse,
)
from libs.models.collection_details import (
    BackendCollectionDetailsPeriodsResponse,
    BackendCollectionDetailsSourcesResponse,
    BackendCollectionDetailsTypesResponse,
    CollectionDetailsPeriodsContext,
    CollectionDetailsSourcesContext,
    CollectionDetailsTypesContext,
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
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """СТРОКА 1: Рендерит доступность устройств."""
        dto: BackendAvailabilityResponse = await metrics_client.get_availability(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = AvailabilityWidgetContext(
            online_count=dto.online_count,
            offline_count=dto.offline_count,
        )
        return Template(template_name="widgets/device_availability.html", context=view_context.model_dump())

    @get("/response-quality")
    async def get_response_quality_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """СТРОКА 1: Рендерит качество отклика."""
        dto: BackendResponseQualityResponse = await metrics_client.get_response_quality(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = ResponseQualityWidgetContext(
            avg_ping_ms=str(round(dto.avg_ping_ms, 2)) if dto.avg_ping_ms else "",
            drop_pct=str(dto.drop_pct),
        )
        return Template(template_name="widgets/response_quality.html", context=view_context.model_dump())

    @get("/collection-summary")
    async def get_collection_summary_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """СТРОКА 1: Рендерит информацию по сбору данных."""
        dto: BackendCollectionSummaryResponse = await metrics_client.get_collection_summary(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = CollectionSummaryWidgetContext(
            total_bytes=dto.total_bytes,
            total_rows=dto.total_rows,
        )
        return Template(template_name="widgets/collection_summary.html", context=view_context.model_dump())

    @get("/device-table")
    async def get_device_table_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """СТРОКА 2: Рендерит расширенную таблицу хостов."""
        dto: BackendDeviceTableResponse = await metrics_client.get_device_table(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = DeviceTableContext(
            devices=[
                DeviceItemContext(
                    uid=device.uid,
                    ip=device.ip,
                    uptime_sec=device.uptime_sec,
                    last_ping_ms=device.last_ping_ms
                    if (device.last_ping_ms and device.last_ping_ms > 0.0)
                    else None,
                    last_check=device.last_check,
                )
                for device in dto.devices
            ],
        )
        return Template(template_name="widgets/device_table.html", context=view_context.model_dump())

    @get("/collection-details")
    async def get_collection_details_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
        tab: Literal["periods", "sources", "types"] = "periods",
    ) -> Template:
        """СТРОКА 2: Детализация объема сбора логов с динамическими табами."""
        if tab == "sources":
            return await self._collection_details_sources(metrics_client, global_period, global_anchor_utc)

        elif tab == "types":
            return await self._collection_details_types(metrics_client, global_period, global_anchor_utc)

        return await self._collection_details_periods(metrics_client, global_period, global_anchor_utc)

    @staticmethod
    async def _collection_details_periods(
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        # Вариант А (Дефолт): По периодам (Линейный график)
        dto: BackendCollectionDetailsPeriodsResponse = await metrics_client.get_collection_details_periods(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = CollectionDetailsPeriodsContext(
            chart_data=dto.values,
            chart_labels=["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
        )
        return Template(
            template_name="widgets/collection_details_periods.html",
            context=view_context.model_dump(),
        )

    @staticmethod
    async def _collection_details_sources(
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        # Вариант Б: По источникам (Круговая диаграмма)
        dto: BackendCollectionDetailsSourcesResponse = await metrics_client.get_collection_details_sources(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = CollectionDetailsSourcesContext(
            chart_data=dto.values,
            chart_labels=["SRV-DB-01", "ROUTER-GW", "PC-201", "Другие"],
        )
        return Template(
            template_name="widgets/collection_details_sources.html",
            context=view_context.model_dump(),
        )

    @staticmethod
    async def _collection_details_types(
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        # Вариант В: По типам (Столбчатая диаграмма)
        dto: BackendCollectionDetailsTypesResponse = await metrics_client.get_collection_details_types(
            period=global_period,
            date=global_anchor_utc,
        )
        view_context = CollectionDetailsTypesContext(
            chart_data=dto.values,
            chart_labels=["Входы", "Ошибки ОС", "Трафик", "Аудит"],
        )
        return Template(
            template_name="widgets/collection_details_types.html",
            context=view_context.model_dump(),
        )

    @get("/events-categories")
    async def get_events_categories_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """СТРОКА 3: Детальное соотношение логов Windows по категориям."""
        dto: BackendEventsCategoriesResponse = await metrics_client.get_events_categories(
            period=global_period,
            date=global_anchor_utc,
        )

        count = sum(item.count for item in dto.categories)

        categories = [
            EventsCategoriesItemContext(
                level=EventLevel(category.level),
                count=category.count,
                pct=str(round(100 * category.count / count, 2)) if count else "-",
            )
            for category in dto.categories
        ]

        zero_cat = {item.value for item in EventLevel} - {category.level for category in dto.categories}
        for level in zero_cat:
            categories.append(
                EventsCategoriesItemContext(
                    level=EventLevel(level),
                    count=0,
                    pct=str(round(0, 2)) if count else "-",
                ),
            )

        # TODO подумать тут ли и так ли сортировать ...
        categories.sort(key=lambda item: item.level.value)

        view_context = EventsCategoriesContext(
            total_count=count,
            categories=categories,
        )
        return Template(template_name="widgets/events_categories.html", context=view_context.model_dump())

    @get("/recent-events")
    async def get_recent_events_widget(
        self,
        metrics_client: BackendMetricsClient,
        global_period: str = "1d",
        global_anchor_utc: datetime | None = None,
    ) -> Template:
        """СТРОКА 3: Рендерит ленту последних системных алертов."""
        dto: BackendRecentEventsResponse = await metrics_client.get_recent_events(
            period=global_period,
            date=global_anchor_utc,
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
