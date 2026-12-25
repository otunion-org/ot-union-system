from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.main import app, engine


def test_health_ready_returns_success_when_database_is_reachable(monkeypatch):
    connection = MagicMock()
    context = MagicMock()
    context.__enter__.return_value = connection
    monkeypatch.setattr(engine, "connect", lambda: context)

    response = TestClient(app).get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}
    connection.execute.assert_called_once()


def test_health_ready_returns_503_when_database_is_unavailable(monkeypatch):
    def unavailable():
        raise OperationalError("SELECT 1", {}, Exception("database offline"))

    monkeypatch.setattr(engine, "connect", unavailable)

    response = TestClient(app).get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
