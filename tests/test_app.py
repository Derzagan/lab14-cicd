import pytest

from app.main import add, create_app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GIT_SHA", "test-sha")
    monkeypatch.setenv("APP_SECRET_KEY", "super-secret-value")
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_add():
    assert add(2, 3) == 5
    assert add(-1.5, 1.5) == 0


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok", "commit": "test-sha"}


def test_index_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Lab 14" in resp.get_data(as_text=True)


def test_info_does_not_leak_secret(client):
    resp = client.get("/api/info")
    data = resp.get_json()
    assert data["secret_configured"] is True
    assert "super-secret-value" not in resp.get_data(as_text=True)


def test_sum_ok(client):
    resp = client.get("/api/sum?a=2&b=40")
    assert resp.status_code == 200
    assert resp.get_json() == {"result": 42.0}


def test_sum_bad_input(client):
    resp = client.get("/api/sum?a=x")
    assert resp.status_code == 400
