import { Link } from "react-router-dom";

import type { Book } from "../types";
import Badge from "./Badge";
import Button from "./Button";

interface BookCardProps {
  book: Book;
  isInWishlist: boolean;
  onToggleWishlist: (book: Book) => void;
}

export default function BookCard({
  book,
  isInWishlist,
  onToggleWishlist,
}: BookCardProps) {
  const author = book.author_name?.join(", ") || "Автор не указан";

  return (
    <article className="book-card">
      <div className="book-card__content">
        <h2>
          {/^\d+$/.test(book.key) ? (
            <Link to={"/books/" + book.key}>{book.title}</Link>
          ) : (
            book.title
          )}
        </h2>
        <p>{book.available ? "Доступна" : "На руках"}</p>
        <p>{author}</p>

        {book.first_publish_year && (
          <p>Год издания: {book.first_publish_year}</p>
        )}

        {book.subject?.[0] && <Badge>{book.subject[0]}</Badge>}

        <Button onClick={() => onToggleWishlist(book)}>
          {isInWishlist ? "Убрать из желаемого" : "В желаемое"}
        </Button>
      </div>
    </article>
  );
}
