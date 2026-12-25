from importlib import import_module
from unittest.mock import patch


def complete_test_signup(client, credentials):
    email = credentials["email"]
    captured = {}

    def capture(recipient_email, otp):
        captured[recipient_email] = otp

    module = import_module(
        "backend.app.services.registration_service"
    )

    with patch.object(
        module,
        "send_verification_email",
        capture,
    ):
        response = client.post(
            "/api/v1/auth/signup/start",
            json={"email": email},
        )

        assert response.status_code == 200, response.text
        assert email in captured

        response = client.post(
            "/api/v1/auth/signup/verify",
            json={
                "email": email,
                "otp": captured[email],
            },
        )

        assert response.status_code == 200, response.text

        response = client.post(
            "/api/v1/auth/signup/complete",
            json={
                "email": email,
                "registration_token": response.json()["registration_token"],
                "full_name": credentials.get("username", "Test User"),
                "phone_number": "+919876543210",
                "password": credentials["password"],
            },
        )

        assert response.status_code == 201, response.text

        tokens = response.json()

        assert tokens["access_token"]
        assert tokens["refresh_token"]

        return tokens
