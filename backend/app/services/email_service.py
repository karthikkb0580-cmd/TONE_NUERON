from backend.app.memory.otp_config import get_otp_settings
import logging
import random
import time

import httpx

from backend.app.core.config import settings
from backend.app.core.exceptions import EmailDeliveryError
from backend.app.services.email_config import (
    get_email_delivery_settings,
)


logger = logging.getLogger(__name__)


def send_email(
    recipient_email: str,
    subject: str,
    body: str,
) -> None:

    config = get_email_delivery_settings()

    headers = {
        "accept": "application/json",
        "api-key": settings.BREVO_API_KEY,
        "content-type": "application/json",
    }

    payload = {
        "sender": {
            "name": settings.EMAIL_FROM_NAME,
            "email": settings.EMAIL_FROM,
        },
        "to": [
            {"email": recipient_email}
        ],
        "subject": subject,
        "textContent": body,
    }

    for attempt in range(
        1,
        config.email_delivery_max_attempts + 1,
    ):
        try:
            response = httpx.post(
                "https://api.brevo.com/v3/smtp/email",
                headers=headers,
                json=payload,
                timeout=config.email_delivery_timeout,
            )

            response.raise_for_status()

            result = response.json()

            if not isinstance(result, dict):
                raise EmailDeliveryError()

            message_id = result.get("messageId")

            if not isinstance(message_id, str) or not message_id.strip():
                raise EmailDeliveryError()

            logger.info("Email request accepted by Brevo")

            return

        except (httpx.ConnectError, httpx.ConnectTimeout) as exc:

            logger.warning(
                "Email connection failure: attempt=%s",
                attempt,
            )

            if attempt >= config.email_delivery_max_attempts:
                raise EmailDeliveryError() from exc

            delay = min(
                config.email_delivery_max_delay,
                config.email_delivery_retry_delay
                * (2 ** (attempt - 1)),
            )

            time.sleep(random.uniform(0, delay))

        except httpx.HTTPStatusError as exc:

            logger.warning(
                "Email provider rejected request: status=%s",
                exc.response.status_code,
            )

            raise EmailDeliveryError() from exc

        except EmailDeliveryError:
            raise

        except Exception as exc:

            logger.error(
                "Email delivery outcome uncertain: type=%s",
                type(exc).__name__,
            )

            raise EmailDeliveryError() from exc

    raise EmailDeliveryError()


def send_verification_email(
    recipient_email: str,
    otp: str,
) -> None:

    send_email(
        recipient_email=recipient_email,
        subject="Tone Neuron - Verify Your Email",
        body=(
            "Welcome to Tone Neuron!\n\n"
            f"Your verification code is: {otp}\n\n"
            f"This code expires in "
            f"{get_otp_settings().memory_otp_ttl} seconds.\n\n"
            "Never share this code with anyone."
        ),
    )


def send_password_reset_email(
    recipient_email: str,
    otp: str,
) -> None:

    send_email(
        recipient_email=recipient_email,
        subject="Tone Neuron - Reset Your Password",
        body=(
            "We received a password reset request.\n\n"
            f"Your password reset code is: {otp}\n\n"
            f"This code expires in "
            f"{get_otp_settings().memory_otp_ttl} seconds.\n\n"
            "If you did not request a password reset, "
            "ignore this email."
        ),
    )