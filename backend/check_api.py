from pathlib import Path
import json
import subprocess
import sys
import time
import socket
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def run(port: int) -> None:
    base = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            with urlopen(base + "/openapi.json", timeout=2) as response:
                assert json.load(response) == json.loads(
                    Path("openapi.json").read_text()
                )
            break
        except URLError:
            time.sleep(0.1)
    else:
        raise RuntimeError("Startup failed")
    for i, (method, path, code, *body) in enumerate(
        json.loads(Path("requests.json").read_text())
    ):
        url = base + ("" if path == "/health" else "/api/v1") + path
        req = Request(
            url,
            json.dumps(body[0]).encode() if body else None,
            {"Content-Type": "application/json"},
            method=method,
        )
        try:
            result = urlopen(req, timeout=3)
        except HTTPError as exc:
            result = exc
        with result:
            raw = result.read()
            assert result.status == code, (path, result.status, raw)
            assert b"_revision" not in raw
            if code == 204:
                assert raw == b""
            else:
                obj = json.loads(raw)
                if i == 9:
                    assert obj["title"] == "Solaris" and obj["available"] is False
                if i in (4, 11, 12):
                    assert set(obj) == {"items", "total", "page", "size"}
                    assert obj["total"] == (2 if i == 12 else 1)
                    assert [r["id"] for r in obj["items"]] == [2 if i == 11 else 1]
                if i == 12:
                    assert obj["page"] == 2 and obj["size"] == 1
    print(i + 1, "checks passed")


if __name__ == "__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ]
    )
    try:
        run(port)
    finally:
        server.terminate()
        server.wait()
