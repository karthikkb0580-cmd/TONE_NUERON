from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest

from sqlalchemy import select

from backend.app.models.user import User
from backend.app.services.auth_service import verify_password

from backend.app.services import password_reset_service


@pytest.fixture
def recovery_account(
    concurrent_client,
    sent_otps,
    monkeypatch,
):
    identity = uuid4().hex

    credentials = {
        "email": f"{identity}@example.com",
        "username": f"user_{identity[:12]}",
        "password": "OriginalPassword123!",
    }

    response = concurrent_client.post(
        "/api/v1/auth/register",
        json=credentials,
    )

    assert response.status_code == 201

    response = concurrent_client.post(
        "/api/v1/auth/verify-email",
        json={
            "email": credentials["email"],
            "otp": sent_otps[-1]["otp"],
        },
    )

    assert response.status_code == 200

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json={
            "email": credentials["email"],
            "password": credentials["password"],
        },
    )

    assert response.status_code == 200

    tokens = response.json()

    codes = []

    def fake_delivery(recipient_email, otp):
        codes.append(otp)

    monkeypatch.setattr(
        password_reset_service,
        "send_password_reset_email",
        fake_delivery,
    )

    response = concurrent_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": credentials["email"]},
    )

    assert response.status_code == 200
    assert len(codes) == 1

    return credentials, tokens, codes[0]


def test_concurrent_reset_single_winner(
    concurrent_client,
    recovery_account,
    concurrent_session_factory,
):
    credentials, _, otp = recovery_account

    passwords = [
        "ConcurrentPassword123!",
        "ConcurrentPassword456!",
    ]

    barrier = Barrier(2)

    def reset(password):
        barrier.wait(timeout=10)

        response = concurrent_client.post(
            "/api/v1/auth/reset-password",
            json={
                "email": credentials["email"],
                "otp": otp,
                "new_password": password,
            },
        )

        return response.status_code, password

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(reset, passwords))

    statuses = sorted(
        status for status, _ in results
    )

    assert statuses == [200, 400]

    winner = next(
        password
        for status, password in results
        if status == 200
    )

    loser = next(
        password
        for status, password in results
        if status == 400
    )

    with concurrent_session_factory() as db:
        user = db.scalar(
            select(User).where(
                User.email == credentials["email"]
            )
        )

        assert user is not None

        assert verify_password(
            winner,
            user.password_hash,
        )

        assert not verify_password(
            loser,
            user.password_hash,
        )

        assert not verify_password(
            credentials["password"],
            user.password_hash,
        )


def test_reset_revokes_access_token(
    concurrent_client,
    recovery_account,
):
    credentials, tokens, otp = recovery_account

    headers = {
        "Authorization": f"Bearer {tokens['access_token']}"
    }

    response = concurrent_client.get(
        "/api/v1/auth/me",
        headers=headers,
    )

    assert response.status_code == 200

    response = concurrent_client.post(
        "/api/v1/auth/reset-password",
        json={
            "email": credentials["email"],
            "otp": otp,
            "new_password": "ReplacementPassword123!",
        },
    )

    assert response.status_code == 200

    response = concurrent_client.get(
        "/api/v1/auth/me",
        headers=headers,
    )

    assert response.status_code == 401


def test_reset_revokes_refresh_token(
    concurrent_client,
    recovery_account,
):
    credentials, tokens, otp = recovery_account

    response = concurrent_client.post(
        "/api/v1/auth/reset-password",
        json={
            "email": credentials["email"],
            "otp": otp,
            "new_password": "ReplacementPassword123!",
        },
    )

    assert response.status_code == 200

    response = concurrent_client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 401


def test_reset_rejects_original_password(
    concurrent_client,
    recovery_account,
):
    credentials, _, otp = recovery_account

    response = concurrent_client.post(
        "/api/v1/auth/reset-password",
        json={
            "email": credentials["email"],
            "otp": otp,
            "new_password": "ReplacementPassword123!",
        },
    )

    assert response.status_code == 200

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json={
            "email": credentials["email"],
            "password": credentials["password"],
        },
    )

    assert response.status_code == 401
