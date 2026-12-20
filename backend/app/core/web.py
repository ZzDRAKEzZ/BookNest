from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

origins = ["http://127.0.0.1:5179", "http://localhost:5179"]


async def validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    if request.url.path == "/auth/token":
        return JSONResponse({"detail": "Неверные данные для входа"}, status_code=401)
    errors = [
        {k: v for k, v in e.items() if k in ("loc", "msg", "type")}
        for e in exc.errors()
    ]
    return JSONResponse({"detail": errors}, status_code=422)


def configure(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "Authorization"],
    )
