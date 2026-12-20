"""Run from backend against a dedicated, seeded demo DB with no other servers on its ports."""

from pathlib import Path
from urllib.request import urlopen, Request
import os
import sys
import subprocess
import secrets
import json
import time
from dotenv import dotenv_values
from playwright.sync_api import sync_playwright
from sqlalchemy.engine import make_url

server = dotenv_values(".env.integration")
front = dotenv_values("../booknest-react/.env.local")
url = f"http://{front['DEV_HOST']}:{front['DEV_PORT']}"
out = Path(os.environ["DEMO_OUTPUT"]).resolve()
out.mkdir(exist_ok=True, parents=True)
assert make_url(server["DATABASE_URL"]).database.endswith(("clone", "_demo"))
assert int(os.environ["ACCESS_SECONDS"]) <= 10
log = (out / "api.log").open("w", encoding="utf8")


def start():
    proc = subprocess.Popen(
        [
            sys.executable,
            "-c",
            """from app.core.security import settings
import uvicorn,threading,sys
server=uvicorn.Server(uvicorn.Config('app.main:app',host=settings.api_host,port=settings.api_port))
def watch():
    sys.stdin.readline()
    server.should_exit=True
threading.Thread(target=watch,daemon=True).start()
server.run()""",
        ],
        stdin=subprocess.PIPE,
        stderr=log,
        stdout=log,
    )
    for _ in range(90):
        if proc.poll() is not None:
            raise RuntimeError("API startup failed")
        try:
            with urlopen(url + "/health", timeout=2) as r:
                if r.status == 200:
                    return proc
        except OSError:
            time.sleep(0.5)
    raise RuntimeError("Vite or API is unavailable")


def stop(proc):
    proc.stdin.close()
    proc.wait(timeout=25)


def run():
    proc = start()
    try:
        uid = secrets.token_hex(3)
        reader = f"reader{uid}@example.org"
        staff = f"staff{uid}@example.org"
        pwd = "A7" + secrets.token_urlsafe(14)
        title = "Northern Lights " + uid
        edited = title + " II"
        isbn = str(9780000000000 + secrets.randbelow(999999999) + 100)
        with urlopen(
            Request(
                url + "/auth/register",
                json.dumps(dict(email=staff, password=pwd)).encode(),
                {"Content-Type": "application/json"},
            )
        ) as response:
            assert response.status == 201
        subprocess.run(
            [sys.executable, "manage_role.py", staff, "librarian"], check=True
        )
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome")
            ctx = browser.new_context(
                viewport={"width": 1360, "height": 1000},
                record_video_dir=out,
                record_video_size={"width": 1360, "height": 1000},
            )
            page = ctx.new_page()
            page.set_default_timeout(18000)
            calls = []

            def record(r):
                if r.url.startswith(url) and r.url[len(url) :].startswith(
                    ("/api/", "/auth/", "/loans")
                ):
                    calls.append(
                        (
                            r.request.method,
                            r.url[len(url) :],
                            r.status,
                            r.headers.get("x-request-id"),
                        )
                    )

            page.on("response", record)

            def shot(i):
                page.wait_for_timeout(450)
                page.screenshot(path=out / f"{i:02}.png")
                print("screen", i, flush=True)
                page.wait_for_timeout(400)

            def btn(name):
                return page.get_by_role("button", name=name, exact=True).first

            def link(name):
                return page.get_by_role("link", name=name, exact=True).first

            def text(name):
                return page.get_by_text(name, exact=True).first

            def creds(email):
                page.locator("[name=email]").fill(email)
                page.locator("[name=password]").fill(pwd)

            def logout():
                btn("Выйти").click()
                btn("Войти").wait_for()

            try:
                page.goto(url + "/register")
                btn("Создать аккаунт").wait_for()
                shot(1)
                creds(reader)
                btn("Создать аккаунт").click()
                btn("Взять").wait_for()
                shot(2)
                logout()
                shot(3)
                creds(staff)
                btn("Войти").click()
                btn("Новая книга").wait_for()
                shot(4)
                link("Каталог").click()
                page.locator("article").first.wait_for()
                shot(5)
                search = page.get_by_role("searchbox")
                search.fill("Solaris")
                link("Solaris").wait_for()
                shot(6)
                link("Solaris").click()
                link("Редактировать книгу").wait_for()
                shot(7)
                link("Библиотека").click()
                btn("Новая книга").click()
                shot(8)
                for key, value in dict(
                    title=title, isbn=isbn, genre="Adventure", year="2001"
                ).items():
                    page.locator("[name=" + key + "]").fill(value)
                shot(9)
                btn("Сохранить").click()
                text("Книга сохранена").wait_for()
                search.fill(title)
                text(title).wait_for()
                shot(10)
                btn("Изменить").click()
                page.locator("[name=title]").fill(edited)
                page.locator("[name=year]").fill("2002")
                shot(11)
                btn("Сохранить").click()
                text(edited).wait_for()
                shot(12)
                link("Каталог").click()
                search.fill(edited)
                link(edited).wait_for()
                shot(13)
                search.fill("no-book-" + uid)
                page.locator("article").first.wait_for(state="hidden")
                shot(14)
                logout()
                creds(reader)
                btn("Войти").click()
                btn("Взять").wait_for()
                search.fill(edited)
                text(edited).wait_for()
                shot(15)
                page.wait_for_timeout((int(os.environ["ACCESS_SECONDS"]) + 1) * 1000)
                marker = len(calls)
                btn("Взять").click()
                btn("Вернуть").wait_for()
                flow = [
                    (path, status)
                    for method, path, status, _ in calls[marker:]
                    if method == "POST"
                ]
                assert flow[:3] == [
                    ("/loans", 401),
                    ("/auth/refresh", 200),
                    ("/loans", 201),
                ], flow
                print("Renewal:", flow[:3], flush=True)
                shot(16)
                btn("Вернуть").click()
                text("Книга возвращена").wait_for()
                shot(17)
                link("Аккаунт").click()
                text("Читатель").wait_for()
                shot(18)
                logout()
                shot(19)
                page.goto(url + "/wishlist")
                page.wait_for_url("**/login?next=*")
                creds(reader)
                btn("Войти").click()
                page.wait_for_url("**/wishlist")
                shot(20)
                ctx.clear_cookies()
                page.wait_for_timeout((int(os.environ["ACCESS_SECONDS"]) + 1) * 1000)
                link("Библиотека").click()
                page.wait_for_url("**/login?next=*")
                assert "library" in page.url
                shot(21)
                creds(reader)
                btn("Войти").click()
                btn("Взять").wait_for()
                shot(22)
                logout()
                page.goto(url + "/books/0")
                text("Повторить").wait_for()
                shot(23)
                stop(proc)
                page.goto(url + "/books")
                page.get_by_role("alert").wait_for()
                shot(24)
                proc = start()
                btn("Повторить").click()
                page.locator("article").first.wait_for()
                shot(25)
            finally:
                (out / "network.json").write_text(json.dumps(calls, indent=2))
                ctx.close()
                page.video.save_as(out / "scenario.webm")
                browser.close()
    finally:
        if proc.poll() is None:
            stop(proc)
        log.close()


if __name__ == "__main__":
    run()
