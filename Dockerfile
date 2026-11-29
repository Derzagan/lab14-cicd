FROM python:3.12-slim

# Метаданные сборки передаются из пайплайна (--build-arg)
ARG GIT_SHA=local
ARG APP_VERSION=dev
ENV GIT_SHA=${GIT_SHA} \
    APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

LABEL org.opencontainers.image.source="https://github.com/Derzagan/lab14-cicd" \
      org.opencontainers.image.description="Lab 14 CI/CD demo app"

WORKDIR /app

# Сначала зависимости — этот слой кэшируется, пока requirements.txt не меняется
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Запуск от непривилегированного пользователя
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app.main:app"]
