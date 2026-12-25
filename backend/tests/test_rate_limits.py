import uuid


def test_registration_rate_limit(client, monkeypatch):
    from importlib import import_module

    module = import_module(
        "backend.app.services.registration_service"
    )

    monkeypatch.setattr(
        module,
        "send_verification_email",
        lambda *args, **kwargs: None,
    )

    unique_id = uuid.uuid4().hex[:12]

    for attempt in range(3):
        response = client.post(
            "/api/v1/auth/signup/start",
            json={
                "email": f"user{attempt}_{unique_id}@example.com"
            },
        )

        assert response.status_code == 200, response.text

    response = client.post(
        "/api/v1/auth/signup/start",
        json={
            "email": f"blocked_{unique_id}@example.com"
        },
    )

    assert response.status_code == 429


def test_login_rate_limit(client):

    email = f"security_{uuid.uuid4().hex}@example.com"

    for attempt in range(5):

        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 429