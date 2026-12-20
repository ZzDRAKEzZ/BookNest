from concurrent.futures import ThreadPoolExecutor
import json
from threading import Barrier
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import sys


def run(base: str, book_id: int) -> None:
    gate = Barrier(2)

    def issue(uid: int) -> int:
        data = json.dumps({"book_id": book_id, "user_id": uid}).encode()
        gate.wait(timeout=5)
        try:
            result = urlopen(
                Request(base + "/loans", data, {"Content-Type": "application/json"}),
                timeout=10,
            )
        except HTTPError as exc:
            result = exc
        with result:
            print("POST /loans", data.decode(), result.status, result.read().decode())
            return result.status

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(issue, [1, 2])) == [201, 409]
    with urlopen(base + f"/books/{book_id}", timeout=5) as result:
        item = json.load(result)
        print("GET /books/", book_id, result.status, item)
        assert item["available"] is False


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
