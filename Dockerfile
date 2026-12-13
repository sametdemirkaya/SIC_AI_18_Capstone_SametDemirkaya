# TRD §5: tek aşamalı, hafif imaj. Ham veri ve eğitim kodu imaja girmez (.dockerignore).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py .
COPY app/ app/
COPY web/ web/
# Faz 5: COPY artifacts/ artifacts/

# Render, dinlenecek portu $PORT değişkeniyle verir.
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
