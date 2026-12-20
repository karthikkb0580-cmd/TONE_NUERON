from fastapi import FastAPI

from backend.app.api.auth import router as auth_router
from backend.app.api.otp import router as otp_router
from backend.app.api.password_reset import (
    router as password_reset_router,
)
from backend.app.api.sessions import router as sessions_router
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from backend.app.core.rate_limit import limiter


app = FastAPI(
    title="Tone Neuron API",
    description="AI Communication Coach Backend",
    version="2.0.0",
)


app.include_router(auth_router)
app.include_router(otp_router)
app.include_router(password_reset_router)
app.include_router(sessions_router)
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)


@app.get("/")
def root():
    return {
        "message": "Tone Neuron API is running",
        "status": "ok",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }
from fastapi import Request
from fastapi.responses import JSONResponse
from backend.app.core.exceptions import EmailDeliveryError


@app.exception_handler(EmailDeliveryError)
async def email_delivery_exception_handler(
    request: Request,
    exc: EmailDeliveryError,
):
    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "Email delivery is temporarily unavailable. "
                "Please try requesting a new code."
            ),
            "code": "EMAIL_DELIVERY_FAILED",
        },
    )

from backend.app.api.profile import router as profile_router
from backend.app.api.preferences import router as preferences_router

app.include_router(profile_router)
app.include_router(preferences_router)

from backend.app.api.account import router as account_router

app.include_router(account_router)

from backend.app.api.conversations import router as conversation_router

app.include_router(conversation_router)

from backend.app.api.feedback import router as feedback_router
from backend.app.api.desktop import router as desktop_router
from backend.app.api.analytics import router as analytics_router

app.include_router(feedback_router)
app.include_router(desktop_router)
app.include_router(analytics_router)

from backend.app.middleware.setup import configure_middleware

configure_middleware(app)

from backend.app.api.privacy import router as privacy_router

app.include_router(privacy_router)

from backend.app.api.ai import router as ai_router

app.include_router(ai_router)

from backend.app.api.readiness import router as readiness_router

app.include_router(readiness_router)

from backend.app.api.analysis import router as analysis_router

app.include_router(analysis_router)

from backend.app.api.coach import router as coach_router

app.include_router(coach_router)

from backend.app.security.api_setup import configure_tone_shield

configure_tone_shield(app)
