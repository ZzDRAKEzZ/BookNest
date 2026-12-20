from app.schemas.books import BookRead
from fastapi import APIRouter, Response
from app.core.storage import DB, Row
from app.schemas.common import Paging, Page
from app.repositories import authors, books
from app.schemas.authors import AuthorCreate, AuthorUpdate, AuthorRead

router = APIRouter(prefix="/authors", tags=["Authors"])
missing = {404: {"description": "Запись не найдена"}}
conflict = {**missing, 409: {"description": "У автора есть книги"}}


@router.get(
    "",
    status_code=200,
    response_model=Page[AuthorRead],
    summary="Список авторов",
    description="Поиск по подстроке, сортировка и пагинация. Минус перед полем означает убывание.",
    responses={},
)
async def list_authors(
    db: DB, p: Paging, q: str = "", sort: authors.Sort = "id"
) -> Row:
    return authors.search(db, p, q, sort)


@router.get(
    "/{id}",
    status_code=200,
    response_model=AuthorRead,
    summary="Карточка автора",
    description="Получить запись по идентификатору.",
    responses=missing,
)
async def details(db: DB, id: int) -> Row:
    return db.authors.get(id)


@router.post(
    "",
    status_code=201,
    response_model=AuthorRead,
    summary="Создание автора",
    description="Сервер назначает id и возвращает созданную запись.",
    responses={},
)
async def create(db: DB, data: AuthorCreate) -> Row:
    return db.authors.save(data.model_dump())


@router.patch(
    "/{id}",
    status_code=200,
    response_model=AuthorRead,
    summary="Изменение автора",
    description="Передайте только изменяемые поля. Пустой объект и null запрещены.",
    responses=missing,
)
async def update(db: DB, id: int, data: AuthorUpdate) -> Row:
    return db.authors.save(data.model_dump(exclude_unset=True), id)


@router.delete(
    "/{id}",
    status_code=204,
    response_model=None,
    summary="Удаление автора",
    description="Удалить по id. При успехе тело ответа пустое.",
    responses=conflict,
)
async def delete(db: DB, id: int) -> Response:
    authors.delete(db, id)
    return Response(status_code=204)


@router.get(
    "/{id}/books",
    status_code=200,
    response_model=Page[BookRead],
    summary="Книги автора",
    description="Поиск по подстроке, сортировка и пагинация. Минус перед полем означает убывание.",
    responses=missing,
)
async def list_books(
    db: DB,
    p: Paging,
    id: int,
    q: str = "",
    sort: books.Sort = "id",
    genre: str | None = None,
    available_only: bool = False,
) -> Row:
    db.authors.get(id)
    return books.search(db, p, q, genre, available_only, sort, id)

