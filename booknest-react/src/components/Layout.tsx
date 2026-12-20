import { NavLink, Outlet } from "react-router-dom";
import { useState } from "react";
import Header from "./Header";
import { useAuth } from "../contexts/useAuth";

export default function Layout() {
  const [problem, setProblem] = useState("");
  const { user, logout } = useAuth();

  return (
    <>
      <Header />

      <nav className="main-nav" aria-label="Главная навигация">
        <NavLink to="/books">Каталог</NavLink>
        <NavLink to="/wishlist">Избранное</NavLink>
        <NavLink to="/library">Библиотека</NavLink>
        {user?.role === "librarian" && (
          <NavLink to="/books/new">Добавить книгу</NavLink>
        )}
        <NavLink to="/login">{user ? "Аккаунт" : "Войти"}</NavLink>

        {user && (
          <button
            type="button"
            onClick={() => logout().catch((e) => setProblem(e.message))}
          >
            Выйти
          </button>
        )}
      </nav>

      {problem && <p role="alert">{problem}</p>}
      <Outlet />

      <footer className="footer">
        <p>© 2026 BookNest · Электронная библиотека</p>
      </footer>
    </>
  );
}

