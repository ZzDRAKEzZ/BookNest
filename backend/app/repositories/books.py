
from app.core.storage import books


def get_all_books():
    return list(books.values())


def get_book(book_id: int):
    return books.get(book_id)


def create_book(data: dict):
    book_id = max(books.keys(), default=0) + 1

    book = {
        "id": book_id,
        **data
    }

    books[book_id] = book
    return book


def update_book(book_id: int, data: dict):
    book = books.get(book_id)

    if book is None:
        return None

    book.update(data)
    return book


def delete_book(book_id: int):
    return books.pop(book_id, None)
