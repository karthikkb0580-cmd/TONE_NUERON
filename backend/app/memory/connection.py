from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.core.config import settings
from backend.app.memory.config import get_memory_settings
from backend.app.memory.exceptions import MemoryUnavailableError


def create_memory_client() -> Redis:
    config = get_memory_settings()

    return Redis.from_url(
        str(settings.REDIS_URL),
        decode_responses=True,
        max_connections=config.memory_max_connections,
        socket_timeout=config.memory_socket_timeout,
        socket_connect_timeout=config.memory_connect_timeout,
        health_check_interval=30,
    )


async def check_memory_connection(client: Redis) -> bool:
    try:
        return bool(await client.ping())

    except RedisError as exc:
        raise MemoryUnavailableError("Working memory is unavailable.") from exc


async def close_memory_connection(client: Redis) -> None:
    await client.aclose()
