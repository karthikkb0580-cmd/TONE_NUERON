import hashlib
import hmac
import json
import secrets
import string

from backend.app.memory.otp_config import (
    OTPSettings,
    get_otp_settings,
)


class OTPCrypto:
    def __init__(
        self,
        config: OTPSettings | None = None,
    ):
        self.config = config or get_otp_settings()

        self.secret = self.config.otp_hash_secret.get_secret_value().encode("utf-8")

        if len(self.secret) < 32:
            raise ValueError("OTP secret must contain at least 32 bytes.")

    def generate(self) -> str:
        return "".join(
            secrets.choice(string.digits) for _ in range(self.config.otp_length)
        )

    def digest(
        self,
        owner_id: str,
        purpose: str,
        challenge_id: str,
        otp: str,
    ) -> str:

        payload = json.dumps(
            [owner_id, purpose, challenge_id, otp],
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")

        return hmac.new(
            self.secret,
            payload,
            hashlib.sha256,
        ).hexdigest()

    def verify(
        self,
        owner_id: str,
        purpose: str,
        challenge_id: str,
        otp: str,
        expected_digest: str,
    ) -> bool:

        actual_digest = self.digest(
            owner_id,
            purpose,
            challenge_id,
            otp,
        )

        return hmac.compare_digest(
            actual_digest,
            expected_digest,
        )
