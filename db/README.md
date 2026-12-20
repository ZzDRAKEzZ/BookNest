# BookNest · PostgreSQL 17
```mermaid
erDiagram
    authors ||--o{ books : writes
    books ||--|{ book_genres : classified
    genres ||--o{ book_genres : groups
    users ||--o| profiles : has
    users ||--o{ loans : borrows
    books ||--o{ loans : history
```

В authors хранятся имя и биография, в books — издание, ISBN и фонд. genres — справочник. Составной PK book_genres исключает повтор жанра, position задаёт порядок, первый жанр возвращается в API v1. users хранит почту, profiles — отображаемое имя, PK профиля одновременно является FK на пользователя. loans содержит даты выдачи, срока и возврата. Нормализация до 3НФ устраняет копии имён и вычисляемых остатков. Доступность определяется по фонду и числу незакрытых выдач.

CASCADE удаляет зависимый профиль и связи удалённой книги. RESTRICT сохраняет историю выдач при удалении читателя или книги, исключает потерю автора книги и используемого жанра.

## Часть A
В новой пустой БД с заданными PGHOST, PGPORT, PGUSER, PGDATABASE из db запустите по порядку:

    psql -X -v ON_ERROR_STOP=1 -f schema.sql
    psql -X -v ON_ERROR_STOP=1 -f seed.sql
    psql -X -v ON_ERROR_STOP=1 -f queries.sql
    psql -X -f invalid.sql
    psql -X -v ON_ERROR_STOP=1 -f plans.sql
    psql -X -v ON_ERROR_STOP=1 -f indexes.sql

invalid.sql ожидает три ошибки. Для планов временно добавляются 30 000 книг и выдач с последующим ROLLBACK. Первый индекс покрывает выборку по автору в порядке года и id, второй хранит только незакрытые выдачи по сроку. Время зависит от машины и кеша. Сравните узлы планов в evidence/plans.txt.

## Часть B
Из backend выполните команды ниже в PowerShell. Создайте отдельную пустую PostgreSQL БД. Задайте DATABASE_URL в локальном backend/.env в формате postgresql+psycopg://USER:PASSWORD@HOST:PORT/DBNAME (спецсимволы кодируются как в URL). Для psql укажите те же PGUSER, PGDATABASE, PGHOST, PGPORT. Не коммитьте .env.

    py -3.13 -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\alembic upgrade head
    psql -X -v ON_ERROR_STOP=1 -f ../db/seed.sql
    .\.venv\Scripts\alembic downgrade -1
    .\.venv\Scripts\alembic upgrade head
    .\.venv\Scripts\alembic check
    .\.venv\Scripts\python -m uvicorn app.main:app --port 8819

В части B не запускайте schema.sql и indexes.sql вручную. Ревизия 001 создаёт таблицы, 002 — индексы. seed.sql предназначен только для новой БД без данных. Сравнение схем: выполните psql -X -A -f ../db/compare.sql для каждой базы. Выгрузки в evidence/lab8a.txt и lab8b.txt должны совпасть.

## Проверки
- В отдельном терминале из backend выполните .\.venv\Scripts\python check_loading.py на наполненной БД. В evidence/loading.txt есть SQL до и после. Контрольный пример лениво читает связи. В HTTP-обработчиках используются selectinload и отдельный COUNT. На 5 и 20 книгах получено по пять запросов.
- Для теста конкуренции на свежей тестовой копии с seed запустите сервер и выполните .\.venv\Scripts\python check_race.py http://127.0.0.1:8819/api/v1 21. Будет создана одна выдача. Для повторной демонстрации используйте другую свободную книгу. SELECT FOR UPDATE сериализует выдачи одной книги. После ожидания блокировки активные выдачи читаются отдельным SELECT в READ COMMITTED.
- Для check_api.py задайте в процессе DATABASE_URL на отдельную новую пустую базу, имя которой начинается на lab8test. Выполните upgrade head без seed и запустите .\.venv\Scripts\python check_api.py. Для каждого прогона нужна новая БД из-за счётчиков id. Не используйте рабочую БД.
- Контракт v1: available отражает наличие свободного экземпляра. Создание с false задаёт фонд 0. Изменение флага корректирует фонд относительно числа активных выдач. Книги с историей выдач защищены от удаления (409). Срок выдачи выбран равным 14 дням.
