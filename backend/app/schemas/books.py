
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author_id: int = Field(gt=0)
    genre: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1450, le=2100)
    available: bool = True

    @field_validator("title", "genre")
    @classmethod
    def clean_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author_id: int | None = Field(default=None, gt=0)
    genre: str | None = Field(default=None, min_length=1, max_length=100)
    year: int | None = Field(default=None, ge=1450, le=2100)
    available: bool | None = None

    @model_validator(mode="after")
    def check_update(self):
        if not self.model_fields_set:
            raise ValueError("Нужно указать хотя бы одно поле")
        return self


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author_id: int
    genre: str
    year: int
    available: bool
