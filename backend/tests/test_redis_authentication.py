import anyio

from backend.app.services.redis_authentication import (
    RedisAuthentication,
)


async def sample_operation(value):
    return value * 2


def test_direct_synchronous_execution():
    gateway = RedisAuthentication()

    assert gateway.run(sample_operation, 5) == 10


def test_worker_thread_execution():
    gateway = RedisAuthentication()

    async def execute():
        return await anyio.to_thread.run_sync(
            gateway.run,
            sample_operation,
            10,
        )

    assert anyio.run(execute) == 20


def test_multiple_synchronous_executions():
    gateway = RedisAuthentication()

    for value in range(10):
        assert gateway.run(
            sample_operation,
            value,
        ) == value * 2
