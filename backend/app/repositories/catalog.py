from sqlalchemy import select, func, Select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.dialects.postgresql import insert
from app.models import Author, Book, BookGenre, Genre, User, Loan
from app.schemas.common import Pagination


def active_count() -> object:
    return (
        select(func.count(Loan.id))
        .where(Loan.book_id == Book.id, Loan.returned_on.is_(None))
        .correlate(Book)
        .scalar_subquery()
    )


def options() -> tuple:
    return (
        selectinload(Book.links).selectinload(BookGenre.genre),
        selectinload(Book.loans.and_(Loan.returned_on.is_(None))),
    )


def page(
    db: Session,
    stmt: Select,
    model: type[Book] | type[Author],
    p: Pagination,
    sort: str,
) -> tuple:
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    col = getattr(model, sort.lstrip("-"))
    stmt = (
        stmt.order_by(col.desc() if sort.startswith("-") else col, model.id)
        .offset((p.page - 1) * p.size)
        .limit(p.size)
    )
    return db.scalars(stmt).all(), total


def books(
    db: Session,
    p: Pagination,
    q: str,
    genre: str | None,
    available_only: bool,
    sort: str,
    author_id: int | None,
) -> tuple:
    stmt = (
        select(Book).options(*options()).where(Book.title.icontains(q, autoescape=True))
    )
    if genre is not None:
        stmt = stmt.where(
            Book.links.any(
                BookGenre.genre.has(func.lower(Genre.name) == func.lower(genre))
            )
        )
    if author_id is not None:
        stmt = stmt.where(Book.author_id == author_id)
    if available_only:
        stmt = stmt.where(Book.copies > active_count())
    return page(db, stmt, Book, p, sort)


def authors(db: Session, p: Pagination, q: str, sort: str) -> tuple:
    stmt = select(Author).where(Author.name.icontains(q, autoescape=True))
    return page(db, stmt, Author, p, sort)


def book(db: Session, id: int, lock: bool = False) -> Book | None:
    stmt = (
        select(Book)
        .where(Book.id == id)
        .options(*options())
        .execution_options(populate_existing=True)
    )
    return db.scalar(stmt.with_for_update() if lock else stmt)


def author(db: Session, id: int) -> Author | None:
    return db.get(Author, id)


def user(db: Session, id: int) -> User | None:
    return db.get(User, id)


def persist(db: Session, obj: object) -> None:
    db.add(obj)
    db.flush()


def remove(db: Session, obj: object) -> None:
    db.delete(obj)
    db.flush()


def set_genre(db: Session, item: Book, name: str) -> None:
    db.execute(insert(Genre).values(name=name).on_conflict_do_nothing())
    gid = db.scalar(select(Genre.id).where(Genre.name == name))
    links = {link.genre_id: link for link in item.links}
    if gid in links:
        if links[gid].position == 1:
            return
        db.delete(links[gid])
        db.flush()
    if item.links:
        item.links[0].genre_id = gid
    else:
        db.add(BookGenre(book_id=item.id, genre_id=gid))
    db.flush()


def isbn_owner(db: Session, isbn: str) -> int | None:
    return db.scalar(select(Book.id).where(Book.isbn == isbn))


def genre_names(db: Session) -> list[str]:
    return list(db.scalars(select(Genre.name).order_by(Genre.name)))
