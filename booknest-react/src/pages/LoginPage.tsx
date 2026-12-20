
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

export default function LoginPage() {
  const { user, loginAsDemo, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogin() {
    loginAsDemo();
    navigate("/books");
  }

  function handleLogout() {
    logout();
  }

  return (
    <main className="app">
      <h1>Вход в BookNest</h1>

      {user ? (
        <>
          <p>Вы вошли как: {user.name}</p>
          <button type="button" onClick={handleLogout}>
            Выйти
          </button>
        </>
      ) : (
        <>
          <p>Войдите в демонстрационный аккаунт.</p>
          <button type="button" onClick={handleLogin}>
            Войти как демо-пользователь
          </button>
        </>
      )}

      <p>
        <Link to="/books">Вернуться в каталог</Link>
      </p>
    </main>
  );
}
