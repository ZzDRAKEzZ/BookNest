from collections import deque
from time import monotonic
from threading import Lock
from typing import Annotated
from fastapi import APIRouter, Depends, Request, Response, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.core.storage import DB
from app.core.access import Current
from app.core.security import create_token, invalid, settings
from app.schemas.auth import Register, Refresh, Token, Pair, UserRead
from app.services.auth import authenticate, identify, register
from app.models import User

router = APIRouter(prefix="/auth", tags=["Auth"])
attempts: dict[str, deque] = {}
guard = Lock()


def limit(request: Request) -> None:
    host = request.client.host if request.client else "unknown"
    with guard:
        now = monotonic()
        queue = attempts.setdefault(host, deque())
        while queue and queue[0] <= now - 300:
            queue.popleft()
        if len(queue) >= 5:
            raise HTTPException(
                429,
                "Повторите через несколько минут",
                headers={"Retry-After": str(int(queue[0] + 301 - now))},
            )
        queue.append(now)


@router.post("/register", response_model=UserRead, status_code=201)
def signup(data: Register, db: DB) -> User:
    return register(db, data)


@router.post(
    "/token",
    response_model=Pair,
    response_model_exclude_none=True,
    status_code=200,
    dependencies=[Depends(limit)],
)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DB,
    response: Response,
    browser: bool = False,
) -> Pair:
    user = authenticate(db, form.username, form.password)
    refresh = create_token(user, "refresh")
    response.headers["Cache-Control"] = "no-store"
    if browser:
        response.set_cookie(
            "bn_refresh",
            refresh,
            httponly=True,
            samesite="strict",
            secure=settings.cookie_secure,
            path="/auth",
            max_age=604800,
        )
    return Pair(
        access_token=create_token(user, "access"),
        refresh_token=None if browser else refresh,
    )


@router.post("/refresh", response_model=Token, status_code=200)
def refresh(
    db: DB, request: Request, response: Response, data: Refresh | None = None
) -> Token:
    token = (
        data.refresh_token.get_secret_value()
        if data
        else request.cookies.get("bn_refresh")
    )
    if not token:
        raise invalid()
    response.headers["Cache-Control"] = "no-store"
    return Token(access_token=create_token(identify(db, token, "refresh"), "access"))


@router.post("/logout", response_model=None, status_code=204)
def logout() -> Response:
    result = Response(status_code=204)
    result.delete_cookie(
        "bn_refresh",
        path="/auth",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="strict",
    )
    return result


@router.get("/me", response_model=UserRead, status_code=200)
def me(user: Current) -> User:
    return user
