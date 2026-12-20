# ЛР 10 · Интеграция BookNest и проверка полного сценария
Ветка lab-10/integration → lab-9/auth

React использует относительные URL и Vite proxy. Каталог, авторы, жанры, карточки, изменения и выдачи работают через FastAPI и PostgreSQL. Обработка ошибок включает code, message, details, request_id. При 401 клиент один раз обновляет сеанс, затем при отказе сохраняет локальный путь.

| Проверка | Результат |
|---|---|
| pytest -q | 12 passed, 1 warning |
| vitest run | 5 passed |
| npm run build, npm run lint, Ruff | Успешно |
| Playwright, Chrome | Читатель зарегистрирован. Библиотекарь создал и изменил книгу. Читатель взял, вернул и вышел. |
| Истечение JWT | POST /loans 401 → POST /auth/refresh 200 → POST /loans 201 |
| Недействительный refresh | Переход на /login и восстановление /library после входа |
| Недоступный API | Сообщение, повтор запроса и восстановление каталога |
| Корреляция | X-Request-ID ответа 404 совпал с request_id журнальной записи |

Проверено в отдельном локальном клоне с новыми .venv, node_modules, базами и портами. Starlette предупреждает об устаревшем псевдониме AnyIO в TestClient. На результат тестов это не повлияло.

[Видео](scenario.webm) · [pytest](pytest.txt) · [Vitest](vitest.txt) · [Сборка](build.txt) · [Журнал HTTP без токенов](network.json) · [Сопоставление ID](trace.txt)
