FROM python:3.13-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY ./backend/requirements.txt /requirements.txt
RUN pip3 install --no-cache-dir --upgrade -r /requirements.txt

COPY ./backend/src /src
# Alembic migrations run at startup (see src/config/migrations.py), so the
# migration environment must sit next to the source tree in the image.
COPY ./backend/alembic.ini /alembic.ini
COPY ./backend/alembic /alembic

EXPOSE 8000

# start-period covers the migrations that run before the server answers.
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -fs http://localhost:8000/api/health-check | grep -q '"healthy":true' || exit 1

CMD ["fastapi", "run", "/src/main.py", "--port", "8000"]
