import logging
from time import perf_counter
from uuid import uuid4
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.middleware.base import RequestResponseEndpoint
from app.core.security import settings

logger = logging.getLogger("uvicorn.error")
codes = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "VALIDATION",
    429: "RATE_LIMIT",
    500: "INTERNAL_ERROR",
}


def problem(
    request: Request,
    status: int,
    message: str,
    details: list | None = None,
    headers: dict | None = None,
) -> JSONResponse:
    return JSONResponse(
        {
            "code": codes.get(status, "HTTP_ERROR"),
            "message": message,
            "details": details or [],
            "request_id": request.state.request_id,
        },
        status_code=status,
        headers=headers,
    )


async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
    message = (
        str(exc.detail) if exc.status_code < 500 else "Не удалось выполнить запрос"
    )
    return problem(request, exc.status_code, message, headers=exc.headers)


async def validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    if request.url.path == "/auth/token":
        return problem(request, 401, "Неверные данные для входа")
    details = [
        {"field": ".".join(map(str, e["loc"][1:])), "message": e["msg"]}
        for e in exc.errors()
    ]
    return problem(request, 422, "Проверьте заполненные поля", details)


async def trace(request: Request, call_next: RequestResponseEndpoint) -> Response:
    request.state.request_id = uuid4().hex
    start = perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error(
            "request_id=%s exception=%s", request.state.request_id, type(exc).__name__
        )
        response = problem(
            request, 500, "Не удалось выполнить запрос. Повторите позже."
        )
    response.headers["X-Request-ID"] = request.state.request_id
    logger.info(
        "request_id=%s %s %s %s %.2f ms",
        request.state.request_id,
        request.method,
        request.url.path,
        response.status_code,
        (perf_counter() - start) * 1000,
    )
    return response


def configure(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "Authorization"],
        expose_headers=["X-Request-ID"],
    )
    app.middleware("http")(trace)
