from collections.abc import Iterator
from typing import Annotated, Any
from fastapi import Depends
from pydantic_settings import BaseSettings, SettingsConfigDict
import os
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env.integration", extra="ignore")
    database_url: str


def database_url() -> URL | str:
    if not os.environ.get("DB_HOST"):
        return Settings().database_url
    url = URL.create(
        "postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["POSTGRES_DB"],
    )
    return url


engine = create_engine(database_url(), pool_pre_ping=True)
type Row = dict[str, Any]


def get_db() -> Iterator[Session]:
    with Session(engine, expire_on_commit=False) as db:
        yield db


DB = Annotated[Session, Depends(get_db)]
