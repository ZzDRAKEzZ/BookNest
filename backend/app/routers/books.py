from app.core.access import require_role
from fastapi import Depends
from fastapi import APIRouter, Response
from app.core.storage import DB, Row
from app.schemas.common import Paging, Page
from app.services import books
from app.schemas.books import BookCreate, BookUpdate, BookRead

router = APIRouter(prefix="/books", tags=["Books"])
missing = {404: {"description": "Запись не найдена"}}
conflict = {**missing, 409: {"description": "ISBN занят"}}


@router.get(
    "",
    status_code=200,
    response_model=Page[BookRead],
    summary="Каталог книг",
    description="Поиск по подстроке, сортировка и пагинация. Минус перед полем означает убывание.",
    responses={},
)
def list_books(
    db: DB,
    p: Paging,
    q: str = "",
    sort: books.Sort = "id",
    genre: str | None = None,
    available_only: bool = False,
) -> Row:
    return books.search(db, p, q, genre, available_only, sort)


@router.get(
    "/{id}",
    status_code=200,
    response_model=BookRead,
    summary="Карточка книги",
    description="Получить запись по идентификатору.",
    responses=missing,
)
def details(db: DB, id: int) -> Row:
    return books.details(db, id)


@router.post(
    "",
    dependencies=[Depends(require_role("librarian"))],
    status_code=201,
    response_model=BookRead,
    summary="Создание книги",
    description="Сервер назначает id и возвращает созданную запись.",
    responses=conflict,
)
def create(db: DB, data: BookCreate) -> Row:
    return books.save(db, data.model_dump())


@router.patch(
    "/{id}",
    dependencies=[Depends(require_role("librarian"))],
    status_code=200,
    response_model=BookRead,
    summary="Изменение книги",
    description="Передайте только изменяемые поля. Пустой объект и null запрещены.",
    responses=conflict,
)
def update(db: DB, id: int, data: BookUpdate) -> Row:
    return books.save(db, data.model_dump(exclude_unset=True), id)


@router.delete(
    "/{id}",
    dependencies=[Depends(require_role("librarian"))],
    status_code=204,
    response_model=None,
    summary="Удаление книги",
    description="Удалить по id. При успехе тело ответа пустое.",
    responses={**missing, 409: {"description": "У книги есть история выдач"}},
)
def delete(db: DB, id: int) -> Response:
    books.delete(db, id)
    return Response(status_code=204)
