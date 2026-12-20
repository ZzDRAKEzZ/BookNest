import { loginURL } from "./api/client";
import LibraryPage from "./pages/LibraryPage";
import "./account.css";
import type { ReactNode } from "react";
import { Routes, Route, Navigate, Link } from "react-router-dom";

import BooksPage from "./pages/BooksPage";
import AddBookPage from "./pages/AddBookPage";
import EditBookPage from "./pages/EditBookPage";
import BookDetailsPage from "./pages/BookDetailsPage";
import WishlistPage from "./pages/WishlistPage";
import LoginPage from "./pages/LoginPage";
import Layout from "./components/Layout";
import { useAuth } from "./contexts/useAuth";

function RequireAuth({
  children,
  staff = false,
}: {
  children: ReactNode;
  staff?: boolean;
}) {
  const { user, loading } = useAuth();
  if (loading) return <p>Загрузка…</p>;

  if (!user) {
    return <Navigate to={loginURL()} replace />;
  }

  if (staff && user.role !== "librarian")
    return <Navigate to="/library" replace />;
  return children;
}

function NotFoundPage() {
  return (
    <main className="app">
      <h1>404</h1>
      <p>Страница не найдена.</p>
      <Link to="/books">Вернуться в каталог</Link>
    </main>
  );
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/register" element={<LoginPage register />} />
        <Route path="/library" element={<LibraryPage />} />
        <Route path="/" element={<Navigate to="/books" replace />} />

        <Route path="/books" element={<BooksPage />} />

        <Route
          path="/books/new"
          element={
            <RequireAuth staff>
              <AddBookPage />
            </RequireAuth>
          }
        />

        <Route
          path="/books/:bookId/edit"
          element={
            <RequireAuth staff>
              <EditBookPage />
            </RequireAuth>
          }
        />

        <Route path="/books/:bookId" element={<BookDetailsPage />} />

        <Route
          path="/wishlist"
          element={
            <RequireAuth>
              <WishlistPage />
            </RequireAuth>
          }
        />

        <Route path="/login" element={<LoginPage />} />
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
