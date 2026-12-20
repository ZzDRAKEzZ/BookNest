import { useTheme } from "../contexts/useTheme";

interface HeaderProps {
  wishlistCount?: number;
}

export default function Header({
  wishlistCount = 0,
}: HeaderProps) {
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="header">
      <div className="header__inner">
        <h1>BookNest</h1>
        <p>Найди следующую любимую книгу</p>

        <span>
          В списке желаемого: {wishlistCount}
        </span>

        <button type="button" onClick={toggleTheme}>
          {theme === "light" ? "Тёмная тема" : "Светлая тема"}
        </button>
      </div>
    </header>
  );
}