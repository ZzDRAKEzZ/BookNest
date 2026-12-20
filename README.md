# BookNest · ЛР 11

## Запуск в Docker

Нужны Docker Engine с Compose v2 или Docker Desktop в режиме Linux containers. Из корня BookNest скопируйте .env.example в .env, задайте два независимых случайных значения для POSTGRES_PASSWORD и SECRET_KEY (не менее 32 символов). Локальная сборка не требует установки Node, Python или PostgreSQL на хост. В Bash с OpenSSL на новой копии можно создать .env и запустить стек двумя командами:

```bash
( set -C; umask 077; sed -e "s/^SECRET_KEY=$/SECRET_KEY=$(openssl rand -hex 48)/" -e "s/^POSTGRES_PASSWORD=$/POSTGRES_PASSWORD=$(openssl rand -hex 24)/" .env.example > .env )
docker compose up -d --build
```

На Windows с установленным Docker Desktop можно создать .env в редакторе и выполнить docker compose up -d --build в PowerShell. При использовании Docker Engine в Ubuntu WSL выполняйте команды в терминале Ubuntu с доступом к Docker. Проверка готовности — docker compose ps. Откройте http://127.0.0.1:8111/books/42 после перехода всех сервисов в healthy.

| Переменная | Назначение |
|---|---|
| POSTGRES_DB, POSTGRES_USER | Имя БД и пользователь при инициализации тома |
| POSTGRES_PASSWORD | Пароль PostgreSQL. Не менять для уже созданного тома без смены пароля в самой БД |
| SECRET_KEY | Секрет подписи JWT, от 32 символов |
| API_PORT | Внутренний порт API, общий для Uvicorn и Nginx |
| WEB_BIND, WEB_PORT | Адрес и единственный опубликованный порт, по умолчанию 127.0.0.1 и 8111 |
| ACCESS_SECONDS | Срок access JWT в секундах, 1–1800 |
| COOKIE_SECURE | false для локального HTTP, true за HTTPS |
| CORS_ORIGINS | JSON-массив разрешённых origin, по умолчанию [] для одного источника |
| SEED_DEMO | true для автоматической загрузки каталога в новую БД, включая издание 42 |

Внутри сети Compose PostgreSQL доступен как db:5432, API слушает все интерфейсы контейнера и доступен как api на API_PORT. Ни один из этих портов не публикуется на хосте. Контейнер API запускает Alembic перед Uvicorn. Сервис web использует встроенный DNS Docker и раздаёт собранные файлы React через Nginx. Переменные из следующих разделов нужны только для запуска без контейнеров.

### Проверка
Выполните docker compose images и docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt"'. Для выдачи зарегистрируйтесь через /register. Для управления каталогом зарегистрируйте второй адрес, выполните docker compose exec api python manage_role.py staff@example.org librarian со своим адресом и войдите повторно.

Для проверки сохранности создайте запись, выполните docker compose down и docker compose up -d. Войдите снова и проверьте запись. Данные находятся в именованном томе pgdata. Команда docker compose down -v удаляет том и записи без восстановления. Используйте её только для отдельной одноразовой демонстрации. Не меняйте имя проекта между остановкой и запуском.

### Проверки Pull Request
.github/workflows/ci.yml запускает Oxlint, Vitest, сборку Vite, Ruff, pytest с отдельным PostgreSQL, сборку Compose, проверку /books/42 и API, а также размера web. Журналы локального запуска — docs/lab11.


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

## Проверка полного пути с видеозаписью

Выполняйте только в отдельном клоне с одноразовой базой, имя которой заканчивается на _demo или clone, и отдельным пустым каталогом для записи. Скрипт сохраняет тестовые записи. Не запускайте его на рабочих данных. В этой копии задайте свободные API_PORT и DEV_PORT до init_local.py, затем выполните шаги установки, миграции и seed выше. Браузер — установленный Google Chrome. Запустите только Vite через npm.cmd run dev. Из backend в другом окне:

    .\.venv\Scripts\python -m pip install playwright==1.66.1
    .\.venv\Scripts\python -m playwright install ffmpeg
    $env:ACCESS_SECONDS = '5'
    $env:DEMO_OUTPUT = Join-Path $env:TEMP ('BookNest-' + [guid]::NewGuid())
    .\.venv\Scripts\python e2e.py

Тест сам запускает API на порту из файлов окружения. Клиент Vite должен работать на DEV_HOST и DEV_PORT из .env.local. Не задавайте DATABASE_URL вручную при запуске e2e. Тест регистрирует служебный аккаунт и назначает ему роль библиотекаря штатной командой, регистрирует читателя в Chrome, меняет роли через выход и вход, выполняет операции, дожидается истечения токена, очищает cookie тестового браузера, проверяет редирект и останавливает собственный сервер. В DEMO_OUTPUT остаются scenario.webm, снимки, api.log и network.json. После проверки закройте окно терминала с коротким TTL.

[Материалы для PR](docs/lab10/PR.md) · [Запись](docs/lab10/scenario.webm)

## ЛР 12 · Развёртывание

[Временный стенд HTTPS](https://hobby-villa-syndication-deadline.trycloudflare.com/books/42) работает, пока запущен Quick Tunnel в WSL. [Порядок запуска на VPS, обновления и восстановления](docs/deployment.md). Тестовые пользователи reader.lab12@example.org (member) и librarian.lab12@example.org (librarian). Пароли выдаются проверяющему лично из серверного .env. Используйте для проверки ролей локальный стенд или доверенный VPS.
