from collections.abc import Iterator
from secrets import token_urlsafe
from dotenv import dotenv_values
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from app.core.storage import get_db, engine
from app.core.security import create_token
from app.main import app
from app.models import Author, Book, Genre, BookGenre, User
from app.routers.auth import attempts
import os


@pytest.fixture(scope="session")
def test_engine():
    url = make_url(
        os.environ.get("TEST_DATABASE_URL")
        or dotenv_values(".env.integration").get("TEST_DATABASE_URL")
        or ""
    )
    if (
        not url.database
        or not url.database.endswith("_test")
        or url.database == engine.url.database
    ):
        raise RuntimeError("TEST_DATABASE_URL must point to a separate *_test database")
    isolated = create_engine(url)
    yield isolated
    isolated.dispose()


@pytest.fixture
def db(test_engine) -> Iterator[Session]:
    with test_engine.connect() as connection:
        tx = connection.begin()
        try:
            with Session(
                bind=connection,
                join_transaction_mode="create_savepoint",
                expire_on_commit=False,
            ) as session:
                yield session
        finally:
            tx.rollback()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    attempts.clear()
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        attempts.clear()


@pytest.fixture
def data(db: Session):
    author = Author(name="Lem")
    genre = Genre(name="Test genre")
    users = [
        User(
            email=f"role{i}@example.org", role=role, is_active=True, password_hash=None
        )
        for i, role in enumerate(["member", "librarian", "member"])
    ]
    from app.core.security import dummy

    for user in users:
        user.password_hash = dummy
    db.add_all([author, genre, *users])
    db.flush()
    book = Book(
        title="Solaris", author_id=author.id, year=1961, isbn="123456789X", copies=1
    )
    db.add(book)
    db.flush()
    db.add(BookGenre(book_id=book.id, genre_id=genre.id))
    auth = [{"Authorization": "Bearer " + create_token(u, "access")} for u in users]
    db.commit()
    return book.id, auth


@pytest.fixture
def signup():
    return {"email": "reader@example.org", "password": "A9" + token_urlsafe(16)}
