FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install -r /app/backend/requirements.txt

COPY backend /app/backend
COPY frontend /app/frontend

WORKDIR /app/backend

ENV FLASK_APP=app:app \
    PYTHONPATH=/app/backend

EXPOSE 5000

# Render/Railway inject PORT; default 5000 for local Docker.
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${PORT:-5000} -w 2 --timeout 120 app:app"]
