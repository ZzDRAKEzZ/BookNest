
from fastapi import APIRouter, HTTPException, Query, status

from app.repositories import books as repository
from app.repositories import authors as author_repository
from app.schemas.books import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=list[BookRead])
def get_books(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    genre: str | None = None,
    year: int | None = Query(default=None, ge=1450, le=2100),
    available: bool | None = None,
):
    result = repository.get_all_books()

    if genre:
        result = [
            book for book in result
            if book["genre"].lower() == genre.lower()
        ]

    if year is not None:
        result = [book for book in result if book["year"] == year]

    if available is not None:
        result = [
            book for book in result
            if book["available"] == available
        ]

    return result[offset:offset + limit]


@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int):
    book = repository.get_book(book_id)

    if book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")

    return book


@router.post("/", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(data: BookCreate):
    author = author_repository.get_author(data.author_id)

    if author is None:
        raise HTTPException(status_code=404, detail="Автор не найден")

    return repository.create_book(data.model_dump())


@router.put("/{book_id}", response_model=BookRead)
def update_book(book_id: int, data: BookUpdate):
    book = repository.get_book(book_id)

    if book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")

    update_data = data.model_dump(exclude_unset=True)

    if "author_id" in update_data:
        author = author_repository.get_author(update_data["author_id"])

        if author is None:
            raise HTTPException(status_code=404, detail="Автор не найден")

    return repository.update_book(book_id, update_data)


@router.delete("/{book_id}")
def delete_book(book_id: int):
    deleted = repository.delete_book(book_id)

    if deleted is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")

    return {"message": "Книга успешно удалена"}
