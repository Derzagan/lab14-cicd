# Lab 14 — CI/CD для облачного приложения

![CI/CD](https://github.com/Derzagan/lab14-cicd/actions/workflows/main.yml/badge.svg)

Flask-приложение, которое при каждом пуше в `main` автоматически тестируется,
собирается в Docker-образ, публикуется в GHCR и разворачивается на сервере.

## Пайплайн (`.github/workflows/main.yml`)

| Job | Где выполняется | Что делает |
|-----|-----------------|------------|
| **Lint & Test** | `ubuntu-latest` | `ruff check`, `ruff format --check`, `pytest` |
| **Build & Push** | `ubuntu-latest` | `docker build` → `ghcr.io/derzagan/lab14-cicd:<sha>` и `:latest` |
| **Deploy** | self-hosted runner | `docker pull` → `docker compose up -d` по манифесту `deploy/docker-compose.yml` → smoke-тест `/health` |

Build и Deploy не запускаются для pull request — только для пуша в `main`.

## Секреты

| Секрет | Где хранится | Для чего |
|--------|--------------|----------|
| `GITHUB_TOKEN` | создаётся GitHub автоматически на каждый запуск | вход в GHCR (push в Build, pull в Deploy) |
| `APP_SECRET_KEY` | Settings → Environments → `production` | передаётся в контейнер как переменная окружения |

В коде и в манифесте нет ни одного пароля или токена.

## Локальный запуск

```bash
pip install -r requirements-dev.txt
pytest
docker build -t lab14 .
docker run -p 8080:8000 -e APP_SECRET_KEY=dev lab14
```
