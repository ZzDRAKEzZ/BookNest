from collections.abc import Iterator
from typing import Annotated, Any
from fastapi import Depends
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", ".env.lab9"), extra="ignore")
    database_url: str


engine = create_engine(Settings().database_url, pool_pre_ping=True)
type Row = dict[str, Any]


def get_db() -> Iterator[Session]:
    with Session(engine, expire_on_commit=False) as db:
        yield db


DB = Annotated[Session, Depends(get_db)]
