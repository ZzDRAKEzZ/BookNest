from typing import Literal
from sqlalchemy.orm import Session
from app.core.storage import Row
from app.models import Author
from app.repositories import catalog as repo
from app.services.common import required, transaction
from app.schemas.common import Pagination

Sort = Literal["id", "-id", "name", "-name"]


def search(db: Session, p: Pagination, q: str, sort: Sort) -> Row:
    items, total = repo.authors(db, p, q, sort)
    return dict(items=items, total=total, **p.model_dump())


def details(db: Session, id: int) -> Author:
    return required(repo.author(db, id))


def save(db: Session, data: Row, id: int | None = None) -> Author:
    with transaction(db):
        item = Author() if id is None else details(db, id)
        for k, v in data.items():
            setattr(item, k, v)
        repo.persist(db, item)
        return item


def delete(db: Session, id: int) -> None:
    with transaction(db):
        repo.remove(db, details(db, id))
