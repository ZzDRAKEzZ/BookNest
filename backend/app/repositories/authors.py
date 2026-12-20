
from app.core.storage import authors


def get_all_authors():
    return list(authors.values())


def get_author(author_id: int):
    return authors.get(author_id)


def create_author(data: dict):
    author_id = max(authors.keys(), default=0) + 1

    author = {
        "id": author_id,
        **data
    }

    authors[author_id] = author
    return author


def update_author(author_id: int, data: dict):
    author = authors.get(author_id)

    if author is None:
        return None

    author.update(data)
    return author


def delete_author(author_id: int):
    return authors.pop(author_id, None)
