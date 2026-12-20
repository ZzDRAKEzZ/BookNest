from contextlib import contextmanager
from collections.abc import Iterator
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException


def required[T](value: T | None) -> T:
    if value is None:
        raise HTTPException(404, "Запись не найдена")
    return value


@contextmanager
def transaction(db: Session) -> Iterator[None]:
    # Authentication can already have started the request transaction.
    try:
        yield
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        key = exc.orig.diag.constraint_name
        raise HTTPException(
            409,
            "ISBN уже существует"
            if key == "books_isbn_key"
            else "Связанные записи препятствуют операции",
        ) from exc
    except Exception:
        db.rollback()
        raise
