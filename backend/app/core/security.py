from datetime import datetime, timezone, timedelta
from typing import Literal
import secrets
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException
from pydantic import SecretStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from app.models import User


class AuthSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.integration", extra="ignore", hide_input_in_errors=True
    )
    secret_key: SecretStr = Field(min_length=32)
    cookie_secure: bool
    api_host: str
    api_port: int = Field(ge=1, le=65535)
    access_seconds: int = Field(ge=1, le=1800)
    cors_origins: list[str]


settings = AuthSettings()
passwords = CryptContext(
    schemes=["bcrypt"], bcrypt__rounds=12, bcrypt__truncate_error=True
)
dummy = passwords.hash(secrets.token_urlsafe(24))
Kind = Literal["access", "refresh"]
claims = {"sub", "role", "exp", "iat", "type"}


def invalid() -> HTTPException:
    return HTTPException(
        401, "Неверные данные для входа", headers={"WWW-Authenticate": "Bearer"}
    )


def create_token(user: User, kind: Kind) -> str:
    now = datetime.now(timezone.utc)
    ttl = (
        timedelta(seconds=settings.access_seconds)
        if kind == "access"
        else timedelta(days=7)
    )
    return jwt.encode(
        dict(sub=str(user.id), role=user.role, iat=now, exp=now + ttl, type=kind),
        settings.secret_key.get_secret_value(),
        algorithm="HS256",
    )


def decode(token: str, kind: Kind) -> dict:
    try:
        data = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            algorithms=["HS256"],
            options={"require": list(claims)},
        )
        if set(data) != claims or data["type"] != kind or not data["sub"].isdecimal():
            raise invalid()
        return data
    except jwt.InvalidTokenError:
        raise invalid() from None
