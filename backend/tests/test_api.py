from app.core.storage import get_db
from app.main import app


def error(res, status):
    assert res.status_code == status
    body = res.json()
    assert set(body) == {"message", "code", "details", "request_id"}
    assert body["request_id"] == res.headers["x-request-id"]
    assert body["message"] and body["code"] and isinstance(body["details"], list)


def test_register(client, signup):
    res = client.post("/auth/register", json=signup)
    assert res.status_code == 201 and set(res.json()) == {"email", "id", "role"}


def test_duplicate(client, signup):
    assert client.post("/auth/register", json=signup).status_code == 201
    error(client.post("/auth/register", json=signup), 409)


def test_validation(client, signup):
    signup["password"] = "abc"
    res = client.post("/auth/register", json=signup)
    error(res, 422)
    assert res.json()["details"][0]["field"] == "password" and "abc" not in res.text


def test_anonymous(client):
    error(client.get("/auth/me"), 401)


def test_forbidden(client, data):
    id, headers = data
    error(client.delete(f"/api/v1/books/{id}", headers=headers[0]), 403)


def test_missing(client):
    error(client.get("/api/v1/books/0"), 404)


def test_conflict_last_copy(client, data):
    id, headers = data
    assert (
        client.post("/loans", json={"book_id": id}, headers=headers[0]).status_code
        == 201
    )
    error(client.post("/loans", json={"book_id": id}, headers=headers[2]), 409)


def test_private_return(client, data):
    id, headers = data
    loan = client.post("/loans", json={"book_id": id}, headers=headers[0]).json()
    path = f"/loans/{loan['id']}"
    error(client.patch(path, headers=headers[2]), 404)
    assert client.patch(path, headers=headers[0]).status_code == 200
    assert client.get(f"/api/v1/books/{id}").json()["available"]


def test_catalog_changes(client, data):
    id, headers = data
    res = client.patch(
        f"/api/v1/books/{id}", headers=headers[1], json={"title": "New edition"}
    )
    assert res.status_code == 200 and res.json()["title"] == "New edition"
    assert client.get("/api/v1/books?q=edition").json()["total"] == 1


def test_refresh(client, signup):
    client.post("/auth/register", json=signup)
    pair = client.post(
        "/auth/token",
        data={"username": signup["email"], "password": signup["password"]},
    ).json()
    token = client.post(
        "/auth/refresh", json={"refresh_token": pair["refresh_token"]}
    ).json()["access_token"]
    assert (
        client.get("/auth/me", headers={"Authorization": "Bearer " + token}).json()[
            "email"
        ]
        == signup["email"]
    )


def test_safe_server_failure(client):
    def broken():
        raise RuntimeError("internal-diagnostic")

    app.dependency_overrides[get_db] = broken
    res = client.get("/api/v1/books")
    error(res, 500)
    assert "internal-diagnostic" not in res.text and "Traceback" not in res.text


def test_trace_success(client):
    assert (
        client.get("/health").headers["x-request-id"]
        != client.get("/health").headers["x-request-id"]
    )
