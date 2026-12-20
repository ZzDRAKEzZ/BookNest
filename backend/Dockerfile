FROM python:3.13-slim AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt \
    && useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin booknest
COPY alembic.ini manage_role.py run.py container_start.py ./
COPY migrations/ migrations/
COPY app/ app/
USER booknest
CMD ["python","container_start.py"]
