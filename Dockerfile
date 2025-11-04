# Используем bookworm, чтобы wkhtmltopdf был в репах
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Системные зависимости: Postgres, wkhtmltopdf, шрифты
RUN apt-get update && apt-get install -y \
    build-essential libpq-dev \
    wkhtmltopdf fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Сначала зависимости — лучшее кеширование слоёв
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Потом прикладываем код
COPY . /app

# Сбор статики (если настроена)
RUN python manage.py collectstatic --noinput || true

CMD ["gunicorn", "dept.wsgi:application", "-b", "0.0.0.0:8000", "--workers", "3"]
