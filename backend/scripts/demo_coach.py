"""Isolated, synthetic Coach walkthrough. Run as a module, never against live data."""

import os
from contextlib import contextmanager
from unittest.mock import patch

import yaml
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.app.api import analysis
from backend.app.api.auth import get_current_user
from backend.app.coach.generation import TEMPLATES
from backend.app.coach.settings import ROOT
from backend.app.core.rate_limit import limiter
from backend.app.database.session import Base, get_db
from backend.app.main import app
from backend.app.models.user import User
from backend.app.schemas.ai import AIResponse

SEED = yaml.safe_load((ROOT / "seed.yaml").read_text(encoding="utf-8"))


@contextmanager
def sandbox():
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )

    @event.listens_for(engine, "connect")
    def foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    with Session(engine, autoflush=False, expire_on_commit=False) as db:
        users = [
            User(
                email=f"demo{i}@example.org",
                username=f"coach{i}",
                password_hash="demo-only",
                is_verified=True,
            )
            for i in range(3)
        ]
        db.add_all(users)
        db.commit()

        async def offline_prediction(data):
            # Only the network dependency is stubbed. Protect still applies its real policy.
            assert "demo@example.org" not in data.text
            return AIResponse(
                feature="toxicity", toxicity_score=0.10, model_name="demo-stub"
            )

        def session():
            try:
                yield db
            finally:
                db.rollback()

        with (
            patch.dict(
                app.dependency_overrides,
                {get_db: session, get_current_user: lambda: users[0]},
            ),
            patch.object(analysis, "call_ml_service", offline_prediction),
            patch.object(limiter, "enabled", False),
            patch.dict(os.environ, COACH_LLM_URL=""),
            TestClient(app) as client,
        ):
            yield client, db, users
    engine.dispose()


def flagged(client, text, action="accept"):
    response = client.post(
        "/api/v1/communication/analyze",
        json={"channel": "email", "text": text, "consent": True},
    )
    response.raise_for_status()
    return {
        "receipt": response.headers["X-Coach-Receipt"],
        "text": text,
        "action": action,
        "confirmed": True,
    }


def main():
    with sandbox() as (client, _, _):
        response = client.post("/coach/onboarding", json=SEED["profiles"][0])
        response.raise_for_status()
        print("Onboarded", response.json()["role"])
        feedback = flagged(client, SEED["examples"][0][2])
        client.post("/coach/feedback", json=feedback).raise_for_status()
        item = client.get("/coach/next-lesson").json()
        print(
            item["type"],
            item["why"],
            item["bad_example"],
            item["better_example"],
            sep="\n",
        )
        answers = [
            q["options"].index(TEMPLATES[item["pattern"]]["better"])
            for q in item["quiz"]
        ]
        result = client.post(
            f"/coach/lessons/{item['id']}/complete", json={"answers": answers}
        )
        result.raise_for_status()
        print("Quiz", result.json())
        print("Weekly summary", client.get("/coach/summary/weekly").json())


if __name__ == "__main__":
    main()
