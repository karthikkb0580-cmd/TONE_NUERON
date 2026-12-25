import uuid
from importlib import import_module

from sqlalchemy import select

from backend.app.models.user import User
from backend.app.services.auth_service import hash_password


def test_legacy_registration_retired(client):
    response = client.post("/api/v1/auth/register", json={})

    assert response.status_code == 410


def test_incomplete_account_recovery(
    client,
    db_session,
    monkeypatch,
):
    email = f"{uuid.uuid4().hex}@example.com"
    old_password = "OldPassword123!"
    new_password = "NewPassword123!"

    user = User(
        id=uuid.uuid4(),
        email=email,
        username=f"user_{uuid.uuid4().hex}",
        password_hash=hash_password(old_password),
        is_verified=False,
        is_active=True,
    )

    db_session.add(user)
    db_session.commit()

    original_id = user.id

    captured = {}

    def capture_email(recipient_email, otp):
        captured["otp"] = otp

    module = import_module(
        "backend.app.services.registration_service"
    )

    monkeypatch.setattr(
        module,
        "send_verification_email",
        capture_email,
    )

    response = client.post(
        "/api/v1/auth/signup/start",
        json={"email": email},
    )

    assert response.status_code == 200

    response = client.post(
        "/api/v1/auth/signup/verify",
        json={
            "email": email,
            "otp": captured["otp"],
        },
    )

    assert response.status_code == 200

    response = client.post(
        "/api/v1/auth/signup/complete",
        json={
            "email": email,
            "registration_token": response.json()["registration_token"],
            "full_name": "Test User",
            "phone_number": "+919876543210",
            "password": new_password,
        },
    )

    assert response.status_code == 201

    db_session.expire_all()

    recovered = db_session.scalar(
        select(User).where(User.email == email)
    )

    assert recovered.id == original_id
    assert recovered.is_verified is True

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": new_password,
        },
    )

    assert response.status_code == 200

    tokens = response.json()

    assert tokens["access_token"]
    assert tokens["refresh_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == email


def test_verified_account_direct_login(
    client,
    db_session,
):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "ValidPassword123!"

    user = User(
        id=uuid.uuid4(),
        email=email,
        username=f"user_{uuid.uuid4().hex}",
        password_hash=hash_password(password),
        is_verified=True,
        is_active=True,
    )

    db_session.add(user)
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200

    tokens = response.json()

    assert tokens["access_token"]
    assert tokens["refresh_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 200

def test_repeated_login_requires_no_otp(
    client,
    db_session,
    monkeypatch,
):
    from backend.tests.signup_helper import complete_test_signup

    credentials = {
        "email": f"{uuid.uuid4().hex}@example.com",
        "password": "SecurePassword123!",
    }

    complete_test_signup(client, credentials)

    registration_module = import_module(
        "backend.app.services.registration_service"
    )

    otp_module = import_module(
        "backend.app.services.otp_service"
    )

    def unexpected_otp(*args, **kwargs):
        raise AssertionError(
            "Normal login must not send an OTP."
        )

    monkeypatch.setattr(
        registration_module,
        "send_verification_email",
        unexpected_otp,
    )

    monkeypatch.setattr(
        otp_module,
        "send_verification_email",
        unexpected_otp,
    )

    sessions = []

    for _ in range(2):
        response = client.post(
            "/api/v1/auth/login",
            json=credentials,
        )

        assert response.status_code == 200, response.text

        tokens = response.json()

        assert tokens["access_token"]
        assert tokens["refresh_token"]

        sessions.append(tokens["access_token"])

        response = client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {tokens['access_token']}"
            },
        )

        assert response.status_code == 200
        assert response.json()["email"] == credentials["email"]
        assert response.json()["is_verified"] is True

    assert sessions[0] != sessions[1]


def test_unregistered_email_cannot_login(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": f"{uuid.uuid4().hex}@example.com",
            "password": "UnknownPassword123!",
        },
    )

    assert response.status_code == 401

