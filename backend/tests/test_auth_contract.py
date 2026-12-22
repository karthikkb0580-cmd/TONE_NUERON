from backend.app.main import app


def test_authenticated_identity_route_exists():
    paths = app.openapi()["paths"]

    assert "/api/v1/auth/me" in paths
    assert "get" in paths["/api/v1/auth/me"]


def test_identity_requires_authentication(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code in {401, 403}


def test_invalid_token_rejected(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
