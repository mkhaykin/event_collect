# apps/api/main.py
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from clickhouse_connect.driver import AsyncClient
from litestar import Litestar, Request, Response, get
from litestar.datastructures import State
from litestar.di import Provide
from litestar.status_codes import HTTP_204_NO_CONTENT
from litestar.types import Logger

from apps.api.controllers.availability import AvailableApiController
from apps.api.controllers.collection import CollectionApiController
from apps.api.controllers.events import EventsApiController
from apps.api.controllers.health import HealthController
from apps.api.controllers.metrics import MetricsApiController
from libs.logging_config import logging_config
from libs.store import get_client


@get("/")
async def async_hello_world() -> dict[str, str]:
    return {"hello": "world"}


@get("/favicon.ico", include_in_schema=False)
async def disable_favicon() -> Response:
    return Response(
        content="",
        status_code=HTTP_204_NO_CONTENT,
        media_type="image/x-icon",
    )


class AppState(State):
    ch_client: AsyncClient


def provide_ch_client(state: AppState) -> AsyncClient:
    return state.ch_client


def provide_logger(request: Request) -> Logger:
    return request.logger


@asynccontextmanager
async def lifespan(app: Litestar) -> AsyncGenerator[None, None]:
    # Инициализируем пул/клиент один раз при старте
    client = await get_client()
    app.state.ch_client = client
    try:
        yield
    finally:
        await client.close()


def create_app() -> Litestar:

    return Litestar(
        logging_config=logging_config,
        route_handlers=[
            AvailableApiController,
            CollectionApiController,
            EventsApiController,
            HealthController,
            MetricsApiController,
            async_hello_world,
            disable_favicon,
        ],
        lifespan=[lifespan],
        state=AppState(),
        dependencies={
            "ch_client": Provide(provide_ch_client, sync_to_thread=False),
            "logger": Provide(provide_logger, sync_to_thread=False),
        },
    )
