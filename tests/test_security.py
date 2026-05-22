from fastapi.testclient import TestClient

from app.main import app


def test_admin_routes_require_authentication() -> None:
    client = TestClient(app)

    for path in ("/api/v1/users", "/api/v1/companies", "/api/v1/branches", "/api/v1/me"):
        response = client.get(path)
        assert response.status_code == 401


def test_auth_validation_rejects_short_password() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "teste@uppet.com", "password": "123"},
    )

    assert response.status_code == 422
