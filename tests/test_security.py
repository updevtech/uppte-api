from fastapi.testclient import TestClient

from app.main import app


def test_admin_routes_require_authentication() -> None:
    client = TestClient(app)

    protected_paths = (
        "/api/v1/users",
        "/api/v1/companies",
        "/api/v1/branches",
        "/api/v1/me",
        "/api/v1/customers",
        "/api/v1/pets",
        "/api/v1/products",
        "/api/v1/services",
        "/api/v1/professionals",
        "/api/v1/appointments",
        "/api/v1/appointments/availability",
        "/api/v1/appointments/blocks",
        "/api/v1/orders",
        "/api/v1/recurrences",
        "/api/v1/finance",
    )

    for path in protected_paths:
        response = client.get(path)
        assert response.status_code == 401


def test_auth_validation_rejects_short_password() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "teste@uppet.com", "password": "123"},
    )

    assert response.status_code == 422
