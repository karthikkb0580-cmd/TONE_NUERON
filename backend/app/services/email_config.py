from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class EmailDeliverySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    email_delivery_timeout: float = Field(
        default=10,
        gt=0,
        le=60,
    )

    email_delivery_max_attempts: int = Field(
        default=3,
        ge=1,
        le=5,
    )

    email_delivery_retry_delay: float = Field(
        default=0.5,
        ge=0,
        le=10,
    )

    email_delivery_max_delay: float = Field(
        default=4,
        ge=0,
        le=30,
    )


@lru_cache(maxsize=1)
def get_email_delivery_settings():
    return EmailDeliverySettings()