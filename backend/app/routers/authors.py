
from fastapi import APIRouter, HTTPException, Query, status

from app.repositories import authors as repository
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("/", response_model=list[AuthorRead])
def get_authors(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    authors = repository.get_all_authors()
    return authors[offset:offset + limit]


@router.get("/{author_id}", response_model=AuthorRead)
def get_author(author_id: int):
    author = repository.get_author(author_id)

    if author is None:
        raise HTTPException(status_code=404, detail="Автор не найден")

    return author


@router.post("/", response_model=AuthorRead, status_code=status.HTTP_201_CREATED)
def create_author(data: AuthorCreate):
    return repository.create_author(data.model_dump())


@router.put("/{author_id}", response_model=AuthorRead)
def update_author(author_id: int, data: AuthorUpdate):
    updated = repository.update_author(
        author_id,
        data.model_dump(exclude_unset=True)
    )

    if updated is None:
        raise HTTPException(status_code=404, detail="Автор не найден")

    return updated


@router.delete("/{author_id}")
def delete_author(author_id: int):
    deleted = repository.delete_author(author_id)

    if deleted is None:
        raise HTTPException(status_code=404, detail="Автор не найден")

    return {"message": "Автор успешно удалён"}
