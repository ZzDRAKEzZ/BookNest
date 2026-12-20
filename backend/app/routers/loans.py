from datetime import date
from fastapi import APIRouter
from pydantic import Field
from app.schemas.common import Input
from app.core.storage import DB
from app.services import loans
from app.models import Loan

router = APIRouter(tags=["Loans"])


class LoanCreate(Input):
    book_id: int = Field(gt=0, examples=[1])
    user_id: int = Field(gt=0, examples=[1])


class LoanRead(LoanCreate):
    id: int
    issued_on: date
    due_on: date
    returned_on: date | None


@router.post(
    "/loans",
    response_model=LoanRead,
    status_code=201,
    summary="Выдача книги",
    description="Выдать свободный экземпляр на 14 дней.",
    responses={
        404: {"description": "Нет книги или читателя"},
        409: {"description": "Нет экземпляров"},
    },
)
def issue(db: DB, data: LoanCreate) -> Loan:
    return loans.issue(db, data.book_id, data.user_id)
