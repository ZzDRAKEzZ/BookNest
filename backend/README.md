# BookNest API · ЛР 7
Python 3.13, один процесс. Из корня BookNest в PowerShell:

    cd backend
    py -3.13 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8717

[Swagger](http://127.0.0.1:8717/docs) · [health](http://127.0.0.1:8717/health) · [Контракт](../docs/api-design.md) · [Снимки](../docs/lab7)

В Swagger нажимайте Try it out и Execute. POST /api/v1/authors с примером, затем POST /api/v1/books с полученным author_id. Запишите id книги. Повторите POST (409), измените year на 1200 (422), прочитайте книгу по id (200), отправьте PATCH {"available":false} (200), DELETE (204), GET (404). После перезапуска данные очищаются.

Во втором терминале из backend:

    .\.venv\Scripts\ruff.exe check .
    .\.venv\Scripts\python.exe check_api.py

requests.json — последовательность [метод, путь относительно /api/v1 (кроме /health), ожидаемый код, необязательное тело]. Проверка запускает отдельный сервер и сверяет экспорт схемы. Обновление экспорта:

    .\.venv\Scripts\python.exe -c "from app.main import app;import json;json.dump(app.openapi(),open('openapi.json','w'),indent=2)"

Create задаёт обязательные поля при создании. Update допускает часть полей, exclude_unset сохраняет остальные. Read включает серверный id. Репозиторий также возвращает _revision, но response_model фильтрует его перед отправкой. Без фильтрации клиент увидел бы счётчик изменений.

### Повторная проверка Swagger

Для проверки в установленном Google Chrome из backend выполните

    .\.venv\Scripts\python.exe -m pip install playwright==1.66.1
    .\.venv\Scripts\python.exe check_swagger.py

Сценарий запускает отдельный Uvicorn на свободном локальном порту, выполняет восемь запросов через Swagger UI и обновляет PNG в docs/lab7. После проверок тестовый сервер останавливается. Для запуска API Playwright не требуется.
