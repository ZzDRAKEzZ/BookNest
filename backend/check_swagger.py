from playwright.sync_api import sync_playwright
import subprocess
import sys
import time
import json
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
import socket


def verify(base: str) -> None:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1250, "height": 960})
        page.set_default_timeout(5000)
        page.goto(base + "/docs")
        cases = json.loads(Path("requests.json").read_text())
        for n, i in enumerate([1, 5, 6, 7, 8, 9, 19, 22]):
            method, path, status, *data = cases[i]
            endpoint = "/api/v1" + path.replace("/1", "/{id}")
            block = page.locator(
                f'.opblock-{method.lower()}:has([data-path="{endpoint}"])'
            )
            block.locator(".opblock-summary-control").click()
            block.locator(".try-out__btn").click()
            if "{id}" in endpoint:
                block.locator("input").first.fill("1")
            if data:
                block.locator("textarea.body-param__text").fill(
                    json.dumps(data[0], indent=2)
                )
            with page.expect_response(
                lambda r: r.request.method == method
                and r.url == base + "/api/v1" + path
            ) as pending:
                block.locator("button.execute").click()
            response = pending.value
            print(method, path, response.status, flush=True)
            assert response.status == status and b"_revision" not in response.body()
            if status == 204:
                assert not response.body()
            if method == "PATCH":
                assert (
                    response.json()["available"] is False
                    and response.json()["title"] == "Solaris"
                )
            live = block.locator(".live-responses-table")
            live.get_by_text(str(status), exact=True).first.wait_for()
            page.wait_for_timeout(300)
            page.evaluate("(y)=>window.scrollBy(0,y)", live.bounding_box()["y"] - 350)
            page.screenshot(path=f"../docs/lab7/{n:02}-{status}.png")
            page.goto(base + "/docs")
            page.reload()
        browser.close()


if __name__ == "__main__":
    import os

    if not os.getenv("DATABASE_URL", "").split("/")[-1].startswith("lab8test"):
        raise SystemExit("Use a fresh migrated lab8test database via DATABASE_URL")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)]
    )
    try:
        for _ in range(100):
            try:
                with urlopen(base + "/health", timeout=2):
                    break
            except URLError:
                time.sleep(0.1)
        verify(base)
    finally:
        server.terminate()
        server.wait()
