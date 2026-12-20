from typing import Annotated
from pydantic.json_schema import SkipJsonSchema
from pydantic import Field, ConfigDict, field_validator, BaseModel
from app.schemas.common import Input, Patch

TITLE = Annotated[str, Field(min_length=1, max_length=200)]
AUTHOR_ID = Annotated[int, Field(gt=0)]
GENRE = Annotated[str, Field(min_length=1, max_length=100)]
YEAR = Annotated[int, Field(ge=1450, le=2100)]
ISBN = Annotated[str, Field(pattern=r"^(?:[0-9]{9}[0-9X]|[0-9]{13})$")]
AVAILABLE = bool


class Clean(Input):
    @field_validator("isbn", mode="before", check_fields=False)
    @classmethod
    def normalize(cls, value: object) -> object:
        return value.strip().upper() if isinstance(value, str) else value


class BookCreate(Clean):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Solaris",
                    "author_id": 1,
                    "genre": "Sci-Fi",
                    "year": 1961,
                    "isbn": "9780156837505",
                    "available": True,
                }
            ]
        }
    )
    title: TITLE
    author_id: AUTHOR_ID
    genre: GENRE
    year: YEAR
    isbn: ISBN
    available: AVAILABLE = True


class BookUpdate(Clean, Patch):
    model_config = ConfigDict(
        json_schema_extra={"minProperties": 1, "examples": [{"available": False}]}
    )
    title: TITLE | SkipJsonSchema[None] = None
    author_id: AUTHOR_ID | SkipJsonSchema[None] = None
    genre: GENRE | SkipJsonSchema[None] = None
    year: YEAR | SkipJsonSchema[None] = None
    isbn: ISBN | SkipJsonSchema[None] = None
    available: AVAILABLE | SkipJsonSchema[None] = None


class BookRead(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Solaris",
                    "author_id": 1,
                    "genre": "Sci-Fi",
                    "year": 1961,
                    "isbn": "9780156837505",
                    "available": True,
                }
            ]
        }
    )
    id: int
    title: TITLE
    author_id: AUTHOR_ID
    genre: GENRE
    year: YEAR
    isbn: ISBN
    available: AVAILABLE
