import logging
import typing as t
from pathlib import Path

from fastapi import (
    FastAPI,
    Request,
    Response,
)
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import URL
from starlette.middleware.sessions import SessionMiddleware

from webapi.api.account import bp as account_bp
from webapi.api.app import bp as app_bp
from webapi.api.auth import bp as auth_bp
from webapi.api.auth import init_oauth
from webapi.api.cluster import bp as cluster_bp
from webapi.biz import (
    errors,
    log_handler,
)
from webapi.proxy_fix import ProxyFixMiddleware
from webapi.settings import get_settings
from webapi.sqldb import init_db

log = logging.getLogger("webapi")

STATIC_DIR = Path(__file__).parent / "static"


def create_app() -> FastAPI:
    settings = get_settings()
    log_handler.init(settings.log_format)
    init_db(
        URL.create(
            "postgresql+psycopg",
            username=settings.sqldb_username,
            password=settings.sqldb_password.get_secret_value(),
            host=settings.sqldb_host,
            port=settings.sqldb_port,
            database=settings.sqldb_dbname,
        ),
        settings.sqldb_engine_options,
    )
    init_oauth(settings)

    app = FastAPI(title="webapi", version="1.0.0", openapi_url="/api/specs/", docs_url=None, redoc_url=None)
    errors.init_app(app)

    app.include_router(account_bp)
    app.include_router(app_bp)
    app.include_router(auth_bp)
    app.include_router(cluster_bp)
    app.mount("/api/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/api/docs/", include_in_schema=False)
    def api_docs(request: Request) -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url=str(request.url_for("openapi")),
            title="webapi",
            swagger_js_url=str(request.url_for("static", path="js/swagger-ui-bundle.js")),
            swagger_css_url=str(request.url_for("static", path="css/swagger-ui.css")),
            swagger_favicon_url=str(request.url_for("static", path="img/favicon-32x32.png")),
        )

    @app.middleware("http")
    async def log_request(request: Request, call_next: t.Callable[[Request], t.Awaitable[Response]]) -> Response:
        log.info("%s %s", request.method, request.url)
        log.info(request.headers)
        return await call_next(request)

    # user auth: signed cookie based session
    app.add_middleware(
        SessionMiddleware, secret_key=settings.secret_key.get_secret_value(), max_age=None, same_site="lax"
    )
    # must be the outermost middleware
    if settings.behind_proxy:
        app.add_middleware(ProxyFixMiddleware)

    return app
