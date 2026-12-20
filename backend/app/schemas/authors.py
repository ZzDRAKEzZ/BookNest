from typing import Annotated
from pydantic.json_schema import SkipJsonSchema
from pydantic import Field, ConfigDict, field_validator, BaseModel
from app.schemas.common import Input, Patch

NAME = Annotated[str, Field(min_length=2, max_length=100)]
BIO = Annotated[str, Field(max_length=1000)]


class Clean(Input):
    @field_validator("name", mode="before", check_fields=False)
    @classmethod
    def normalize(cls, value: object) -> object:
        return " ".join(value.split()) if isinstance(value, str) else value


class AuthorCreate(Clean):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"name": "Stanislaw Lem", "bio": "Writer"}]}
    )
    name: NAME
    bio: BIO = ""


class AuthorUpdate(Clean, Patch):
    model_config = ConfigDict(
        json_schema_extra={"minProperties": 1, "examples": [{"bio": "Author"}]}
    )
    name: NAME | SkipJsonSchema[None] = None
    bio: BIO | SkipJsonSchema[None] = None


class AuthorRead(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"id": 1, "name": "Stanislaw Lem", "bio": "Writer"}]
        }
    )
    id: int
    name: NAME
    bio: BIO
