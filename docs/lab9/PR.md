# ЛР 9 · JWT, роли и защита выдач в BookNest
Ветка lab-9/auth → lab-8b/orm

Регистрация, OAuth2 password flow, access/refresh, проверка активной записи и роли, выдача и возврат своих книг, защита изменений каталога, React-клиент и ограничение попыток входа.

В таблице ожидаемый и фактический HTTP-коды. Выдача № 1 принадлежит другому читателю. Для создания используется корректная форма.

| Операция | Гость | member | librarian |
|---|---|---|---|
| GET /api/v1/books | 200/200 | 200/200 | 200/200 |
| GET /auth/me | 401/401 | 200/200 | 200/200 |
| POST /api/v1/authors | 401/401 | 403/403 | 201/201 |
| POST /loans | 401/401 | 201/201 | 403/403 |
| GET /loans/1 | 401/401 | 404/404 | 200/200 |
| GET /loans | 401/401 | 200/200 свои | 200/200 все |

59 HTTP-проверок, сборка React, Oxlint, Ruff. В Chrome проверены обе роли, выдача и возврат, обновление страницы и редирект при отключении учётной записи. HTTPS подготовлен в Caddyfile, внешнего развёртывания не было.

[Аудит](https://github.com/ZzDRAKEzZ/BookNest/blob/lab-9/auth/docs/security-review.md) · [Результаты](https://github.com/ZzDRAKEzZ/BookNest/blob/lab-9/auth/docs/lab9/results.json)
