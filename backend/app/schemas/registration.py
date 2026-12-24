import re

from pydantic import BaseModel, EmailStr, Field, field_validator


class SignupStartRequest(BaseModel):
    email: EmailStr


class SignupVerifyRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^[0-9]{6,10}$")

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, value: str) -> str:
        from backend.app.memory.otp_config import get_otp_settings

        if len(value) != get_otp_settings().otp_length:
            raise ValueError("Invalid verification code length.")

        return value


class SignupCompleteRequest(BaseModel):
    email: EmailStr

    registration_token: str = Field(
        min_length=43,
        max_length=128,
    )

    full_name: str = Field(
        min_length=2,
        max_length=100,
    )

    phone_number: str = Field(
        min_length=8,
        max_length=16,
    )

    password: str = Field(
        min_length=8,
        max_length=128,
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        value = " ".join(value.split())

        if len(value) < 2:
            raise ValueError("Enter a valid full name.")

        return value

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, value: str) -> str:
        if not re.fullmatch(r"\+[1-9][0-9]{7,14}", value):
            raise ValueError(
                "Enter a phone number with its international country code."
            )

        return value


class SignupStartResponse(BaseModel):
    message: str


class SignupVerifyResponse(BaseModel):
    registration_token: str
    expires_in: int
