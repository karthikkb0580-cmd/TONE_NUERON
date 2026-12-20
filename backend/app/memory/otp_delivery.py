import asyncio
import logging
from collections.abc import Callable

from backend.app.memory.exceptions import MemoryUnavailableError
from backend.app.memory.otp_engine import OTPEngine, OTPIssueResult
from backend.app.memory.otp_types import OTPPurpose, OTPStatus


logger = logging.getLogger(__name__)


class OTPDeliveryService:
    def __init__(
        self,
        engine: OTPEngine,
        verification_sender: Callable[[str, str], None],
        reset_sender: Callable[[str, str], None],
    ):
        self.engine = engine

        self.senders = {
            OTPPurpose.EMAIL_VERIFICATION: verification_sender,
            OTPPurpose.PASSWORD_RESET: reset_sender,
        }

    async def issue_and_deliver(
        self,
        owner_id: str,
        recipient_email: str,
        purpose: OTPPurpose,
    ) -> OTPIssueResult:

        purpose = OTPPurpose(purpose)

        sender = self.senders[purpose]

        issued = await self.engine.issue(
            owner_id,
            purpose,
        )

        if issued.status != OTPStatus.ISSUED:
            return issued

        if not issued.otp or not issued.challenge_id:
            raise MemoryUnavailableError(
                "Invalid OTP issuance state."
            )

        try:
            await asyncio.to_thread(
                sender,
                recipient_email,
                issued.otp,
            )

        except Exception:
            try:
                await self.engine.revoke_challenge(
                    owner_id,
                    purpose,
                    issued.challenge_id,
                )

            except MemoryUnavailableError:
                logger.error(
                    "OTP delivery recovery unavailable"
                )

                raise

            raise

        return OTPIssueResult(
            status=OTPStatus.ISSUED,
            expires_in=issued.expires_in,
        )