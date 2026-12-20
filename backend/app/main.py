import logging
from time import perf_counter
from fastapi import FastAPI, Request, Response
from starlette.middleware.base import RequestResponseEndpoint
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from importlib.resources import files
from app.config import PREFIX

from app.routers import authors, books, loans, auth
from app.core.web import configure
from typing import Literal

app = FastAPI(
    title="BookNest API",
    version="1.0.0",
    description="Создайте автора, затем книгу. Данные хранятся в PostgreSQL.",
    docs_url=None,
)
configure(app)
app.include_router(auth.router)
app.include_router(loans.router)
app.include_router(loans.router, prefix=PREFIX)
app.mount("/assets", StaticFiles(directory=str(files("swagger_ui") / "static")))
app.include_router(authors.router, prefix=PREFIX)
app.include_router(books.router, prefix=PREFIX)


@app.get("/docs", include_in_schema=False, status_code=200, response_model=None)
async def docs() -> HTMLResponse:
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="BookNest Swagger UI",
        swagger_js_url="/assets/swagger-ui-bundle.js",
        swagger_css_url="/assets/swagger-ui.css",
        swagger_favicon_url="/assets/favicon-16x16.png",
    )


@app.middleware("http")
async def log_request(request: Request, call_next: RequestResponseEndpoint) -> Response:
    start = perf_counter()
    response = await call_next(request)
    logging.getLogger("uvicorn.error").info(
        "%s %s %s %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        (perf_counter() - start) * 1000,
    )
    return response


@app.get(
    "/health",
    status_code=200,
    response_model=dict[str, Literal["ok"]],
    summary="Проверка доступности",
    description="Возвращает статус работающего процесса.",
    responses={200: {"content": {"application/json": {"example": {"status": "ok"}}}}},
)
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
