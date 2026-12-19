import asyncio

import fakeredis.aioredis
import pytest

from backend.app.memory.config import MemorySettings
from backend.app.memory.exceptions import (
    MemoryValidationError,
)
from backend.app.memory.store import MemoryStore


def run_test(operation):
    async def runner():
        client = fakeredis.aioredis.FakeRedis(decode_responses=True)

        config = MemorySettings(
            memory_key_prefix="tone_test",
        )

        store = MemoryStore(client, config)

        try:
            await operation(store)

        finally:
            await client.aclose()

    asyncio.run(runner())


def test_memory_write_and_read():
    async def operation(store):
        value = {"message": "Temporary context"}

        assert await store.write("context", "user1", "session1", value, 180)

        result = await store.read("context", "user1", "session1")

        assert result == value

    run_test(operation)


def test_memory_expiration():
    async def operation(store):
        await store.write("context", "user1", "session1", {"event": 1}, 1)

        await asyncio.sleep(1.1)

        assert await store.read("context", "user1", "session1") is None

    run_test(operation)


def test_memory_delete():
    async def operation(store):
        await store.write("context", "user1", "session1", {"event": 1}, 180)

        assert await store.delete("context", "user1", "session1")

        assert not await store.exists("context", "user1", "session1")

    run_test(operation)


def test_atomic_consumption():
    async def operation(store):
        await store.write("token", "user1", "verification1", {"authorized": True}, 180)

        first = await store.consume("token", "user1", "verification1")

        second = await store.consume("token", "user1", "verification1")

        assert first == {"authorized": True}
        assert second is None

    run_test(operation)


def test_concurrent_consumption():
    async def operation(store):
        await store.write("token", "user1", "verification1", {"authorized": True}, 180)

        results = await asyncio.gather(
            *[store.consume("token", "user1", "verification1") for _ in range(20)]
        )

        successful = [result for result in results if result is not None]

        assert len(successful) == 1

    run_test(operation)


def test_user_memory_isolation():
    async def operation(store):
        await store.write("context", "user1", "meeting1", {"value": "private"}, 180)

        assert await store.read("context", "user2", "meeting1") is None

    run_test(operation)


def test_namespace_isolation():
    async def operation(store):
        await store.write("context", "user1", "session1", {"value": 1}, 180)

        assert await store.read("meeting", "user1", "session1") is None

    run_test(operation)


def test_meeting_memory_renewal():
    async def operation(store):
        await store.write("meeting", "user1", "meeting1", {"event": 1}, 30)

        assert await store.renew("meeting", "user1", "meeting1", 300)

        ttl = await store.remaining_ttl("meeting", "user1", "meeting1")

        assert 290 <= ttl <= 300

    run_test(operation)


def test_security_memory_cannot_be_renewed():
    async def operation(store):
        with pytest.raises(MemoryValidationError):
            await store.renew("token", "user1", "token1", 300)

    run_test(operation)


def test_invalid_ttl():
    async def operation(store):
        with pytest.raises(MemoryValidationError):
            await store.write("context", "user1", "session1", {}, 0)

    run_test(operation)


def test_invalid_key():
    async def operation(store):
        with pytest.raises(MemoryValidationError):
            await store.write("context", "user:1", "session1", {}, 180)

    run_test(operation)


def test_memory_size_limit():
    async def operation(store):
        value = {"data": "x" * (store.config.memory_max_value_bytes + 1)}

        with pytest.raises(MemoryValidationError):
            await store.write("context", "user1", "session1", value, 180)

    run_test(operation)
