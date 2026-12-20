import { useNavigate, useParams } from "react-router-dom";
import BookForm from "../components/BookForm";
import type { BookFormData } from "../schemas/bookSchema";

export default function EditBookPage() {
  const { bookId } = useParams();
  const navigate = useNavigate();

  const books = JSON.parse(
    localStorage.getItem("booknest_custom_books") || "[]"
  ) as BookFormData[];

  const index = Number(bookId);
  const book = books[index];

  if (!book || !Number.isInteger(index) || index < 0) {
    return (
      <main className="app">
        <h1>Книга не найдена</h1>
        <button onClick={() => navigate("/books")}>Вернуться в каталог</button>
      </main>
    );
  }

  function handleSubmit(data: BookFormData) {
    const updated = books.map((entry,i)=>i===index?data:entry);

    localStorage.setItem(
      "booknest_custom_books",
      JSON.stringify(updated)
    );

    alert("Изменения сохранены!");
    navigate("/books");
  }

  return (
    <main className="app">
      <h1>Редактирование книги</h1>
      <BookForm initialData={book} onSubmit={handleSubmit} />
    </main>
  );
}