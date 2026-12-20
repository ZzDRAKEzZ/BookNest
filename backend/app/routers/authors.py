from app.core.access import require_role
from fastapi import Depends
from app.schemas.books import BookRead
from fastapi import APIRouter, Response
from app.core.storage import DB
from app.schemas.common import Paging, Page
from app.services import authors, books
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
def list_authors(db: DB, p: Paging, q: str = "", sort: authors.Sort = "id") -> object:
    return authors.search(db, p, q, sort)


@router.get(
    "/{id}",
    status_code=200,
    response_model=AuthorRead,
    summary="Карточка автора",
    description="Получить запись по идентификатору.",
    responses=missing,
)
def details(db: DB, id: int) -> object:
    return authors.details(db, id)


@router.post(
    "",
    dependencies=[Depends(require_role("librarian"))],
    status_code=201,
    response_model=AuthorRead,
    summary="Создание автора",
    description="Сервер назначает id и возвращает созданную запись.",
    responses={},
)
def create(db: DB, data: AuthorCreate) -> object:
    return authors.save(db, data.model_dump())


@router.patch(
    "/{id}",
    dependencies=[Depends(require_role("librarian"))],
    status_code=200,
    response_model=AuthorRead,
    summary="Изменение автора",
    description="Передайте только изменяемые поля. Пустой объект и null запрещены.",
    responses=missing,
)
def update(db: DB, id: int, data: AuthorUpdate) -> object:
    return authors.save(db, data.model_dump(exclude_unset=True), id)


@router.delete(
    "/{id}",
    dependencies=[Depends(require_role("librarian"))],
    status_code=204,
    response_model=None,
    summary="Удаление автора",
    description="Удалить по id. При успехе тело ответа пустое.",
    responses=conflict,
)
def delete(db: DB, id: int) -> Response:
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
def list_books(
    db: DB,
    p: Paging,
    id: int,
    q: str = "",
    sort: books.Sort = "id",
    genre: str | None = None,
    available_only: bool = False,
) -> object:
    return books.search(db, p, q, genre, available_only, sort, id)
