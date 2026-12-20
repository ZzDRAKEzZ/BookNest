# BookNest v1
GET /health → 200 {"status":"ok"}. Префикс ресурсов /api/v1.
Для books и authors GET списка → 200 {items,total,page,size}, POST → 201 с объектом, GET и PATCH /{id} → 200 с объектом, DELETE /{id} → 204 без тела. GET /authors/{id}/books → страница книг автора.
page от 1, size 1–100 (10), q ищет подстроку имени или названия без учёта регистра. sort по id, имени name для авторов, title или year для книг, минус означает убывание. Книги поддерживают genre и available_only. total до разбивки.
Автор {"name":"Stanislaw Lem","bio":"Writer"}. Книга {"title":"Solaris","author_id":1,"genre":"Sci-Fi","year":1961,"isbn":"9780156837505","available":true}. Сервер добавляет id. ISBN уникален, 10 или 13 знаков без разделителей. PATCH требует хотя бы одно поле, null запрещён.
404 — отсутствует ресурс или автор книги. 409 — ISBN занят или у автора остались книги. 422 — нарушение схемы. Точные ограничения и примеры в backend/openapi.json. Хранение до перезапуска одного процесса.
