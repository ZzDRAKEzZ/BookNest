from datetime import date
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Identity,
    String,
    UniqueConstraint,
    Index,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100), CheckConstraint("length(trim(name)) >= 2")
    )
    bio: Mapped[str] = mapped_column(String(1000), server_default="")
    books: Mapped[list["Book"]] = relationship(
        back_populates="author", passive_deletes="all"
    )


class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("authors.id", ondelete="RESTRICT")
    )
    title: Mapped[str] = mapped_column(
        String(200), CheckConstraint("trim(title) <> ''")
    )
    isbn: Mapped[str] = mapped_column(
        String(13),
        CheckConstraint("isbn ~ '^([0-9]{9}[0-9X]|[0-9]{13})$'"),
        unique=True,
    )
    year: Mapped[int] = mapped_column(CheckConstraint("year BETWEEN 1450 AND 2100"))
    copies: Mapped[int] = mapped_column(
        CheckConstraint("copies >= 0"), server_default="1"
    )
    author: Mapped[Author] = relationship(back_populates="books")
    links: Mapped[list["BookGenre"]] = relationship(
        order_by="BookGenre.position", passive_deletes="all"
    )
    loans: Mapped[list["Loan"]] = relationship(passive_deletes="all")


class Genre(Base):
    __tablename__ = "genres"
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100), CheckConstraint("trim(name) <> ''"), unique=True
    )


class BookGenre(Base):
    __tablename__ = "book_genres"
    __table_args__ = (UniqueConstraint("book_id", "position"),)
    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", ondelete="CASCADE"), primary_key=True
    )
    genre_id: Mapped[int] = mapped_column(
        ForeignKey("genres.id", ondelete="RESTRICT"), primary_key=True
    )
    position: Mapped[int] = mapped_column(
        CheckConstraint("position > 0"), server_default="1"
    )
    genre: Mapped[Genre] = relationship()


class User(Base):
    role: Mapped[str] = mapped_column(
        String(16),
        CheckConstraint("role IN ('member','librarian')"),
        server_default="member",
    )
    password_hash: Mapped[str | None] = mapped_column(String(128))
    is_active: Mapped[bool] = mapped_column(server_default=text("false"))
    __table_args__ = (
        CheckConstraint(
            "NOT is_active OR password_hash IS NOT NULL", name="active_hash"
        ),
        Index("ux_email_lower", text("lower(email)"), unique=True),
    )

    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    email: Mapped[str] = mapped_column(
        String(254), CheckConstraint("position('@' in email)>1"), unique=True
    )
    profile: Mapped["Profile | None"] = relationship(passive_deletes="all")
    loans: Mapped[list["Loan"]] = relationship(passive_deletes="all")


class Profile(Base):
    __tablename__ = "profiles"
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    display_name: Mapped[str] = mapped_column(
        String(100), CheckConstraint("trim(display_name)<>''")
    )


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        CheckConstraint("due_on>issued_on"),
        CheckConstraint("returned_on IS NULL OR returned_on>=issued_on"),
    )
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="RESTRICT"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    issued_on: Mapped[date] = mapped_column(server_default=text("CURRENT_DATE"))
    due_on: Mapped[date]
    returned_on: Mapped[date | None]


Index("ix_catalog", Book.author_id, Book.year.desc(), Book.id)
Index("ix_overdue", Loan.due_on, postgresql_where=Loan.returned_on.is_(None))
