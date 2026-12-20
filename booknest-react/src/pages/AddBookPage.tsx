import { useNavigate } from "react-router-dom";
import BookForm from "../components/BookForm";
import type { BookFormData } from "../schemas/bookSchema";

export default function AddBookPage() {
  const navigate = useNavigate();

  function handleSubmit(data: BookFormData) {
    const savedBooks = JSON.parse(
      localStorage.getItem("booknest_custom_books") || "[]"
    ) as BookFormData[];

    savedBooks.push(data);

    localStorage.setItem(
      "booknest_custom_books",
      JSON.stringify(savedBooks)
    );

    alert("Книга успешно добавлена!");
    navigate("/books");
  }

  return (
    <main className="app">
      <h1>Добавление книги</h1>
      <p>Заполните информацию о новой книге.</p>

      <BookForm onSubmit={handleSubmit} />
    </main>
  );
}