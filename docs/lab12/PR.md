## ЛР 12 · BookNest

[Открыть публичную карточку](https://hobby-villa-syndication-deadline.trycloudflare.com/books/42) · [Инструкция](https://github.com/ZzDRAKEzZ/BookNest/blob/lab-12/deploy/docs/deployment.md)

| Проверка | Результат |
|---|---|
| Публичный стенд WSL + Cloudflare Quick Tunnel | HTTP 301, HTTPS 200, каталог, поиск, обновление /books/42 |
| Локально на том же стенде | Регистрация 201, вход 200, создание книги 201, выдача 201, возврат 200 |
| Повторное развёртывание из локального Git | 2a24327 → 56e021c, пересборка, Alembic 003, три healthy |
| Два восстановления PostgreSQL | В обоих случаях совпали восемь таблиц |
| Lighthouse | Performance 88, Accessibility 94, Best Practices 96, SEO 45 |

Адрес временный. VPS, SSH, UFW, собственный домен, выпуск и продление Let's Encrypt и сценарий с паролями через публичный адрес остаются для проверки на сервере. Секреты и дампы не публикуются.

![Карточка](https://raw.githubusercontent.com/ZzDRAKEzZ/BookNest/lab-12/deploy/docs/lab12/01.png)

![Каталог](https://raw.githubusercontent.com/ZzDRAKEzZ/BookNest/lab-12/deploy/docs/lab12/03.png)

![Создание книги локально](https://raw.githubusercontent.com/ZzDRAKEzZ/BookNest/lab-12/deploy/docs/lab12/10.png)

![Выдача локально](https://raw.githubusercontent.com/ZzDRAKEzZ/BookNest/lab-12/deploy/docs/lab12/13.png)

![Возврат локально](https://raw.githubusercontent.com/ZzDRAKEzZ/BookNest/lab-12/deploy/docs/lab12/14.png)
