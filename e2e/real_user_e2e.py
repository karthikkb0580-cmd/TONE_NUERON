from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
from uuid import UUID, uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine, select, text
from sqlalchemy.orm import Session

from backend.app.api import analysis
from backend.app.coach.generation import TEMPLATES
from backend.app.core.config import settings
from backend.app.database.session import Base, get_db
from backend.app.main import app
from backend.app.models.coach import (
    CoachProfile,
    Lesson,
    MistakePattern,
    Progress,
    QuizResult,
)
from backend.app.models.user import User
from backend.app.schemas.ai import AIResponse
from backend.app.services import email_service, login_security_service


class Journey:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.step = "infrastructure"

    def check(self, name: str, condition: bool) -> None:
        self.step = name
        if not condition:
            raise AssertionError(name)
        self.passed += 1
        print(f"PASS {name}", flush=True)

    def request(self, name: str, response: httpx.Response, expected: int = 200) -> dict:
        self.check(
            f"{name} (HTTP {response.status_code}, expected {expected})",
            response.status_code == expected,
        )
        return response.json() if response.content else {}


@contextmanager
def isolated_client(
    journey: Journey,
) -> Iterator[tuple[TestClient, Session, list[str]]]:
    test_db = "tone_neuron_test"
    url = URL.create(
        "postgresql+psycopg",
        username=settings.POSTGRES_USER,
        password=settings.POSTGRES_PASSWORD,
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
        database=test_db,
    )
    engine = create_engine(url, connect_args={"connect_timeout": 5}, pool_pre_ping=True)
    codes: list[str] = []

    def capture_brevo(
        url: str, *, headers: dict, json: dict, timeout: int
    ) -> httpx.Response:
        assert url == "https://api.brevo.com/v3/smtp/email"
        assert json["to"][0]["email"].endswith("@example.com")
        codes.append(
            re.search(r"verification code is: (\d{6})", json["textContent"]).group(1)
        )
        return httpx.Response(
            201, json={"messageId": "e2e-synthetic"}, request=httpx.Request("POST", url)
        )

    async def fake_inference(data) -> AIResponse:
        assert "private-contact@example.org" not in data.text
        assert "[EMAIL]" in data.text

        print(
            "DEBUG: Fake ML provider invoked with masked input",
            flush=True,
        )

        return AIResponse(
            feature="toxicity",
            toxicity_score=0.91,
            model_name="e2e-fake-model",
        )

    try:
        journey.step = "Connect to PostgreSQL test database"
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                journey.check(
                    "Dedicated PostgreSQL test database",
                    connection.scalar(text("SELECT current_database()")) == test_db,
                )
                journey.step = "Prepare test schema"
                Base.metadata.create_all(connection)
                journey.step = "Connect to Redis"
                journey.check(
                    "Redis responds to PING",
                    login_security_service.redis_client.ping() is True,
                )
                journey.step = "Start FastAPI client"
                with Session(
                    connection,
                    autoflush=False,
                    join_transaction_mode="create_savepoint",
                ) as db:

                    def session() -> Iterator[Session]:
                        yield db

                    test_ip = ".".join(["127", *[str(x) for x in uuid4().bytes[:3]]])
                    with (
                        patch.dict(app.dependency_overrides, {get_db: session}),
                        patch.object(email_service.httpx, "post", capture_brevo),
                        patch.object(analysis, "call_ml_service", fake_inference),
                        patch.dict("os.environ", {"COACH_LLM_URL": ""}),
                        TestClient(app, client=(test_ip, 50000)) as client,
                    ):
                        yield client, db, codes
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def run(journey: Journey) -> None:
    with isolated_client(journey) as (client, db, codes):
        suffix = uuid4().hex[:12]
        username = f"e2e_{suffix}"
        email = f"{username}@example.com"
        password = "E2eSynthetic!" + uuid4().hex
        creds = {"email": email, "password": password}
        journey.request(
            "Start signup",
            client.post(
                "/api/v1/auth/signup/start",
                json={"email": email},
            ),
        )

        journey.check(
            "OTP dispatched without external email",
            len(codes) == 1,
        )

        journey.check(
            "No account before email verification",
            db.scalar(
                select(User).where(User.email == email)
            ) is None,
        )

        verified = journey.request(
            "Verify signup OTP",
            client.post(
                "/api/v1/auth/signup/verify",
                json={
                    "email": email,
                    "otp": codes[0],
                },
            ),
        )

        journey.check(
            "No account before profile completion",
            db.scalar(
                select(User).where(User.email == email)
            ) is None,
        )

        signup_tokens = journey.request(
            "Complete signup",
            client.post(
                "/api/v1/auth/signup/complete",
                json={
                    "email": email,
                    "registration_token": verified["registration_token"],
                    "full_name": username,
                    "phone_number": "+919876543210",
                    "password": password,
                },
            ),
            201,
        )

        registered = journey.request(
            "Signup session authenticated",
            client.get(
                "/api/v1/auth/me",
                headers={
                    "Authorization": f"Bearer {signup_tokens['access_token']}"
                },
            ),
        )

        journey.check(
            "Account permanently verified",
            registered["is_verified"] is True,
        )

        tokens = journey.request("Login", client.post("/api/v1/auth/login", json=creds))

        journey.check(
            "Login does not send another OTP",
            len(codes) == 1,
        )

        rotated = journey.request(
            "Refresh",
            client.post(
                "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
            ),
        )
        journey.check(
            "Refresh token rotated", rotated["refresh_token"] != tokens["refresh_token"]
        )
        journey.request(
            "Reject replayed refresh token",
            client.post(
                "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
            ),
            401,
        )
        client.headers["Authorization"] = f"Bearer {rotated['access_token']}"
        journey.request(
            "Replay revoked the original session", client.get("/api/v1/auth/me"), 401
        )
        client.headers.pop("Authorization")
        tokens = journey.request(
            "Login after replay protection",
            client.post("/api/v1/auth/login", json=creds),
        )
        client.headers["Authorization"] = f"Bearer {tokens['access_token']}"
        account = journey.request(
            "Authenticated identity", client.get("/api/v1/auth/me")
        )
        journey.check(
            "Verified account",
            account["id"] == registered["id"] and account["is_verified"],
        )
        journey.request(
            "Coach onboarding",
            client.post(
                "/coach/onboarding",
                json={
                    "role": "Coordinator",
                    "goal": "Request timely updates",
                    "languages": ["English", "Kannada"],
                    "recipients": ["clients"],
                    "preferred_lesson_length": "short",
                    "retention_days": 3,
                },
            ),
            201,
        )
        draft = (
            "Stop wasting time. Send the report to private-contact@example.org today."
        )
        response = client.post(
            "/api/v1/communication/analyze",
            json={
                "channel": "email",
                "text": draft,
                "consent": True,
                "simulate_gate": True,
            },
        )
        result = journey.request("Analyze consented email", response)

        risk = result["risk"]

        print(
            {
                "status": result.get("status"),
                "risk_level": risk.get("level"),
                "toxicity_score": risk.get("toxicity_score"),
                "rudeness_indicators": risk.get("rudeness_indicators"),
                "action": result.get("action"),
                "mascot_expression": result.get("mascot_expression"),
            },
            flush=True,
        )

        journey.check(
            "Communication analysis completed",
            result["status"] == "completed",
        )

        journey.check(
            "Communication classified as high risk",
            risk["level"] == "high",
        )

        journey.check(
            "High-risk email held by simulated gate",
            result["action"] == "hold",
        )

        journey.check(
            "PII masking and signed Coach receipt",
            result["privacy_entities"].get("EMAIL") == 1
            and bool(response.headers.get("X-Coach-Receipt")),
        )
        feedback = {
            "receipt": response.headers["X-Coach-Receipt"],
            "text": draft,
            "action": "accept",
            "confirmed": True,
        }
        journey.request(
            "Reject altered receipt text",
            client.post("/coach/feedback", json=feedback | {"text": "changed"}),
            422,
        )
        lesson = journey.request(
            "Receipt-verified Coach feedback",
            client.post("/coach/feedback", json=feedback),
        )["lessons"][0]
        journey.check(
            "Retained example masked",
            "[EMAIL]" in lesson["bad_example"]
            and "private-contact@example.org" not in lesson["bad_example"],
        )
        item = journey.request("Get practice lesson", client.get("/coach/next-lesson"))
        template = TEMPLATES[item["pattern"]]
        answers = [
            q["options"].index(correct)
            for q, correct in zip(
                item["quiz"], (template["better"], template["phrases"][0]), strict=False
            )
        ]
        completed = journey.request(
            "Complete practice quiz",
            client.post(
                f"/coach/lessons/{item['id']}/complete", json={"answers": answers}
            ),
        )
        journey.check("XP awarded", completed["passed"] and completed["xp_awarded"] > 0)
        journey.request("Weekly summary", client.get("/coach/summary/weekly"))
        exported = journey.request(
            "Export user data", client.get("/api/v1/privacy/export")
        )
        journey.check(
            "Export includes masked Coach data, excludes authentication secrets",
            bool(exported["coach"])
            and "private-contact@example.org" not in str(exported)
            and "password_hash" not in exported["account"],
        )
        journey.request(
            "Erase account",
            client.request(
                "DELETE",
                "/api/v1/account",
                json={"password": password, "confirmation": "DELETE"},
            ),
        )
        uid = UUID(registered["id"])
        db.expire_all()
        journey.check(
            "Account and Coach rows erased",
            db.get(User, uid) is None
            and all(
                db.scalar(select(model).filter_by(user_id=uid)) is None
                for model in (
                    CoachProfile,
                    Lesson,
                    MistakePattern,
                    Progress,
                    QuizResult,
                )
            ),
        )
        journey.request(
            "Erased account cannot authenticate", client.get("/api/v1/auth/me"), 401
        )


def main() -> int:
    journey = Journey()
    print(
        "Phase 0 E2E: synthetic user, real test DB and Redis, fake Brevo/ML providers.",
        flush=True,
    )
    try:
        run(journey)
    except Exception as exc:  # noqa: BLE001 - suppress request bodies and credentials in test output
        journey.failed += 1
        print(
            f"FAIL {journey.step} ({type(exc).__name__}); later dependent checks not run.",
            flush=True,
        )
    print(
        f"{journey.passed} PASS, {journey.failed} FAIL. Phase 1-7 checks not yet implemented.",
        flush=True,
    )
    return 1 if journey.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
