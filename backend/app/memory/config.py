from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MemorySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    memory_key_prefix: str = "tone_neuron:memory"

    memory_max_connections: int = Field(default=30, ge=1)
    memory_socket_timeout: float = Field(default=3.0, gt=0)
    memory_connect_timeout: float = Field(default=3.0, gt=0)

    memory_otp_ttl: int = Field(default=180, gt=0)
    memory_reset_ttl: int = Field(default=180, gt=0)
    memory_token_ttl: int = Field(default=180, gt=0)
    memory_release_ttl: int = Field(default=120, gt=0)
    memory_resend_ttl: int = Field(default=60, gt=0)

    memory_context_ttl: int = Field(default=180, gt=0)
    memory_meeting_ttl: int = Field(default=300, gt=0)
    memory_cache_ttl: int = Field(default=180, gt=0)

    memory_max_context_events: int = Field(default=50, ge=1)
    memory_max_value_bytes: int = Field(default=65536, ge=1024)

    memory_persona_enabled: bool = False
    memory_persona_learning_rate: float = Field(
        default=0.05,
        gt=0,
        le=1,
    )
    memory_persona_min_observations: int = Field(default=5, ge=1)
    memory_persona_half_life_days: int = Field(default=30, ge=1)
    memory_persona_retention_days: int = Field(default=90, ge=1)


@lru_cache(maxsize=1)
def get_memory_settings() -> MemorySettings:
    return MemorySettings()
