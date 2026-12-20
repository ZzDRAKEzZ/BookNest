import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import type { Book, Filters } from "../types";
import { useBooks } from "../hooks/useBooks";
import { useDebounce } from "../hooks/useDebounce";
import FiltersPanel from "../components/FiltersPanel";
import BookList from "../components/BookList";
import Wishlist from "../components/Wishlist";
import Pagination from "../components/Pagination";
import Spinner from "../components/Spinner";
import EmptyState from "../components/EmptyState";
import ErrorBox from "../components/ErrorBox";
import "../App.css";

const initialFilters: Filters = {
  query: "",
  genre: "",
  sortBy: "title",
  availableOnly: false,
};

function readWishlist(): Book[] {
  try {
    const saved = localStorage.getItem("booknest-wishlist");
    return saved ? (JSON.parse(saved) as Book[]) : [];
  } catch {
    return [];
  }
}

export default function BooksPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const filters: Filters = {
    query: searchParams.get("q") ?? initialFilters.query,
    genre: searchParams.get("genre") ?? "",
    sortBy:
      (searchParams.get("sort") as Filters["sortBy"]) ?? initialFilters.sortBy,
    availableOnly: searchParams.get("available") === "true",
  };

  const page = Math.max(1, Number(searchParams.get("page")) || 1);

  const [wishlist, setWishlist] = useState<Book[]>(readWishlist);

  const debouncedQuery = useDebounce(filters.query, 350);

  const { books, genres, total, loading, error, refetch } = useBooks(
    debouncedQuery,
    page,
    filters.genre,
    filters.sortBy,
    filters.availableOnly,
  );

  useEffect(() => {
    localStorage.setItem("booknest-wishlist", JSON.stringify(wishlist));
  }, [wishlist]);

  const visibleBooks = books;
  function updateFilters(nextFilters: Filters) {
    const params = new URLSearchParams(searchParams);

    params.set("q", nextFilters.query);

    if (nextFilters.genre) {
      params.set("genre", nextFilters.genre);
    } else {
      params.delete("genre");
    }

    params.set("sort", nextFilters.sortBy);

    if (nextFilters.availableOnly) {
      params.set("available", "true");
    } else {
      params.delete("available");
    }

    params.delete("page");
    setSearchParams(params);
  }

  function changePage(nextPage: number) {
    const params = new URLSearchParams(searchParams);

    if (nextPage > 1) {
      params.set("page", String(nextPage));
    } else {
      params.delete("page");
    }

    setSearchParams(params);
  }

  function toggleWishlist(book: Book) {
    setWishlist((current) =>
      current.some((item) => item.key === book.key)
        ? current.filter((item) => item.key !== book.key)
        : [...current, book],
    );
  }

  return (
    <main className="app">
      <FiltersPanel
        filters={filters}
        genres={genres}
        onFiltersChange={updateFilters}
        onReset={() => updateFilters(initialFilters)}
      />

      <p className="results-count">
        Найдено книг: {total.toLocaleString("ru-RU")}
      </p>

      {loading && <Spinner />}

      {!loading && error && <ErrorBox message={error} onRetry={refetch} />}

      {!loading && !error && books.length === 0 && <EmptyState />}

      {!loading && !error && books.length > 0 && (
        <>
          {visibleBooks.length > 0 ? (
            <BookList
              books={visibleBooks}
              wishlist={wishlist}
              onToggleWishlist={toggleWishlist}
            />
          ) : (
            <EmptyState
              title="Нет совпадений"
              message="Попробуйте изменить фильтры."
            />
          )}

          <Pagination
            currentPage={page}
            totalPages={Math.max(1, Math.ceil(total / 12))}
            onPageChange={changePage}
          />
        </>
      )}

      <Wishlist books={wishlist} onToggleWishlist={toggleWishlist} />
    </main>
  );
}
