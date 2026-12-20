import type { ReactNode } from "react";
import { Routes, Route, Navigate, Link } from "react-router-dom";

import BooksPage from "./pages/BooksPage";
import AddBookPage from "./pages/AddBookPage";
import EditBookPage from "./pages/EditBookPage";
import BookDetailsPage from "./pages/BookDetailsPage";
import WishlistPage from "./pages/WishlistPage";
import LoginPage from "./pages/LoginPage";
import Layout from "./components/Layout";
import { useAuth } from "./contexts/AuthContext";

function ProtectedRoute({ children }: { children: ReactNode }) {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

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
        <Route
          path="/"
          element={<Navigate to="/books" replace />}
        />

        <Route
          path="/books"
          element={<BooksPage />}
        />

        <Route
          path="/books/new"
          element={<AddBookPage />}
        />

        <Route
          path="/books/:bookId/edit"
          element={<EditBookPage />}
        />

        <Route
          path="/books/:bookId"
          element={<BookDetailsPage />}
        />

        <Route
          path="/wishlist"
          element={
            <ProtectedRoute>
              <WishlistPage />
            </ProtectedRoute>
          }
        />

        <Route
          path="/login"
          element={<LoginPage />}
        />
      </Route>

      <Route
        path="*"
        element={<NotFoundPage />}
      />
    </Routes>
  );
}