from typing import Any, Annotated
from itertools import count
from fastapi import Request, Depends, HTTPException
from app.schemas.common import Pagination

type Row = dict[str, Any]


class Table:
    def __init__(self) -> None:
        self.rows: dict[int, Row] = {}
        self.ids = count(1)

    def get(self, id: int) -> Row:
        if id not in self.rows:
            raise HTTPException(404, "Запись не найдена")
        return self.rows[id]

    def save(self, data: Row, id: int | None = None) -> Row:
        if id is None:
            id = next(self.ids)
            self.rows[id] = {"id": id, "_revision": 0}
        row = self.get(id)
        row.update(data)
        row["_revision"] += 1
        return row

    def delete(self, id: int) -> None:
        self.get(id)
        del self.rows[id]


def paginate(rows: list[Row], p: Pagination, sort: str) -> Row:
    rows.sort(key=lambda r: r[sort.lstrip("-")], reverse=sort.startswith("-"))
    start = (p.page - 1) * p.size
    return dict(items=rows[start : start + p.size], total=len(rows), **p.model_dump())


class Store:
    def __init__(self) -> None:
        self.books = Table()
        self.authors = Table()


def get_store(request: Request) -> Store:
    return request.app.state.store


DB = Annotated[Store, Depends(get_store)]
