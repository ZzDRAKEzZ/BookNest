import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  bookSchema,
  type BookFormData,
} from "../schemas/bookSchema";

const currentYear = new Date().getFullYear();
interface BookFormProps {
  initialData?: Partial<BookFormData>;
  onSubmit: (data: BookFormData) => void | Promise<void>;
}

interface ServerError {
  status?: number;
  message?: string;
  errors?: Record<string, string>;
}

export default function BookForm({ initialData, onSubmit }: BookFormProps) {
  const [serverError, setServerError] = useState("");

  const {
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<BookFormData>({
    resolver: zodResolver(bookSchema),
    defaultValues: {
      title: "",
      author: "",
      genre: "",
      customGenre: "",
      year: currentYear,
      pages: 1,
      description: "",
      ...initialData,
    },
  });

  useEffect(() => {
    reset({
      title: "",
      author: "",
      genre: "",
      customGenre: "",
      year: currentYear,
      pages: 1,
      description: "",
      ...initialData,
    });
  }, [initialData, reset]);

  async function submitForm(data: BookFormData) {
    setServerError("");

    try {
      await onSubmit(data);
    } catch (error) {
      const server = error as ServerError;

      if (server.status === 422 || server.status === 409) {
        if (server.errors) {
          Object.entries(server.errors).forEach(([field, message]) => {
            setError(field as keyof BookFormData, {
              type: "server",
              message,
            });
          });
        }

        setServerError(
          server.message ||
            (server.status === 409
              ? "Обнаружен конфликт данных."
              : "Проверьте правильность заполнения полей.")
        );
      } else {
        setServerError("Не удалось сохранить книгу. Попробуйте ещё раз.");
      }
    }
  }

  return (
    <form className="book-form" onSubmit={handleSubmit(submitForm)} noValidate>
      {serverError && (
        <p className="error" role="alert">{serverError}</p>
      )}

      <div className="form-field">
        <label htmlFor="title">Название книги *</label>
        <input id="title" {...register("title")} aria-invalid={!!errors.title} />
        {errors.title && <p className="error" role="alert">{errors.title.message}</p>}
      </div>

      <div className="form-field">
        <label htmlFor="author">Автор *</label>
        <input id="author" {...register("author")} aria-invalid={!!errors.author} />
        {errors.author && <p className="error" role="alert">{errors.author.message}</p>}
      </div>

      <div className="form-field">
        <label htmlFor="genre">Жанр *</label>
        <select id="genre" {...register("genre")} aria-invalid={!!errors.genre}>
          <option value="">Выберите жанр</option>
          <option value="Фэнтези">Фэнтези</option>
          <option value="Фантастика">Фантастика</option>
          <option value="Детектив">Детектив</option>
          <option value="Роман">Роман</option>
          <option value="Другое">Другое</option>
        </select>
        {errors.genre && <p className="error" role="alert">{errors.genre.message}</p>}
      </div>

      <div className="form-field">
        <label htmlFor="customGenre">Свой жанр</label>
        <input id="customGenre" {...register("customGenre")} />
        {errors.customGenre && <p className="error" role="alert">{errors.customGenre.message}</p>}
      </div>

      <div className="form-field">
        <label htmlFor="year">Год издания *</label>
        <input id="year" type="number" {...register("year", { valueAsNumber: true })} />
        {errors.year && <p className="error" role="alert">{errors.year.message}</p>}
      </div>

      <div className="form-field">
        <label htmlFor="pages">Количество страниц *</label>
        <input id="pages" type="number" {...register("pages", { valueAsNumber: true })} />
        {errors.pages && <p className="error" role="alert">{errors.pages.message}</p>}
      </div>

      <div className="form-field">
        <label htmlFor="description">Описание *</label>
        <textarea id="description" rows={5} {...register("description")} />
        {errors.description && <p className="error" role="alert">{errors.description.message}</p>}
      </div>

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Сохранение..." : "Сохранить книгу"}
      </button>
    </form>
  );
}