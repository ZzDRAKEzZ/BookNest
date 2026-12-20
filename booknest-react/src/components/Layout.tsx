import { NavLink, Outlet } from "react-router-dom";
import Header from "./Header";
import { useAuth } from "../contexts/AuthContext";

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <>
      <Header />

      <nav className="main-nav" aria-label="Главная навигация">
        <NavLink to="/books">Каталог</NavLink>
        <NavLink to="/wishlist">Избранное</NavLink>
        <NavLink to="/books/new">Добавить книгу</NavLink>
        <NavLink to="/login">
          {user ? "Аккаунт" : "Войти"}
        </NavLink>

        {user && (
          <button type="button" onClick={logout}>
            Выйти
          </button>
        )}
      </nav>

      <Outlet />

      <footer className="footer">
        <p>© 2026 BookNest. Каталог книг.</p>
      </footer>
    </>
  );
}