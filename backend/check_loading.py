from sqlalchemy import event, select
from sqlalchemy.orm import Session
from app.core.storage import engine
from app.models import Book
from app.services.books import search
from app.schemas.common import Pagination


def capture(lazy: bool, size: int) -> None:
    statements = []

    def record(conn, cursor, statement, parameters, context, many) -> None:
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    with Session(engine) as db:
        if lazy:
            rows = db.scalars(select(Book).order_by(Book.id).limit(size)).all()
            data = [(b.title, b.links[0].genre.name, len(b.loans)) for b in rows]
        else:
            data = search(db, Pagination(size=size), "", None, False, "id")["items"]
    event.remove(engine, "before_cursor_execute", record)
    print(
        "lazy" if lazy else "selectinload",
        len(data),
        "books:",
        len(statements),
        "SQL statements",
    )
    for i, s in enumerate(statements):
        print(f"{i+1:02} |", s)
    if not lazy:
        assert len(statements) == 5


for mode in (True, False):
    for count in (5, 20):
        capture(mode, count)
