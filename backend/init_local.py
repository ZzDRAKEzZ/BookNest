"""Generate ignored local configuration without printing credentials."""

from pathlib import Path
import os
import secrets
from urllib.parse import quote
from dotenv import dotenv_values
import re


def main() -> None:
    back = Path(".env.integration")
    front = Path("../booknest-react/.env.local")
    if back.exists() or front.exists():
        raise SystemExit("Local configuration exists. Edit the ignored files directly.")
    name = os.environ["PGDATABASE"]
    if not re.fullmatch("[a-z][a-z0-9_]{0,50}", name) or name.endswith("_test"):
        raise SystemExit("Use an ordinary PostgreSQL database name, without _test")
    user = quote(os.environ["PGUSER"], safe="")
    password = quote(os.environ["PGPASSWORD"], safe="")
    address = os.environ["PGHOST"] + ":" + str(int(os.environ["PGPORT"]))
    url = f"postgresql+psycopg://{user}:{password}@{address}/{name}"
    server = dotenv_values(".env.example")
    client = dotenv_values("../booknest-react/.env.example")
    for values in (server, client):
        for key in values:
            if key in os.environ:
                values[key] = os.environ[key]
    server.update(
        DATABASE_URL=url,
        TEST_DATABASE_URL=url + "_test",
        SECRET_KEY=secrets.token_urlsafe(48),
    )
    client["API_TARGET"] = "http://" + server["API_HOST"] + ":" + server["API_PORT"]
    for path, values in [(back, server), (front, client)]:
        with path.open("x", encoding="utf-8") as output:
            for key, value in values.items():
                print(f"{key}={value}", file=output)


if __name__ == "__main__":
    main()
