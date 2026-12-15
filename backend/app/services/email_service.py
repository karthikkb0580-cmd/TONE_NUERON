import logging
import httpx

from backend.app.core.config import settings
from backend.app.core.exceptions import EmailDeliveryError


logger = logging.getLogger(__name__)


def send_email(
    recipient_email: str,
    subject: str,
    body: str,
) -> None:

    try:

        response = httpx.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={
                "accept": "application/json",
                "api-key": settings.BREVO_API_KEY,
                "content-type": "application/json",
            },
            json={
                "sender": {
                    "name": settings.EMAIL_FROM_NAME,
                    "email": settings.EMAIL_FROM,
                },
                "to": [
                    {
                        "email": recipient_email
                    }
                ],
                "subject": subject,
                "textContent": body,
            },
            timeout=15,
        )

        response.raise_for_status()

        if not response.json().get("messageId"):
            raise EmailDeliveryError()

    except EmailDeliveryError:

        raise

    except httpx.HTTPStatusError as exc:

        logger.error(
            "Brevo rejected email request: HTTP %s",
            exc.response.status_code,
        )

        raise EmailDeliveryError() from exc

    except Exception as exc:

        logger.error(
            "Email delivery failed: %s",
            type(exc).__name__,
        )

        raise EmailDeliveryError() from exc

    logger.info(
        "Email request accepted by Brevo"
    )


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
            f"{settings.OTP_EXPIRE_MINUTES} minutes.\n\n"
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
            f"{settings.OTP_EXPIRE_MINUTES} minutes.\n\n"
            "If you did not request a password reset, "
            "ignore this email."
        ),
    )