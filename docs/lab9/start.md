# BookNest · ЛР 9

## Запуск
В этом рабочем каталоге уже есть отдельная БД lab9. Для новой установки используйте Python 3.13, PostgreSQL 17 и Node.js 24. Из backend создайте окружение, установите зависимости и заполните .env на основе .env.example. Сгенерируйте собственный SECRET_KEY минимум 32 случайных байта. Адрес БД задаётся как DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:PORT/DBNAME. Для локального HTTP укажите COOKIE_SECURE=false. В подготовленном окружении .env.lab9 имеет приоритет над .env, переменные процесса имеют приоритет над обоими файлами.

    py -3.13 -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\alembic upgrade head

Только для новой базы выполните psql -X -v ON_ERROR_STOP=1 -f ../db/seed.sql с параметрами подключения к той же БД. Старые тестовые пользователи не имеют паролей и неактивны.

    .\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8829

Во втором терминале из booknest-react выполните npm.cmd ci и npm.cmd run dev -- --host 127.0.0.1 --port 5179 --strictPort. Откройте http://127.0.0.1:5179/register. Страница /library работает с PostgreSQL. Предыдущий каталог Open Library и локальные формы сохранены отдельно. Не отправляйте ключи или пароли в чат.

## Проверка
Зарегистрируйте два разных адреса. Для второго из backend выполните команду, заменив адрес своим:

    .\.venv\Scripts\python manage_role.py staff@example.org librarian

Войдите заново. Для возврата обычной роли замените librarian на member. В Chrome проверьте выдачу и возврат читателем. У библиотекаря видны все выдачи и кнопки изменения каталога. В Swagger http://127.0.0.1:8829/docs через Authorize введите почту в username. POST /loans принимает только book_id, пользователь определяется сервером. Возврат через PATCH /loans/{id} без тела. Оба пути также работают под /api/v1. Для браузера токен обновляется через HttpOnly cookie, для API refresh_token передаётся в JSON. Отправка формы входа ограничена пятью попытками за пять минут на IP.

Для автопроверок задайте LAB9_TEST=yes и DATABASE_URL отдельной новой БД с префиксом lab9test. Выполните upgrade head и seed один раз. Запустите в том же окружении Uvicorn на 8830 и check_auth.py. Тест создаёт пользователей и выдачи, поэтому для каждого запуска нужна новая тестовая БД. Скрипты check_api.py, check_race.py и check_swagger.py относятся к предыдущим веткам без JWT. Подробности в ../docs/security-review.md.

## Развёртывание
На хосте с доменным именем установите BOOKNEST_HOST и COOKIE_SECURE=true, соберите клиент с пустым VITE_API_URL (один origin). Запускайте Caddy из корня проекта. Сервер на 8829 слушает только loopback. TLS на внешнем сервере не проверялся. Для нескольких процессов нужен общий лимитер. Локальная конфигурация рассчитана на один процесс.
