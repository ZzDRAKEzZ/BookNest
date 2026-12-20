from fastapi import APIRouter
from app.core.storage import DB
from app.repositories.catalog import genre_names

router = APIRouter(tags=["Genres"])


@router.get("/genres", response_model=list[str], status_code=200)
def genres(db: DB) -> list[str]:
    return genre_names(db)
