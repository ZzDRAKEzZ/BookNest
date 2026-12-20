"""Run only on a disposable seeded database on port 8830."""

from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from collections import defaultdict
from pathlib import Path
import secrets
import json
import os
from sqlalchemy.orm import Session
from app.core.storage import engine
from app.repositories.accounts import by_email
from app.core.security import decode
from app.models import User
from sqlalchemy import select

base = "http://127.0.0.1:8830"
logs = defaultdict(list)


def call(group: str, method: str, path: str, code: int, data=None, token="", origin=""):
    headers = {}
    if token:
        headers["Authorization"] = "Bearer " + token
    if origin:
        headers.update(
            {
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization",
            }
        )
    if path == "/auth/token" and method == "POST":
        body = urlencode(data).encode()
    else:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode() if data is not None else None
    try:
        r = urlopen(Request(base + path, body, headers, method=method), timeout=15)
    except HTTPError as e:
        r = e
    with r:
        raw = r.read()
        assert r.status == code, (method, path, code, r.status)
        assert b"password_hash" not in raw and password.encode() not in raw
        item = json.loads(raw) if raw and not origin else None
        if origin:
            allowed = r.headers.get("Access-Control-Allow-Origin")
            assert allowed == (origin if code == 200 else None)
            result = dict(origin=origin, allow_origin=allowed)
        elif isinstance(item, dict) and "access_token" in item:
            result = {"response_fields": list(item)}
        else:
            result = item
        logs[group].append(
            f"{method} {path}  →  HTTP {r.status}\n"
            + json.dumps(result, ensure_ascii=False, indent=2)
        )
        return item


def promote(email: str) -> None:
    with Session(engine) as db, db.begin():
        account = by_email(db, email)
        account.role = "librarian"


if __name__ == "__main__":
    assert (
        engine.url.database.startswith("lab9test")
        and os.environ.get("LAB9_TEST") == "yes"
    )
    password = "Book9" + secrets.token_hex(12)
    emails = ["member@example.org", "staff@example.org"]
    for email in emails:
        call(
            "register",
            "POST",
            "/auth/register",
            201,
            dict(email=email, password=password),
        )
    promote(emails[1])
    call(
        "duplicate",
        "POST",
        "/auth/register",
        409,
        dict(email=emails[0].upper(), password=password),
    )
    call(
        "password",
        "POST",
        "/auth/register",
        422,
        dict(email="short@example.org", password="abc"),
    )
    call(
        "role",
        "POST",
        "/auth/register",
        422,
        dict(email="new@example.org", password=password, role="librarian"),
    )
    pairs = [
        call("login", "POST", "/auth/token", 200, dict(username=e, password=password))
        for e in emails
    ]
    member, staff = [p["access_token"] for p in pairs]
    for kind in ("access", "refresh"):
        payload = decode(pairs[0][kind + "_token"], kind)
        assert payload["exp"] - payload["iat"] == (1200 if kind == "access" else 604800)
        logs["claims"].append(json.dumps(payload, indent=2))
    access = call(
        "refresh",
        "POST",
        "/auth/refresh",
        200,
        dict(refresh_token=pairs[0]["refresh_token"]),
    )["access_token"]
    call("refresh", "GET", "/auth/me", 200, token=access)
    call("types", "POST", "/auth/refresh", 401, dict(refresh_token=member))
    call("types", "GET", "/auth/me", 401, token=pairs[0]["refresh_token"])
    call("foreign", "GET", "/loans/1", 404, token=member)
    call("foreign", "PATCH", "/loans/1", 404, token=member)
    call("owner", "POST", "/loans", 403, dict(book_id=1, user_id=1), member)
    call("cors", "OPTIONS", "/auth/token", 400, origin="http://127.0.0.1:5000")
    call("cors", "OPTIONS", "/auth/token", 200, origin="http://127.0.0.1:5179")
    mismatch = [
        call(
            "failure",
            "POST",
            "/auth/token",
            401,
            dict(username=e, password="WrongValue9"),
        )
        for e in (emails[0], "none@example.org")
    ]
    assert mismatch[0] == mismatch[1]
    call(
        "limit",
        "POST",
        "/auth/token",
        401,
        dict(username=emails[0], password="WrongValue9"),
    )
    call(
        "limit",
        "POST",
        "/auth/token",
        429,
        dict(username=emails[0], password="WrongValue9"),
    )
    matrix = []
    for name, tok, codes in [
        ("guest", "", [200, 401, 401, 401, 401, 401]),
        ("member", member, [200, 200, 403, 201, 404, 200]),
        ("librarian", staff, [200, 200, 201, 403, 200, 200]),
    ]:
        ops = [
            ("GET", "/api/v1/books?size=1", None),
            ("GET", "/auth/me", None),
            ("POST", "/api/v1/authors", {"name": "New Author"}),
            ("POST", "/loans", {"book_id": 1}),
            ("GET", "/loans/1", None),
            ("GET", "/loans", None),
        ]
        for (method, path, data), code in zip(ops, codes):
            obj = call(name + path.split("?")[0], method, path, code, data, tok)
            matrix.append(f"{name:11} {method:6} {path:24} {code}    {code}")
            if method == "POST" and code == 201 and path == "/loans":
                owned = obj["id"]
            if path == "/loans" and method == "GET" and tok:
                assert len(obj) == (1 if tok == member else 21)
    logs["matrix"] = [
        "role        method path                     expected / actual\n"
        + "\n".join(matrix)
    ]
    call("return", "GET", f"/loans/{owned}", 200, token=member)
    call("return", "PATCH", f"/loans/{owned}", 200, token=member)
    for resource in ("authors", "books"):
        for method in ("POST", "PATCH", "DELETE"):
            path = "/api/v1/" + resource + ("" if method == "POST" else "/1")
            for tok, code in [("", 401), (member, 403)]:
                call(
                    "catalog",
                    method,
                    path,
                    code,
                    {} if method != "DELETE" else None,
                    tok,
                )
    call("edit", "PATCH", "/api/v1/authors/6", 200, {"name": "Edited Author"}, staff)
    call("edit", "DELETE", "/api/v1/authors/6", 204, token=staff)
    book = call(
        "book",
        "POST",
        "/api/v1/books",
        201,
        dict(
            title="Test edition",
            year=2020,
            genre="Drama",
            author_id=1,
            isbn="123456789X",
        ),
        staff,
    )
    call(
        "book", "PATCH", "/api/v1/books/" + str(book["id"]), 200, dict(year=2021), staff
    )
    call("book", "DELETE", "/api/v1/books/" + str(book["id"]), 204, token=staff)
    with Session(engine) as db, db.begin():
        user = db.scalar(select(User).where(User.email == emails[0]))
        user.is_active = False
    call("inactive", "GET", "/auth/me", 401, token=member)
    call(
        "inactive",
        "POST",
        "/auth/refresh",
        401,
        dict(refresh_token=pairs[0]["refresh_token"]),
    )
    Path("../docs/lab9/results.json").write_text(
        json.dumps(logs, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Passed", sum(map(len, logs.values())) - 3, "HTTP checks")

