#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Only read the four demo values. Never source arbitrary shell commands.
value(){ sed -n "s/^$1=//p" .env; }
printf '%s\n' "$(value READER_EMAIL)" "$(value READER_PASSWORD)" "$(value STAFF_EMAIL)" "$(value STAFF_PASSWORD)" |
  docker compose exec -T api python -c '
import sys
from sqlalchemy.orm import Session
from app.core.storage import engine
from app.core.security import passwords
from app.models import User
from app.repositories.accounts import by_email
from app.schemas.auth import Register

with Session(engine) as db, db.begin():
    for role in ("member","librarian"):
        data=Register(email=input(),password=input())
        email=str(data.email).lower()
        pwd=data.password.get_secret_value()
        user=by_email(db,email)
        if user is None:
            db.add(User(email=email,role=role,password_hash=passwords.hash(pwd),is_active=True))
        elif not (user.is_active and user.role==role and passwords.verify(pwd,user.password_hash)):
            sys.exit("Existing account mismatch. No accounts changed.")
        print(role,email)
'
