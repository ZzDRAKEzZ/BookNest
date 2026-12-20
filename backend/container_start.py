"""Boot without placing database credentials in an image layer or command line."""

import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine, inspect
import uvicorn


def start() -> None:
    url = URL.create(
        "postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["POSTGRES_DB"],
    )
    os.environ["DATABASE_URL"] = url.render_as_string(hide_password=False)
    engine = create_engine(url)
    fresh = not inspect(engine).has_table("alembic_version")
    command.upgrade(Config("alembic.ini"), "head")
    print("Alembic: upgrade head OK")
    if fresh and os.getenv("SEED_DEMO") == "true":
        script = Path("/seed.sql").read_text(encoding="utf-8-sig").strip()
        with engine.begin() as conn:
            conn.exec_driver_sql(
                script.removeprefix("BEGIN;").removesuffix("COMMIT;"),
                execution_options={"no_parameters": True},
            )
            conn.exec_driver_sql("""INSERT INTO books(id,author_id,title,isbn,year)
                VALUES (42,1,'The Futurological Congress','9780156340407',1971)""")
            conn.exec_driver_sql("INSERT INTO book_genres VALUES (42,1,1)")
            conn.exec_driver_sql("ALTER TABLE books ALTER COLUMN id RESTART WITH 43")
        print("Demo catalog loaded once")
    engine.dispose()
    uvicorn.run(
        "app.main:app", host=os.environ["API_HOST"], port=int(os.environ["API_PORT"])
    )


if __name__ == "__main__":
    start()
