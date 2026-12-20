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
