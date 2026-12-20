import { useState, useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { Edition, Author } from "../api/booksApi";
import { useAuth } from "../contexts/useAuth";
export default function BookDetailsPage() {
  const { bookId } = useParams();
  const { user } = useAuth();
  const [book, setBook] = useState<(Edition & { author: string }) | null>(null);
  const [problem, setProblem] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const c = new AbortController();

    async function load() {
      const b = await api<Edition>(
        "/api/v1/books/" + encodeURIComponent(bookId ?? ""),
        { signal: c.signal },
      );
      const a = await api<Author>("/api/v1/authors/" + b.author_id, {
        signal: c.signal,
      });
      if (!c.signal.aborted) setBook({ ...b, author: a.name });
    }
    load().catch((e) => {
      if (!c.signal.aborted) setProblem(e.message);
    });
    return () => c.abort();
  }, [bookId, retry]);
  return (
    <main className="library">
      <Link to="/books">Вернуться в каталог</Link>
      {problem ? (
        <>
          <p role="alert">{problem}</p>
          <button
            onClick={() => {
              setProblem("");
              setBook(null);
              setRetry((r) => r + 1);
            }}
          >
            Повторить
          </button>
        </>
      ) : !book ? (
        <p role="status">Загрузка…</p>
      ) : (
        <>
          <h1>{book.title}</h1>
          <p>
            {book.author} · {book.year} · {book.genre}
          </p>
          <p>ISBN {book.isbn}</p>
          <p>{book.available ? "Доступна" : "На руках"}</p>
          {user?.role === "librarian" ? (
            <Link to={"/books/" + book.id + "/edit"}>Редактировать книгу</Link>
          ) : (
            <Link to={"/library?q=" + encodeURIComponent(book.title)}>
              Перейти к выдаче
            </Link>
          )}
        </>
      )}
    </main>
  );
}
