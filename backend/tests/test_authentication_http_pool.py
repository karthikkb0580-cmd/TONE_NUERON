from uuid import uuid4

from backend.app.main import app
from backend.app.services.redis_authentication import (
    redis_authentication,
    active_redis_client,
)


def test_http_authentication_reuses_pool(
    client,
    sent_otps,
    monkeypatch,
):
    shared_client = app.state.authentication_redis

    assert shared_client is not None

    observed = []

    original = redis_authentication.execute

    async def observed_execute(operation, *args):
        observed.append(active_redis_client.get())

        return await original(operation, *args)

    monkeypatch.setattr(
        redis_authentication,
        "execute",
        observed_execute,
    )

    def unexpected_connection():
        raise AssertionError(
            "Authentication created an unnecessary Redis client."
        )

    monkeypatch.setattr(
        redis_authentication,
        "create_client",
        unexpected_connection,
    )

    identity = uuid4().hex

    email = f"{identity}@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": f"user_{identity[:12]}",
            "password": "PoolingPassword123!",
        },
    )

    assert response.status_code == 201

    response = client.post(
        "/api/v1/auth/verify-email",
        json={
            "email": email,
            "otp": sent_otps[-1]["otp"],
        },
    )

    assert response.status_code == 200

    assert len(observed) >= 2

    assert all(
        connection is shared_client
        for connection in observed
    )

    assert app.state.authentication_redis is shared_client
