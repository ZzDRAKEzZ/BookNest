
from fastapi import FastAPI

from app.routers import authors, books

app = FastAPI(
    title="BookNest API",
    description="REST API для управления книгами и авторами",
    version="1.0.0"
)


@app.get("/")
def read_root():
    return {"message": "BookNest API работает!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(authors.router)
app.include_router(books.router)
