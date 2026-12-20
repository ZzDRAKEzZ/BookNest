FROM python:3.13-alpine AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN grep -vE "^(pytest|ruff|httpx)==" requirements.txt > runtime.txt \
    && pip install --no-compile --no-cache-dir --disable-pip-version-check -r runtime.txt \
    && adduser -S -H -u 10001 booknest
COPY alembic.ini manage_role.py run.py container_start.py ./
COPY migrations/ migrations/
COPY app/ app/
USER booknest
CMD ["python","container_start.py"]
