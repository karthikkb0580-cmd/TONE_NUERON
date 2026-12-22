from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest


@pytest.fixture
def authenticated_account(concurrent_client, sent_otps):
    identity = uuid4().hex[:12]

    credentials = {
        "email": f"{identity}@example.com",
        "password": "ToneNeuron@Test2026",
    }

    response = concurrent_client.post(
        "/api/v1/auth/register",
        json={
            **credentials,
            "username": f"user_{identity}",
        },
    )

    assert response.status_code == 201, response.text

    response = concurrent_client.post(
        "/api/v1/auth/verify-email",
        json={
            "email": credentials["email"],
            "otp": sent_otps[-1]["otp"],
        },
    )

    assert response.status_code == 200, response.text

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json=credentials,
    )

    assert response.status_code == 200, response.text

    return credentials, response.json()


def test_concurrent_authenticated_requests(
    concurrent_client,
    authenticated_account,
):
    _, tokens = authenticated_account

    workers = 4
    barrier = Barrier(workers, timeout=15)

    def execute(_):
        barrier.wait()

        return concurrent_client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {tokens['access_token']}",
            },
        )

    with ThreadPoolExecutor(max_workers=workers) as executor:
        responses = list(
            executor.map(execute, range(workers))
        )

    assert all(
        response.status_code == 200
        for response in responses
    ), [response.text for response in responses]

    identities = {
        response.json()["id"]
        for response in responses
    }

    assert len(identities) == 1


def test_concurrent_invalid_tokens(concurrent_client):
    workers = 4
    barrier = Barrier(workers, timeout=15)

    def execute(_):
        barrier.wait()

        return concurrent_client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": "Bearer invalid-token",
            },
        )

    with ThreadPoolExecutor(max_workers=workers) as executor:
        responses = list(
            executor.map(execute, range(workers))
        )

    assert all(
        response.status_code == 401
        for response in responses
    )


def test_concurrent_mixed_authentication(
    concurrent_client,
    authenticated_account,
):
    _, tokens = authenticated_account

    workers = 4
    barrier = Barrier(workers, timeout=15)

    def execute(index):
        token = (
            tokens["access_token"]
            if index % 2 == 0
            else "invalid-token"
        )

        barrier.wait()

        response = concurrent_client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        return index, response.status_code

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(
            executor.map(execute, range(workers))
        )

    for index, status in results:
        assert status == (200 if index % 2 == 0 else 401)


def test_concurrent_multiple_device_sessions(
    concurrent_client,
    authenticated_account,
):
    credentials, first_session = authenticated_account

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json=credentials,
    )

    assert response.status_code == 200, response.text

    second_session = response.json()

    tokens = [
        first_session["access_token"],
        second_session["access_token"],
    ]

    assert tokens[0] != tokens[1]

    workers = 4
    barrier = Barrier(workers, timeout=15)

    def execute(index):
        barrier.wait()

        return concurrent_client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {tokens[index % 2]}",
            },
        )

    with ThreadPoolExecutor(max_workers=workers) as executor:
        responses = list(
            executor.map(execute, range(workers))
        )

    assert all(
        response.status_code == 200
        for response in responses
    )

    assert len({
        response.json()["id"]
        for response in responses
    }) == 1


def test_concurrent_account_isolation(
    concurrent_client,
    authenticated_account,
    sent_otps,
):
    _, first_session = authenticated_account

    identity = uuid4().hex[:12]

    credentials = {
        "email": f"{identity}@example.com",
        "password": "ToneNeuron@Test2026",
    }

    response = concurrent_client.post(
        "/api/v1/auth/register",
        json={
            **credentials,
            "username": f"user_{identity}",
        },
    )

    assert response.status_code == 201, response.text

    response = concurrent_client.post(
        "/api/v1/auth/verify-email",
        json={
            "email": credentials["email"],
            "otp": sent_otps[-1]["otp"],
        },
    )

    assert response.status_code == 200, response.text

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json=credentials,
    )

    assert response.status_code == 200, response.text

    second_session = response.json()

    tokens = [
        first_session["access_token"],
        second_session["access_token"],
    ]

    workers = 4
    barrier = Barrier(workers, timeout=15)

    def execute(index):
        account = index % 2

        barrier.wait()

        response = concurrent_client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {tokens[account]}",
            },
        )

        assert response.status_code == 200

        return account, response.json()["id"]

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(
            executor.map(execute, range(workers))
        )

    first_ids = {
        identity for account, identity in results
        if account == 0
    }

    second_ids = {
        identity for account, identity in results
        if account == 1
    }

    assert len(first_ids) == 1
    assert len(second_ids) == 1
    assert first_ids.isdisjoint(second_ids)


def test_forged_token_cannot_impersonate_account(
    concurrent_client,
    authenticated_account,
):
    import jwt

    from backend.app.core.config import settings

    _, tokens = authenticated_account

    claims = jwt.decode(
        tokens["access_token"],
        options={"verify_signature": False},
    )

    forged_token = jwt.encode(
        claims,
        uuid4().hex + uuid4().hex,
        algorithm=settings.JWT_ALGORITHM,
    )

    response = concurrent_client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {forged_token}",
        },
    )

    assert response.status_code == 401

    response = concurrent_client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}",
        },
    )

    assert response.status_code == 200


def test_modified_account_identity_rejected(
    concurrent_client,
    authenticated_account,
):
    import jwt

    from backend.app.core.config import settings

    _, tokens = authenticated_account

    claims = jwt.decode(
        tokens["access_token"],
        options={"verify_signature": False},
    )

    claims["sub"] = str(uuid4())

    modified_token = jwt.encode(
        claims,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    response = concurrent_client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {modified_token}",
        },
    )

    assert response.status_code == 401


def test_nonexistent_session_rejected(
    concurrent_client,
    authenticated_account,
):
    import jwt

    from backend.app.core.config import settings

    _, tokens = authenticated_account

    claims = jwt.decode(
        tokens["access_token"],
        options={"verify_signature": False},
    )

    claims["sid"] = str(uuid4())

    modified_token = jwt.encode(
        claims,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    response = concurrent_client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {modified_token}",
        },
    )

    assert response.status_code == 401


@pytest.fixture
def controlled_account_quota(concurrent_client):
    from backend.app.main import app
    from backend.app.security.account_guard import AccountSecurityGuard
    from backend.app.security.account_config import AccountSecuritySettings
    from backend.app.security.config import (
        BucketPolicy,
        SecurityPolicies,
        SecuritySettings,
    )
    from backend.app.security.token_bucket import TokenBucket
    from backend.app.security.multi_bucket import MultiBucketLimiter

    original = app.state.tone_shield_account_guard

    prefix = f"tone_quota_test:{uuid4().hex}"

    bucket = TokenBucket(
        client=original.limiter.client,
        settings=SecuritySettings(
            security_key_prefix=prefix,
        ),
        policies=SecurityPolicies(
            version=1,
            policies={
                "user_api": BucketPolicy(
                    capacity=4,
                    refill_rate=0.0001,
                    cost=1,
                ),
            },
        ),
    )

    guard = AccountSecurityGuard(
        MultiBucketLimiter(bucket),
        AccountSecuritySettings(
            account_default_policies=["user_api"],
            account_endpoint_policies=[],
        ),
    )

    app.state.tone_shield_account_guard = guard

    try:
        yield guard
    finally:
        app.state.tone_shield_account_guard = original

        async def cleanup():
            client = bucket.client

            keys = [
                key async for key in client.scan_iter(
                    match=f"{prefix}:*"
                )
            ]

            if keys:
                await client.delete(*keys)

        concurrent_client.portal.call(cleanup)


def quota_request(client, token):
    return client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )


def assert_account_quota_exhausted(client, token):
    response = quota_request(client, token)

    assert response.status_code == 429, response.text

    assert response.json()["detail"] == (
        "Account request limit exceeded."
    )

    assert int(response.headers["Retry-After"]) > 0


def test_exact_authenticated_quota(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
):
    _, tokens = authenticated_account

    token = tokens["access_token"]

    for _ in range(4):
        response = quota_request(
            concurrent_client,
            token,
        )

        assert response.status_code == 200, response.text

    assert_account_quota_exhausted(
        concurrent_client,
        token,
    )


def test_shared_quota_across_devices(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
):
    credentials, first = authenticated_account

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json=credentials,
    )

    assert response.status_code == 200, response.text

    second = response.json()

    tokens = [
        first["access_token"],
        second["access_token"],
    ]

    assert tokens[0] != tokens[1]

    for index in range(4):
        response = quota_request(
            concurrent_client,
            tokens[index % 2],
        )

        assert response.status_code == 200, response.text

    for token in tokens:
        assert_account_quota_exhausted(
            concurrent_client,
            token,
        )


def test_forged_token_preserves_account_quota(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
):
    import jwt

    from backend.app.core.config import settings

    _, tokens = authenticated_account

    token = tokens["access_token"]

    claims = jwt.decode(
        token,
        options={"verify_signature": False},
    )

    forged = jwt.encode(
        claims,
        uuid4().hex + uuid4().hex,
        algorithm=settings.JWT_ALGORITHM,
    )

    for _ in range(3):
        response = quota_request(
            concurrent_client,
            forged,
        )

        assert response.status_code == 401

    for _ in range(4):
        response = quota_request(
            concurrent_client,
            token,
        )

        assert response.status_code == 200, response.text

    assert_account_quota_exhausted(
        concurrent_client,
        token,
    )


def test_revoked_session_preserves_account_quota(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
):
    credentials, first = authenticated_account

    revoked_token = first["access_token"]

    response = concurrent_client.post(
        "/api/v1/auth/logout",
        headers={
            "Authorization": f"Bearer {revoked_token}",
        },
    )

    assert response.status_code == 200, response.text

    response = concurrent_client.post(
        "/api/v1/auth/login",
        json=credentials,
    )

    assert response.status_code == 200, response.text

    valid_token = response.json()["access_token"]

    for _ in range(3):
        response = quota_request(
            concurrent_client,
            revoked_token,
        )

        assert response.status_code == 401

    for _ in range(4):
        response = quota_request(
            concurrent_client,
            valid_token,
        )

        assert response.status_code == 200, response.text

    assert_account_quota_exhausted(
        concurrent_client,
        valid_token,
    )


def test_atomic_authenticated_quota(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
):
    _, tokens = authenticated_account

    token = tokens["access_token"]

    workers = 8

    barrier = Barrier(workers, timeout=15)

    def execute(_):
        barrier.wait()

        return quota_request(
            concurrent_client,
            token,
        )

    with ThreadPoolExecutor(max_workers=workers) as executor:
        responses = list(
            executor.map(execute, range(workers))
        )

    statuses = [
        response.status_code
        for response in responses
    ]

    assert statuses.count(200) == 4, statuses
    assert statuses.count(429) == 4, statuses

    for response in responses:
        if response.status_code == 429:
            assert response.json()["detail"] == (
                "Account request limit exceeded."
            )


def test_duplicate_enforcement_real_redis(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
    monkeypatch,
):
    from backend.app.api import auth
    from backend.app.security.account_guard import (
        enforce_account_security,
    )

    async def repeated_enforcement(request, user_id):
        for _ in range(3):
            await enforce_account_security(
                request,
                user_id,
            )

    monkeypatch.setattr(
        auth,
        "enforce_account_security",
        repeated_enforcement,
    )

    _, tokens = authenticated_account

    token = tokens["access_token"]

    for _ in range(4):
        response = quota_request(
            concurrent_client,
            token,
        )

        assert response.status_code == 200, response.text

    assert_account_quota_exhausted(
        concurrent_client,
        token,
    )


def test_concurrent_duplicate_enforcement_real_redis(
    concurrent_client,
    authenticated_account,
    controlled_account_quota,
    monkeypatch,
):
    from backend.app.api import auth
    from backend.app.security.account_guard import (
        enforce_account_security,
    )

    async def repeated_enforcement(request, user_id):
        for _ in range(3):
            await enforce_account_security(
                request,
                user_id,
            )

    monkeypatch.setattr(
        auth,
        "enforce_account_security",
        repeated_enforcement,
    )

    _, tokens = authenticated_account

    token = tokens["access_token"]

    workers = 8

    barrier = Barrier(workers, timeout=15)

    def execute(_):
        barrier.wait()

        return quota_request(
            concurrent_client,
            token,
        )

    with ThreadPoolExecutor(max_workers=workers) as executor:
        responses = list(
            executor.map(execute, range(workers))
        )

    statuses = [
        response.status_code
        for response in responses
    ]

    assert statuses.count(200) == 4, statuses
    assert statuses.count(429) == 4, statuses

    for response in responses:
        if response.status_code == 429:
            assert response.json()["detail"] == (
                "Account request limit exceeded."
            )
