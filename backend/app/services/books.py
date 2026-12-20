from typing import Literal
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.core.storage import Row
from app.models import Book
from app.repositories import catalog as repo
from app.services.common import required, transaction
from app.schemas.common import Pagination

Sort = Literal["id", "-id", "title", "-title", "year", "-year"]


def available(item: Book) -> bool:
    return item.copies > len(item.loans)


def read(item: Book) -> Row:
    return dict(
        id=item.id,
        title=item.title,
        year=item.year,
        isbn=item.isbn,
        author_id=item.author_id,
        genre=item.links[0].genre.name,
        available=available(item),
    )


def search(
    db: Session,
    p: Pagination,
    q: str,
    genre: str | None,
    available_only: bool,
    sort: Sort,
    author_id: int | None = None,
) -> Row:
    if author_id is not None:
        required(repo.author(db, author_id))
    rows, total = repo.books(db, p, q, genre, available_only, sort, author_id)
    return dict(items=[read(r) for r in rows], total=total, **p.model_dump())


def details(db: Session, id: int) -> Row:
    return read(required(repo.book(db, id)))


def save(db: Session, data: Row, id: int | None = None) -> Row:
    with transaction(db):
        item = Book() if id is None else required(repo.book(db, id, True))
        if "author_id" in data:
            required(repo.author(db, data["author_id"]))
        if "isbn" in data and repo.isbn_owner(db, data["isbn"]) not in (None, id):
            raise HTTPException(409, "ISBN уже существует")
        genre = data.pop("genre", None)
        if "available" in data:
            desired = data.pop("available")
            if id is None or desired != available(item):
                item.copies = (len(item.loans) if id else 0) + int(desired)
        for k, v in data.items():
            setattr(item, k, v)
        repo.persist(db, item)
        if genre:
            repo.set_genre(db, item, genre)
        return details(db, item.id)


def delete(db: Session, id: int) -> None:
    with transaction(db):
        item = required(repo.book(db, id, True))
        if item.loans:
            raise HTTPException(409, "Есть активная выдача")
        repo.remove(db, item)
