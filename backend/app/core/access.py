from typing import Annotated
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from app.core.storage import DB
from app.models import User, Loan
from app.services.auth import identify
from app.repositories.accounts import loan

oauth = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(db: DB, token: Annotated[str, Depends(oauth)]) -> User:
    return identify(db, token, "access")


Current = Annotated[User, Depends(get_current_user)]


def require_role(role: str):
    def check(user: Current) -> User:
        if user.role != role:
            raise HTTPException(403, "Недостаточно прав")
        return user

    return check


def owned_loan(id: int, db: DB, user: Current, request: Request) -> Loan:
    item = loan(db, id, lock=request.method == "PATCH")
    if not item or (user.role != "librarian" and item.user_id != user.id):
        raise HTTPException(404, "Выдача не найдена")
    return item


Owned = Annotated[Loan, Depends(owned_loan)]
