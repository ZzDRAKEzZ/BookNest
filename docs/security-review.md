# BookNest · Проверка безопасности ЛР 9

Проверены локальный FastAPI, React и тестовый PostgreSQL. Проверки HTTP — [результаты](lab9/results.json), [Git](lab9/git.txt), [формат bcrypt](lab9/users.txt).

| № | Пункт | Статус | Код | Результат | Коммит |
|---|---|---|---|---|---|
| 1 | Хеширование | Проверено | [backend/app/core/security.py:22](../backend/app/core/security.py#L22) | Passlib bcrypt, cost 12. Ограничение 72 байта проверяется до хеширования. | b2e7a48 |
| 2 | Секреты | Проверено | [backend/.gitignore:4](../backend/.gitignore#L4) | Файлы окружения исключены. В истории проверенных путей 0 коммитов. Пример содержит пустые значения. | d9b7172 |
| 3 | Время жизни | Проверено | [backend/app/core/security.py:37](../backend/app/core/security.py#L37) | Access 20 минут, refresh 7 дней. Сервер проверяет exp и назначение. | b2e7a48 |
| 4 | Содержимое JWT | Проверено | [backend/app/core/security.py:26](../backend/app/core/security.py#L26) | Только sub, role, exp, iat, type. Содержимое читаемо без ключа, поэтому в нём нет паролей и почты. | b2e7a48 |
| 5 | Публичные ответы | Проверено | [backend/app/schemas/auth.py:28](../backend/app/schemas/auth.py#L28) | UserRead содержит id, email и роль. Все обработчики API указывают response_model, для 204 это None. | b2e7a48 |
| 6 | Владение | Проверено | [backend/app/core/access.py:30](../backend/app/core/access.py#L30) | Чужая выдача при GET и PATCH даёт 404. При создании владелец определяется по сеансу. | b2e7a48 |
| 7 | Проверка роли | Проверено | [backend/app/routers/books.py:47](../backend/app/routers/books.py#L47) | Для шести изменений книг и авторов проверена пара 401/403. Роль перечитывается из БД. | b2e7a48 |
| 8 | Вывод текста | Проверено | [booknest-react/src/pages/LibraryPage.tsx:188](../booknest-react/src/pages/LibraryPage.tsx#L188) | Книги отображаются текстовыми выражениями React. В src отсутствует dangerouslySetInnerHTML. | 74b6681 |
| 9 | Параметры SQL | Проверено | [backend/app/repositories/accounts.py:8](../backend/app/repositories/accounts.py#L8) | SQLAlchemy использует параметры. Сортировка каталога ограничена Literal. | b2e7a48 |
| 10 | CORS | Проверено | [backend/app/core/web.py:6](../backend/app/core/web.py#L6) | Явно разрешены два локальных origin. OPTIONS с другим портом вернул 400, с разрешённым — 200. | b2e7a48 |
| 11 | Одинаковая ошибка | Проверено | [backend/app/services/auth.py:31](../backend/app/services/auth.py#L31) | Одинаковые 401 и detail для неверного пароля и неизвестной почты. Используется запасной хеш. | b2e7a48 |
| 12 | Серверная валидация | Проверено | [backend/app/schemas/auth.py:5](../backend/app/schemas/auth.py#L5) | Проверяются буквы, цифры и длина. Нельзя передать роль через регистрацию. | b2e7a48 |
| 13 | Ошибки | Проверено | [backend/app/core/web.py:9](../backend/app/core/web.py#L9) | Валидация не отражает поле input. Отладочный режим отключён. Текст исключений БД не передаётся клиенту. | b2e7a48 |
| 14 | HTTPS | Конфигурация | [Caddyfile:1](../Caddyfile#L1) | В конфигурации Caddy задан TLS и HSTS. Локальная проверка по HTTP, сертификат и внешний домен не проверялись. | a3b60d3 |
| 15 | Частота входа | Проверено | [backend/app/routers/auth.py:26](../backend/app/routers/auth.py#L26) | Пять обращений с IP за 300 секунд, далее 429. Лимит действует в одном процессе, перезапуск обнуляет счётчик. | b2e7a48 |

## Сеанс браузера
Access хранится в памяти. Refresh для browser=true хранится только в HttpOnly cookie с SameSite=Strict и путём /auth. Это ограничивает чтение refresh через JavaScript. Secure отключён только в локальном файле для HTTP. Выход удаляет cookie и access из памяти. Уже выданные токены не отзываются серверным списком. Неактивная запись или смена роли блокируют их дальнейшее использование.

Сверка рекомендаций: [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).
