"""Local database operator command. Never exposed through the HTTP API."""

import argparse
from sqlalchemy.orm import Session
from app.core.storage import engine
from app.repositories.accounts import by_email


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("email")
    parser.add_argument("role", choices=("member", "librarian"))
    args = parser.parse_args()
    with Session(engine) as db, db.begin():
        user = by_email(db, args.email)
        if not user or not user.is_active:
            raise SystemExit("Сначала зарегистрируйте активную учётную запись")
        user.role = args.role
    print("Роль изменена. Войдите заново.")


if __name__ == "__main__":
    main()
