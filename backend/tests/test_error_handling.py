from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import register_error_handlers


def make_client() -> TestClient:
    """A tiny separate app, so we never add crashing routes to the real one."""
    test_app = FastAPI()
    register_error_handlers(test_app)

    @test_app.get("/boom")
    def boom():
        raise RuntimeError("secret internal detail")

    @test_app.get("/items/{number}")
    def item(number: int):
        return {"number": number}

    return TestClient(test_app, raise_server_exceptions=False)


client = make_client()


def test_unexpected_error_uses_shared_shape_and_hides_details():
    response = client.get("/boom")
    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == "internal_error"
    assert "secret internal detail" not in response.text


def test_validation_error_lists_details():
    response = client.get("/items/abc")
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["details"][0]["loc"] == ["path", "number"]


def test_wrong_method_uses_shared_shape():
    response = client.post("/items/1")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "http_error"


def test_unknown_route_uses_shared_shape():
    response = client.get("/nothing-here")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "http_error"