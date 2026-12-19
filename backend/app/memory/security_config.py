from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class OTPSecuritySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    otp_max_cumulative_attempts: int = Field(
        default=10,
        ge=1,
        le=100,
    )

    otp_attempt_window_seconds: int = Field(
        default=900,
        ge=60,
        le=86400,
    )

    otp_max_issuances: int = Field(
        default=5,
        ge=1,
        le=100,
    )

    otp_issuance_window_seconds: int = Field(
        default=900,
        ge=60,
        le=86400,
    )


@lru_cache
def get_otp_security_settings() -> OTPSecuritySettings:
    return OTPSecuritySettings()
