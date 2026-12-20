import type { Book, BooksResponse, SortOption } from "../types";
import { api } from "./client";
export type Edition = {
  id: number;
  title: string;
  author_id: number;
  isbn: string;
  year: number;
  genre: string;
  available: boolean;
};
export type Author = { id: number; name: string };
type Page<T> = { items: T[]; total: number };
export async function all<T>(resource: string, signal?: AbortSignal) {
  const rows: T[] = [];
  for (let page = 1; ; page++) {
    const result = await api<Page<T>>(
      "/api/v1/" + resource + "?size=100&page=" + page,
      { signal },
    );
    rows.push(...result.items);
    if (rows.length >= result.total || !result.items.length) return rows;
  }
}
export async function searchBooks(
  query: string,
  page: number,
  signal: AbortSignal,
  genre: string,
  sort: SortOption,
  available: boolean,
): Promise<BooksResponse> {
  const params = new URLSearchParams({
    q: query.trim(),
    page: String(page),
    size: "12",
    sort: sort === "year" ? "-year" : sort === "id" ? "-id" : "title",
    available_only: String(available),
  });
  if (genre) params.set("genre", genre);
  const [data, authors, genres] = await Promise.all([
    api<Page<Edition>>("/api/v1/books?" + params, { signal }),
    all<Author>("authors", signal),
    api<string[]>("/api/v1/genres", { signal }),
  ]);
  const byId = new Map(authors.map((a) => [a.id, a.name]));
  const docs: Book[] = data.items.map((b) => ({
    key: String(b.id),
    title: b.title,
    author_name: [byId.get(b.author_id) ?? "—"],
    first_publish_year: b.year,
    subject: [b.genre],
    available: b.available,
  }));
  return { docs, numFound: data.total, genres };
}
