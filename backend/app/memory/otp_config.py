from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class OTPSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    otp_hash_secret: SecretStr

    otp_length: int = Field(default=6, ge=6, le=10)

    memory_otp_ttl: int = Field(
        default=180,
        ge=60,
        le=300,
    )

    memory_resend_ttl: int = Field(
        default=60,
        ge=1,
        le=180,
    )

    otp_max_attempts: int = Field(
        default=5,
        ge=1,
        le=10,
    )


@lru_cache(maxsize=1)
def get_otp_settings() -> OTPSettings:
    return OTPSettings()
