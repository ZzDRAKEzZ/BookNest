from typing import Literal
from fastapi import HTTPException
from app.core.storage import Store, Row, paginate
from app.schemas.common import Pagination

Sort = Literal["id", "-id", "name", "-name"]


def search(db: Store, p: Pagination, q: str, sort: Sort) -> Row:
    return paginate(
        [r for r in db.authors.rows.values() if q.casefold() in r["name"].casefold()],
        p,
        sort,
    )


def delete(db: Store, id: int) -> None:
    db.authors.get(id)
    if any(r["author_id"] == id for r in db.books.rows.values()):
        raise HTTPException(409, "Сначала удалите книги автора")
    db.authors.delete(id)
