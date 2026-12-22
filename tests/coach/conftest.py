import os
from urllib.parse import urlsplit

import pytest
from redis import Redis

from backend.app.core.config import settings
from backend.app.security.config import get_security_settings


@pytest.fixture(autouse=True)
def isolate_coach_security_buckets():
    url = os.environ.get("TONE_TEST_REDIS_URL")

    if not url:
        pytest.skip("Dedicated test Redis is required.")

    if url != str(settings.REDIS_URL):
        pytest.fail("Redis test configuration mismatch.")

    parsed = urlsplit(url)

    if parsed.hostname not in {
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        pytest.fail("Non-local Redis cleanup is prohibited.")

    client = Redis.from_url(
        url,
        decode_responses=True,
        socket_timeout=3,
        socket_connect_timeout=3,
    )

    prefix = get_security_settings().security_key_prefix

    def cleanup():
        keys = list(
            client.scan_iter(
                match=f"{prefix}:bucket:*",
                count=200,
            )
        )

        for start in range(0, len(keys), 200):
            client.delete(*keys[start:start + 200])

    try:
        assert client.ping()

        cleanup()

        yield

    finally:
        try:
            cleanup()
        finally:
            client.close()
