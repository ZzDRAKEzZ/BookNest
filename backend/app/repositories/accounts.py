from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models import User, Loan


def by_email(db: Session, email: str) -> User | None:
    return db.scalar(
        select(User).where(func.lower(User.email) == email.strip().lower())
    )


def by_id(db: Session, id: int) -> User | None:
    return db.get(User, id)


def loan(db: Session, id: int, lock: bool = False) -> Loan | None:
    return db.get(Loan, id, with_for_update=lock)


def history(db: Session, owner: int | None) -> list[Loan]:
    stmt = select(Loan).order_by(Loan.id.desc())
    if owner is not None:
        stmt = stmt.where(Loan.user_id == owner)
    return list(db.scalars(stmt))
