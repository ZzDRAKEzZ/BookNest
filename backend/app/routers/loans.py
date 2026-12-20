from datetime import date
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from app.schemas.common import Input
from app.core.storage import DB
from app.core.access import Current, Owned, require_role
from app.services import loans
from app.repositories.accounts import history
from app.models import Loan, User

router = APIRouter(tags=["Loans"])
Member = Annotated[User, Depends(require_role("member"))]


class LoanCreate(Input):
    book_id: int = Field(gt=0)
    user_id: int | None = Field(default=None, gt=0)


class LoanRead(Input):
    id: int
    user_id: int
    book_id: int
    issued_on: date
    due_on: date
    returned_on: date | None


@router.post("/loans", response_model=LoanRead, status_code=201)
def issue(db: DB, data: LoanCreate, user: Member) -> Loan:
    if data.user_id is not None and data.user_id != user.id:
        raise HTTPException(403, "Только для себя")
    return loans.issue(db, data.book_id, user.id)


@router.get("/loans", response_model=list[LoanRead], status_code=200)
def listing(db: DB, user: Current) -> list[Loan]:
    return history(db, None if user.role == "librarian" else user.id)


@router.get("/loans/{id}", response_model=LoanRead, status_code=200)
def details(item: Owned) -> Loan:
    return item


@router.patch(
    "/loans/{id}",
    response_model=LoanRead,
    status_code=200,
    summary="Вернуть свою книгу",
)
def give_back(db: DB, item: Owned, user: Member) -> Loan:
    return loans.return_book(db, item)
