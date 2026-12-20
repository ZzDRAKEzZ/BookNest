from datetime import date, timedelta
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.services.books import available
from app.services.common import required, transaction
from app.repositories import catalog as repo
from app.models import Loan


def issue(db: Session, book_id: int, user_id: int) -> Loan:
    with transaction(db):
        item = required(repo.book(db, book_id, True))
        required(repo.user(db, user_id))
        if not available(item):
            raise HTTPException(409, "Нет свободных экземпляров")
        today = date.today()
        loan = Loan(
            book_id=book_id,
            user_id=user_id,
            issued_on=today,
            due_on=today + timedelta(days=14),
        )
        repo.persist(db, loan)
        return loan
