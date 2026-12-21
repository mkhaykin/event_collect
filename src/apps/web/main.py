# apps/api/main.py
from pathlib import Path

import jinja2
from litestar import Litestar, Response, get
from litestar.plugins.jinja import JinjaTemplateEngine
from litestar.static_files import StaticFilesConfig
from litestar.status_codes import HTTP_204_NO_CONTENT
from litestar.template import TemplateConfig

from apps.web.controllers.availability import WebUiAvailabilityController
from apps.web.controllers.collection import WebUiCollectionController
from apps.web.controllers.events import WebUiEventsController
from apps.web.controllers.pages import WebHtmxPagesController
from apps.web.controllers.web import WebUiController
from apps.web.controllers.widgets import WebUiWidgetsController
from libs.logging_config import logging_config

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


@get("/favicon.ico", include_in_schema=False)
async def disable_favicon() -> Response:
    return Response(
        content="",
        status_code=HTTP_204_NO_CONTENT,
        media_type="image/x-icon",
    )


@get("/.well-known/appspecific/com.chrome.devtools.json")
def mute_chrome_devtools() -> Response:
    # подавление отладчика хрома
    return Response(content={}, status_code=404)


def create_app() -> Litestar:
    jinja_env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(Path(__file__).parent / "templates"),
        undefined=jinja2.DebugUndefined,
        autoescape=True,
    )

    return Litestar(
        logging_config=logging_config,
        route_handlers=[
            WebHtmxPagesController,
            WebUiAvailabilityController,
            WebUiCollectionController,
            WebUiController,
            WebUiEventsController,
            WebUiWidgetsController,
            disable_favicon,
            mute_chrome_devtools,
        ],
        template_config=TemplateConfig(
            directory=TEMPLATES_DIR,
            engine=JinjaTemplateEngine.from_environment(jinja_env),
        ),
        static_files_config=[
            StaticFilesConfig(
                directories=[STATIC_DIR],
                path="/static",
                name="static",
            ),
        ],
        debug=True,
    )
