from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, SecretStr, field_validator, Field


def valid_password(value: str) -> bool:
    return (
        8 <= len(value)
        and len(value.encode()) <= 72
        and "\x00" not in value
        and any(c.isalpha() for c in value)
        and any(c.isdigit() for c in value)
    )


class Register(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr = Field(max_length=254)
    password: SecretStr

    @field_validator("password")
    @classmethod
    def check(cls, value: SecretStr) -> SecretStr:
        if not valid_password(value.get_secret_value()):
            raise ValueError("Нужны буквы и цифры, от 8 символов до 72 байт")
        return value


class UserRead(BaseModel):
    id: int
    email: str
    role: Literal["member", "librarian"]


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class Pair(Token):
    refresh_token: str | None = None


class Refresh(BaseModel):
    refresh_token: SecretStr
