import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/useAuth";
import { api, destination } from "../api/client";
export default function LoginPage({
  register = false,
}: {
  register?: boolean;
}) {
  const { user, login, loading } = useAuth();
  const go = useNavigate();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const email = String(form.get("email")).trim(),
      password = String(form.get("password"));
    setBusy(true);
    setError("");
    try {
      if (register)
        await api("/auth/register", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
      await login(email, password);
      go(destination(location.search), { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка входа");
    } finally {
      setBusy(false);
    }
  }
  if (loading) return <p>Проверяем сеанс…</p>;
  if (user)
    return (
      <main className="account">
        <h1>Мой профиль</h1>
        <p>{user.email}</p>
        <p>{user.role === "member" ? "Читатель" : "Библиотекарь"}</p>
        <Link to="/library">К книгам</Link>
      </main>
    );
  return (
    <main className="account">
      <h1>{register ? "Регистрация" : "Вход в BookNest"}</h1>
      <form onSubmit={submit}>
        <label>
          Электронная почта
          <input name="email" type="email" autoComplete="email" required />
        </label>
        <label>
          Пароль
          <input
            name="password"
            type="password"
            autoComplete={register ? "new-password" : "current-password"}
            required
            minLength={register ? 8 : 1}
          />
        </label>
        {register && (
          <small>От 8 символов, с буквами и цифрами. Максимум 72 байта.</small>
        )}
        {error && <p role="alert">{error}</p>}
        <button disabled={busy}>
          {busy ? "Подождите…" : register ? "Создать аккаунт" : "Войти"}
        </button>
      </form>
      <Link to={(register ? "/login" : "/register") + location.search}>
        {register ? "Уже есть аккаунт? Войти" : "Зарегистрироваться"}
      </Link>
    </main>
  );
}
