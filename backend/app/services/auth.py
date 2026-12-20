from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.security import passwords, dummy, invalid, decode, Kind
from app.repositories.accounts import by_email, by_id
from app.schemas.auth import Register, valid_password
from app.models import User


def register(db: Session, data: Register) -> User:
    user = User(
        email=str(data.email).lower(),
        password_hash=passwords.hash(data.password.get_secret_value()),
        is_active=True,
        role="member",
    )
    try:
        with db.begin():
            db.add(user)
            db.flush()
    except IntegrityError as exc:
        if exc.orig.sqlstate == "23505":
            raise HTTPException(409, "Электронная почта занята") from None
        raise
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = by_email(db, email) if "\x00" not in email else None
    digest = user.password_hash if user and user.password_hash else dummy
    ok = passwords.verify(password if valid_password(password) else "", digest)
    if not ok or not user or not user.is_active:
        raise invalid()
    return user


def identify(db: Session, token: str, kind: Kind) -> User:
    data = decode(token, kind)
    user = by_id(db, int(data["sub"]))
    if not user or not user.is_active or data["role"] != user.role:
        raise invalid()
    return user
