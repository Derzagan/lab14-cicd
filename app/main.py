"""Простое веб-приложение для демонстрации CI/CD.

Эндпоинты:
    /           — HTML-страница с версией сборки
    /health     — проверка работоспособности (используется в Deploy и HEALTHCHECK)
    /api/info   — информация о сборке в JSON
    /api/sum    — пример бизнес-логики, покрытой юнит-тестами
"""

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

APP_NAME = "lab14-cicd"
STARTED_AT = datetime.now(timezone.utc)


def add(a: float, b: float) -> float:
    """Сложение двух чисел (бизнес-логика, которую проверяют тесты)."""
    return a + b


def build_info() -> dict:
    """Метаданные сборки. Значение секрета НИКОГДА не выводится — только факт его наличия."""
    return {
        "app": APP_NAME,
        "version": os.getenv("APP_VERSION", "dev"),
        "commit": os.getenv("GIT_SHA", "local"),
        "environment": os.getenv("APP_ENV", "development"),
        "secret_configured": bool(os.getenv("APP_SECRET_KEY")),
        "started_at": STARTED_AT.isoformat(timespec="seconds"),
    }


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        info = build_info()
        return (
            "<html><head><title>Lab 14 CI/CD</title></head>"
            "<body style='font-family:sans-serif;max-width:640px;margin:40px auto'>"
            "<h1>Lab 14: CI/CD pipeline</h1>"
            "<p>Приложение задеплоено автоматически через GitHub Actions:<br>"
            "Lint &amp; Test → Build &amp; Push → Deploy.</p>"
            f"<p><b>Version:</b> {info['version']}<br>"
            f"<b>Commit:</b> {info['commit']}<br>"
            f"<b>Environment:</b> {info['environment']}<br>"
            f"<b>Secret configured:</b> {info['secret_configured']}<br>"
            f"<b>Started at:</b> {info['started_at']}</p>"
            "</body></html>"
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok", commit=os.getenv("GIT_SHA", "local"))

    @app.get("/api/info")
    def info():
        return jsonify(build_info())

    @app.get("/api/sum")
    def api_sum():
        try:
            a = float(request.args["a"])
            b = float(request.args["b"])
        except (KeyError, ValueError):
            return jsonify(error="parameters 'a' and 'b' must be numbers"), 400
        return jsonify(result=add(a, b))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
