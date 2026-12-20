# BookNest · ЛР 10

## Стек
Python 3.13, FastAPI, SQLAlchemy, Alembic, PostgreSQL 17, Node.js 24, React, TypeScript, Vite. Проверки: pytest, Vitest, Testing Library, Playwright.

## Схема БД
```mermaid
erDiagram
 authors ||--o{ books : writes
 books ||--|{ book_genres : assigned
 genres ||--o{ book_genres : groups
 users ||--o| profiles : has
 users ||--o{ loans : borrows
 books ||--o{ loans : history
```
ISBN уникален. Первичный ключ book_genres составной. Миграция 003 добавляет роль, активность и хеш пользователя. Справочный DDL в db относится к части 8А. Для запуска используйте только миграции.

## Переменные окружения
Для PowerShell нужны py, node, npm.cmd и каталог PostgreSQL bin в PATH. Склонируйте ветку lab-10/integration, откройте корень. Подготовьте два новых имени БД. Задайте PGHOST, PGPORT, PGUSER и PGPASSWORD для локального PostgreSQL. Пользователю нужно право создавать базы. Пример для текущего окна:

    $env:PGHOST = Read-Host 'Хост PostgreSQL'
    $env:PGPORT = Read-Host 'Порт PostgreSQL'
    $env:PGUSER = Read-Host 'Пользователь PostgreSQL'
    $env:PGPASSWORD = [Net.NetworkCredential]::new('',(Read-Host 'Пароль' -AsSecureString)).Password
    $env:PGDATABASE = 'booknest10'
    createdb $env:PGDATABASE
    createdb ($env:PGDATABASE + '_test')

В backend/.env.example указаны DATABASE_URL, TEST_DATABASE_URL, SECRET_KEY, API_HOST, API_PORT, ACCESS_SECONDS, COOKIE_SECURE, CORS_ORIGINS (массив JSON). В booknest-react/.env.example — DEV_HOST, DEV_PORT, API_TARGET. Скрипт init_local.py создаёт локальные backend/.env.integration и booknest-react/.env.local из примеров и параметров PG, генерирует случайный ключ и согласует адрес прокси с API. Выполняется один раз. При занятых портах до запуска задайте API_PORT и DEV_PORT. Настройки процесса имеют приоритет над файлами. Не используйте унаследованный DATABASE_URL от другого проекта. В разработке запросы идут через один origin. Для HTTPS используйте COOKIE_SECURE=true, BOOKNEST_HOST и API_UPSTREAM для Caddy.

## Запуск сервера
Из корня, в том же терминале:

    cd backend
    py -3.13 -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\python init_local.py
    .\.venv\Scripts\alembic upgrade head
    psql -X -v ON_ERROR_STOP=1 -f ../db/seed.sql
    .\.venv\Scripts\python -c "import os,subprocess;from dotenv import dotenv_values;os.environ['DATABASE_URL']=dotenv_values('.env.integration')['TEST_DATABASE_URL'];subprocess.run([r'.venv\Scripts\alembic.exe','upgrade','head'],check=True)"
    .\.venv\Scripts\python run.py

Загрузите seed один раз только в новую рабочую БД. Тестовая база остаётся пустой. Пример команд для Windows. Не публикуйте локальные файлы окружения.

## Запуск клиента
Из корня во втором терминале:

    cd booknest-react
    npm.cmd ci
    npm.cmd run dev

Перейдите по адресу Local из Vite. /books — поиск и карточки, /library — управление и выдачи, /register — регистрация. Вход читателя выполняется сразу после регистрации. Для роли библиотекаря зарегистрируйте второй аккаунт и выполните из backend команду с его почтой, затем войдите повторно.

    .\.venv\Scripts\python manage_role.py staff@example.org librarian

Библиотекарь создаёт и редактирует книгу, читатель берёт её и возвращает. Операции с каталогом сохраняются в PostgreSQL. Избранное остаётся в браузере. Для демонстрации короткого JWT задайте ACCESS_SECONDS=5 в окружении сервера перед запуском. После ожидания откройте библиотеку. При отказе обновления параметр next сохраняет путь. Для проверки сбоя остановите только API, выполните поиск и после перезапуска нажмите «Повторить». По X-Request-ID ответа найдите строку request_id в журнале API.

## Запуск тестов
Из корня проекта в отдельном терминале:

    cd backend
    .\.venv\Scripts\python -m pytest -q
    .\.venv\Scripts\ruff check app tests
    cd ../booknest-react
    npm.cmd test
    npm.cmd run build
    npm.cmd run lint

Тесты pytest требуют свою мигрированную БД с суффиксом _test. Зависимость get_db подменяется сеансом с SAVEPOINT внутри откатываемой транзакции. Скрипты check_*.py и статические HTML в корне относятся к прошлым работам и не входят в запуск ЛР 10.
