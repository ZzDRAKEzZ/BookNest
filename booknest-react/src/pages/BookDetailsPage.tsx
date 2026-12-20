import { useAuth } from "../contexts/useAuth";
import { Link, useParams } from "react-router-dom";
import type { BookFormData } from "../schemas/bookSchema";

export default function BookDetailsPage() {
  const { user } = useAuth();
  const { bookId } = useParams();

  const books = JSON.parse(
    localStorage.getItem("booknest_custom_books") || "[]",
  ) as BookFormData[];

  const index = Number(bookId);
  const book = books[index];

  if (!book || !Number.isInteger(index) || index < 0) {
    return (
      <main className="app">
        <h1>Книга не найдена</h1>
        <Link to="/books">Вернуться в каталог</Link>
      </main>
    );
  }

  return (
    <main className="app">
      <h1>{book.title}</h1>
      <p>
        <strong>Автор:</strong> {book.author}
      </p>
      <p>
        <strong>Жанр:</strong>{" "}
        {book.genre === "Другое" ? book.customGenre : book.genre}
      </p>
      <p>
        <strong>Год:</strong> {book.year}
      </p>
      <p>
        <strong>Страниц:</strong> {book.pages}
      </p>
      <p>
        <strong>Описание:</strong> {book.description}
      </p>

      {user?.role === "librarian" && (
        <Link to={`/books/${index}/edit`}>Редактировать книгу</Link>
      )}
      <br />
      <Link to="/books">Вернуться в каталог</Link>
    </main>
  );
}
