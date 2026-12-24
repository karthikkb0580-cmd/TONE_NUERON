import uuid

import pytest
from sqlalchemy import select

from backend.app.models.user import User
from backend.app.models.user_profile import UserProfile
from backend.app.services import registration_service


PREFIX = "/api/v1/auth/signup"


@pytest.fixture
def signup_email():
    return f"signup-{uuid.uuid4().hex}@example.com"


@pytest.fixture
def captured_codes(monkeypatch):
    codes = {}

    def capture(recipient_email, otp):
        codes[recipient_email] = otp

    monkeypatch.setattr(
        registration_service,
        "send_verification_email",
        capture,
    )

    return codes


def request_grant(client, email, codes):
    response = client.post(
        f"{PREFIX}/start",
        json={"email": email},
    )

    assert response.status_code == 200, response.text
    assert email in codes

    response = client.post(
        f"{PREFIX}/verify",
        json={
            "email": email,
            "otp": codes[email],
        },
    )

    assert response.status_code == 200, response.text

    return response.json()["registration_token"]


def profile_payload(email, token):
    return {
        "email": email,
        "registration_token": token,
        "full_name": "Test User",
        "phone_number": "+919876543210",
        "password": "TestPassword123!",
    }


def test_email_first_registration(
    client,
    db_session,
    signup_email,
    captured_codes,
):
    token = request_grant(
        client,
        signup_email,
        captured_codes,
    )

    assert db_session.scalar(
        select(User).where(User.email == signup_email)
    ) is None

    response = client.post(
        f"{PREFIX}/complete",
        json=profile_payload(signup_email, token),
    )

    assert response.status_code == 201, response.text

    tokens = response.json()

    assert tokens["access_token"]
    assert tokens["refresh_token"]

    user = db_session.scalar(
        select(User).where(User.email == signup_email)
    )

    assert user is not None
    assert user.is_verified
    assert user.is_active

    profile = db_session.get(UserProfile, user.id)

    assert profile.display_name == "Test User"
    assert profile.phone_number == "+919876543210"

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 200, response.text


def test_signup_without_verification(
    client,
    signup_email,
):
    response = client.post(
        f"{PREFIX}/complete",
        json=profile_payload(signup_email, "x" * 43),
    )

    assert response.status_code == 400


def test_incorrect_signup_otp(
    client,
    signup_email,
    captured_codes,
):
    response = client.post(
        f"{PREFIX}/start",
        json={"email": signup_email},
    )

    assert response.status_code == 200, response.text

    code = captured_codes[signup_email]
    wrong = ("1" if code[0] == "0" else "0") + code[1:]

    response = client.post(
        f"{PREFIX}/verify",
        json={
            "email": signup_email,
            "otp": wrong,
        },
    )

    assert response.status_code == 400


def test_signup_grant_email_isolation(
    client,
    signup_email,
    captured_codes,
):
    token = request_grant(
        client,
        signup_email,
        captured_codes,
    )

    response = client.post(
        f"{PREFIX}/complete",
        json=profile_payload(
            "different@example.com",
            token,
        ),
    )

    assert response.status_code == 400

    response = client.post(
        f"{PREFIX}/complete",
        json=profile_payload(signup_email, token),
    )

    assert response.status_code == 201, response.text


def test_signup_grant_replay(
    client,
    signup_email,
    captured_codes,
):
    token = request_grant(
        client,
        signup_email,
        captured_codes,
    )

    payload = profile_payload(signup_email, token)

    response = client.post(
        f"{PREFIX}/complete",
        json=payload,
    )

    assert response.status_code == 201, response.text

    response = client.post(
        f"{PREFIX}/complete",
        json=payload,
    )

    assert response.status_code == 400


def test_signup_invalid_phone(
    client,
    signup_email,
):
    payload = profile_payload(signup_email, "x" * 43)
    payload["phone_number"] = "123"

    response = client.post(
        f"{PREFIX}/complete",
        json=payload,
    )

    assert response.status_code == 422


def test_signup_otp_replay(
    client,
    signup_email,
    captured_codes,
):
    request_grant(
        client,
        signup_email,
        captured_codes,
    )

    response = client.post(
        f"{PREFIX}/verify",
        json={
            "email": signup_email,
            "otp": captured_codes[signup_email],
        },
    )

    assert response.status_code == 400
