from typing import Literal
from fastapi import HTTPException
from app.core.storage import Store, Row, paginate
from app.schemas.common import Pagination

Sort = Literal["id", "-id", "title", "-title", "year", "-year"]


def search(
    db: Store,
    p: Pagination,
    q: str,
    genre: str | None,
    available_only: bool,
    sort: Sort,
    author_id: int | None = None,
) -> Row:
    rows = [
        r
        for r in db.books.rows.values()
        if (author_id is None or r["author_id"] == author_id)
        and q.casefold() in r["title"].casefold()
        and (genre is None or r["genre"].casefold() == genre.casefold())
        and (not available_only or r["available"])
    ]
    return paginate(rows, p, sort)


def save(db: Store, data: Row, id: int | None = None) -> Row:
    if id is not None:
        db.books.get(id)
    if "author_id" in data:
        db.authors.get(data["author_id"])
    if any(
        r["isbn"] == data.get("isbn") and r["id"] != id for r in db.books.rows.values()
    ):
        raise HTTPException(409, "ISBN уже существует")
    return db.books.save(data, id)
