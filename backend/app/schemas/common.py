from typing import Annotated
from fastapi import Depends
from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing_extensions import Self


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Patch(Input):
    @model_validator(mode="after")
    def check_changes(self) -> Self:
        if (
            not self.model_fields_set
            or None in self.model_dump(exclude_unset=True).values()
        ):
            raise ValueError("Передайте хотя бы одно поле без null")
        return self


class Pagination(BaseModel):
    page: int = Field(1, ge=1, examples=[1])
    size: int = Field(10, ge=1, le=100, examples=[10])


Paging = Annotated[Pagination, Depends()]


class Page[T](Pagination):
    total: int
    items: list[T]
