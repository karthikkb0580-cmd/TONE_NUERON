from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RegistrationSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    registration_grant_ttl: int = Field(
        default=180,
        ge=60,
        le=900,
    )

    registration_token_bytes: int = Field(
        default=32,
        ge=32,
        le=64,
    )


@lru_cache(maxsize=1)
def get_registration_settings() -> RegistrationSettings:
    return RegistrationSettings()
