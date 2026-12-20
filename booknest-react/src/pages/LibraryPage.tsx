import { useState, useEffect, type FormEvent } from "react";
import { api } from "../api/client";
import { useAuth } from "../contexts/useAuth";
type Book = {
  id: number;
  title: string;
  genre: string;
  year: number;
  available: boolean;
  author_id: number;
  isbn: string;
};
type Loan = {
  id: number;
  user_id: number;
  book_id: number;
  due_on: string;
  returned_on: string | null;
};
type Page<T> = { items: T[]; total: number };
export default function LibraryPage() {
  const { user, loading } = useAuth();
  const staff = user?.role === "librarian";
  const [books, setBooks] = useState<Book[]>([]);
  const [authors, setAuthors] = useState<{ id: number; name: string }[]>([]);
  const [loans, setLoans] = useState<Loan[]>([]);
  const [edit, setEdit] = useState<Partial<Book> | null>(null);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const [version, setVersion] = useState(0);
  const [query, setQuery] = useState("");
  useEffect(() => {
    let live = true;
    async function pages<T>(name: string) {
      const rows: T[] = [];
      for (let page = 1; ; page++) {
        const result = await api<Page<T>>(
          "/api/v1/" + name + "?size=100&page=" + page,
        );
        rows.push(...result.items);
        if (!live || rows.length >= result.total || !result.items.length)
          return rows;
      }
    }
    Promise.all([
      pages<Book>("books"),
      pages<{ id: number; name: string }>("authors"),
      user ? api<Loan[]>("/loans") : [],
    ])
      .then(([b, a, l]) => {
        if (live) {
          setBooks(b);
          setAuthors(a);
          setLoans(l);
        }
      })
      .catch((e) => {
        if (live) setMsg(e.message);
      });
    return () => {
      live = false;
    };
  }, [user, version]);
  async function act(
    path: string,
    method: string,
    body: unknown,
    message: string,
  ) {
    setBusy(true);
    setMsg("");
    try {
      await api(path, { method, body: JSON.stringify(body) });
      setMsg(message);
      setEdit(null);
      setVersion((v) => v + 1);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Ошибка операции");
    } finally {
      setBusy(false);
    }
  }
  function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.currentTarget));
    void act(
      "/api/v1/books" + (edit?.id ? "/" + edit.id : ""),
      edit?.id ? "PATCH" : "POST",
      { ...data, year: Number(data.year), author_id: Number(data.author_id) },
      "Книга сохранена",
    );
  }
  if (loading) return <p>Загрузка…</p>;
  return (
    <main className="library">
      <div className="line">
        <h1>Библиотека</h1>
        {staff && <button onClick={() => setEdit({})}>Новая книга</button>}
      </div>
      {msg && <p role="status">{msg}</p>}
      {edit && staff && (
        <form key={edit.id ?? "new"} onSubmit={save}>
          <label>
            Название
            <input name="title" required defaultValue={edit.title} />
          </label>
          <label>
            Автор
            <select name="author_id" defaultValue={edit.author_id}>
              {authors.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            ISBN
            <input name="isbn" required defaultValue={edit.isbn} />
          </label>
          <label>
            Жанр
            <input name="genre" required defaultValue={edit.genre} />
          </label>
          <label>
            Год
            <input
              type="number"
              name="year"
              required
              defaultValue={edit.year}
            />
          </label>
          <button disabled={busy}>Сохранить</button>
          <button type="button" onClick={() => setEdit(null)}>
            Отмена
          </button>
        </form>
      )}
      {user && (
        <details open={!staff}>
          <summary>
            {staff ? "Все выдачи" : "Мои выдачи"} · {loans.length}
          </summary>
          {loans.map((l) => (
            <div className="line" key={l.id}>
              <strong>
                {books.find((b) => b.id === l.book_id)?.title ??
                  "#" + l.book_id}
              </strong>
              {staff && <span>Читатель № {l.user_id}</span>}
              <span>
                {l.returned_on
                  ? "Возвращена " + l.returned_on
                  : "До " + l.due_on}
              </span>
              {!staff && !l.returned_on && (
                <button
                  disabled={busy}
                  onClick={() =>
                    act(
                      "/loans/" + l.id,
                      "PATCH",
                      undefined,
                      "Книга возвращена",
                    )
                  }
                >
                  Вернуть
                </button>
              )}
            </div>
          ))}
        </details>
      )}
      <input
        type="search"
        aria-label="Поиск по названию"
        placeholder="Поиск по названию"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      {books
        .filter((b) => b.title.toLowerCase().includes(query.toLowerCase()))
        .map((b) => (
          <div key={b.id} className="line">
            <div>
              <strong>{b.title}</strong>
              <br />
              {authors.find((a) => a.id === b.author_id)?.name} · {b.year} ·{" "}
              {b.genre}
            </div>
            {staff ? (
              <>
                <button
                  onClick={() => {
                    setEdit(b);
                    window.scrollTo(0, 0);
                  }}
                >
                  Изменить
                </button>
                <button
                  disabled={busy}
                  onClick={() => {
                    if (confirm("Удалить книгу?"))
                      void act(
                        "/api/v1/books/" + b.id,
                        "DELETE",
                        undefined,
                        "Книга удалена",
                      );
                  }}
                >
                  Удалить
                </button>
              </>
            ) : user && b.available ? (
              <button
                disabled={busy}
                onClick={() =>
                  act(
                    "/loans",
                    "POST",
                    { book_id: b.id },
                    "Книга выдана на 14 дней",
                  )
                }
              >
                Взять
              </button>
            ) : (
              <span>{b.available ? "Доступна" : "На руках"}</span>
            )}
          </div>
        ))}
    </main>
  );
}
