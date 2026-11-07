from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_health_returns_expected_body():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "MIZAN",
        "version": "0.1.0",
        "database": "ok",
    }


def test_unknown_route_uses_error_shape():
    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "http_error"


def test_cors_allows_frontend_origin():
    response = client.get("/api/v1/health", headers={"Origin": "http://localhost:5180"})
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5180"


def test_cors_rejects_other_origin():
    response = client.get("/api/v1/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in response.headers