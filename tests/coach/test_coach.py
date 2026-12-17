from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy import func, select

from backend.app.api.auth import get_current_user
from backend.app.coach.generation import TEMPLATES, expire_examples, rewrite
from backend.app.coach.progress import weekly
from backend.app.coach.selection import difficulty, score
from backend.app.coach.settings import RULES
from backend.app.main import app
from backend.app.models.coach import (
    CoachProfile,
    Lesson,
    MistakePattern,
    Progress,
    QuizResult,
    Situation,
    now,
)
from backend.app.schemas.coach import Onboarding
from backend.scripts.demo_coach import SEED, flagged, sandbox


@pytest.fixture
def demo():
    with sandbox() as (client, db, users):
        response = client.post("/coach/onboarding", json=SEED["profiles"][0])
        assert response.status_code == 201
        yield client, db, users


def fix(client, action="accept", index=0):
    response = client.post(
        "/coach/feedback", json=flagged(client, SEED["examples"][index][2], action)
    )
    assert response.status_code == 200, response.text
    return response.json()["lessons"][0]


def submit(client, db, item, wrong=False):
    answers = [
        int(q["answer"]) ^ int(wrong) for q in db.get(Lesson, UUID(item["id"])).quiz
    ]
    return client.post(
        f"/coach/lessons/{item['id']}/complete", json={"answers": answers}
    )


def test_seed_and_templates():
    assert len(SEED["profiles"]) == 3
    assert len(SEED["examples"]) == 20
    for profile in SEED["profiles"]:
        Onboarding.model_validate(profile)
    assert len(TEMPLATES) == 6
    for template in TEMPLATES.values():
        assert all(template[k] for k in ("fix_it", "pattern", "prep"))
        assert len(template["phrases"]) == len(template["avoid"]) == 3


def test_tracking_requires_confirmed_matching_event_and_deduplicates(demo):
    client, _, _ = demo
    decision = flagged(client, SEED["examples"][0][2])
    for change in ({"text": "changed"}, {"confirmed": False}, {"receipt": "invalid"}):
        assert client.post("/coach/feedback", json=decision | change).status_code == 422
    assert client.get("/coach/next-lesson").json() is None
    first = client.post("/coach/feedback", json=decision).json()
    assert (
        client.post("/coach/feedback", json=decision).json()["lessons"][0]["id"]
        == first["lessons"][0]["id"]
    )
    for action in ("override", "edit"):
        fix(client, action)
    data = client.get("/coach/profile").json()
    assert data["patterns"][0]["count"] == 3
    assert data["patterns"][0]["last_seen"]
    assert "demo@example.org" not in str(data)
    assert "[EMAIL]" in first["lessons"][0]["bad_example"]
    assert "answer" not in data["lessons"][0]["quiz"][0]


def test_selection_weights_and_difficulty(monkeypatch):
    assert score(4, 0, True, False)["total"] == 16
    assert score(4, 0, True, True)["total"] == 8
    monkeypatch.setitem(RULES["weights"], "frequency", 4)
    assert score(4, 8, False, False)["total"] == 16
    assert difficulty(1, True, 0, "standard") == (2, "standard")
    assert difficulty(2, False, 0, "short") == (1, "short")
    assert difficulty(3, True, 2, "long") == (3, "short")


def test_selection_weekly_and_prep(demo):
    client, _, _ = demo
    fix(client)
    fix(client, index=1)
    weekly_lesson = client.get("/coach/next-lesson").json()
    assert weekly_lesson["type"] == "pattern"
    assert "2 cases" in weekly_lesson["why"]
    assert weekly_lesson["example_source"] == "masked_draft"
    assert client.get("/coach/next-lesson").json()["id"] == weekly_lesson["id"]
    situation = {
        "date": now().date().isoformat(),
        "type": "client_call",
        "recipient": "supplier",
        "recipient_culture": "prefers concise agendas",
        "pattern": "too_blunt",
        "notes": "Call demo@example.org",
    }
    response = client.post("/coach/situations", json=situation)
    assert response.status_code == 201
    prep = client.get("/coach/next-lesson").json()
    assert prep["type"] == "prep" and prep["score"]["inputs"]["upcoming_match"] == 1
    assert len(prep["phrases"]) == len(prep["avoid"]) == 3
    assert "supplier" in prep["why"] and "[EMAIL]" in prep["notes"]
    assert "prefers concise agendas" in prep["explanation"]
    path = "/coach/situations/" + response.json()["id"]
    assert client.put(path, json=situation | {"recipient": "team"}).status_code == 200
    assert "team" in client.get("/coach/next-lesson").json()["why"]
    assert client.delete(path).status_code == 200


def test_progress_retry_mastery_and_replay(demo):
    client, db, _ = demo
    first = fix(client)
    result = submit(client, db, first, wrong=True).json()
    assert not result["passed"] and result["xp_awarded"] == 0
    assert result["retry"]["better_example"] != first["better_example"]
    assert submit(client, db, first).json()["mastered"] is False
    assert submit(client, db, first).status_code == 409
    second = fix(client)
    assert second["difficulty"] == 2
    assert submit(client, db, second).json()["mastered"] is True
    result = client.get("/coach/summary/weekly").json()
    assert result["xp"] == 20 and result["streak_days"] == 1
    assert result["patterns"][0]["this_week"] == 2


def test_progress_previous_week_and_skip(demo):
    client, db, users = demo
    uid = users[0].id
    client.patch("/coach/profile", json={"preferred_lesson_length": "long"})
    for _ in range(2):
        item = fix(client)
        assert len(item["quiz"]) == 2
        assert (
            client.post(
                f"/coach/lessons/{item['id']}/complete", json={"skip": True}
            ).json()["xp_awarded"]
            == 0
        )
    assert len(fix(client)["quiz"]) == 1
    row = db.scalar(select(Lesson).filter_by(user_id=uid))
    row.created_at = now() - timedelta(weeks=1)
    db.flush()
    counts = weekly(db, uid, now())["patterns"][0]
    assert counts["last_week"] == 1 and counts["this_week"] == 2


def test_fallback_when_provider_is_down_or_invalid():
    profile = Onboarding.model_validate(SEED["profiles"][0])

    class Provider:
        def generate(self, instruction, data):
            assert "[EMAIL]" in data and "private@example.org" not in data
            raise TimeoutError()

    class Invalid:
        def generate(self, instruction, data):
            return '{"not_an_example":true}'

    for provider in (Provider(), Invalid()):
        assert (
            rewrite(
                profile, "too_blunt", "Email private@example.org", "example", provider
            )
            == "example"
        )


def test_tracking_ownership_and_deletion(demo):
    client, db, users = demo
    item = fix(client)
    token = flagged(client, SEED["examples"][0][2])
    app.dependency_overrides[get_current_user] = lambda: users[1]
    assert client.post("/coach/onboarding", json=SEED["profiles"][1]).status_code == 201
    assert client.post("/coach/feedback", json=token).status_code == 422
    assert submit(client, db, item).status_code == 404
    assert client.get("/coach/profile").json()["lessons"] == []
    app.dependency_overrides[get_current_user] = lambda: users[0]
    submit(client, db, item)
    client.post(
        "/coach/situations",
        json={"type": "review", "date": now().date().isoformat(), "recipient": "team"},
    )
    assert client.delete("/coach/profile/data").status_code == 200
    for model in (
        CoachProfile,
        Lesson,
        MistakePattern,
        QuizResult,
        Progress,
        Situation,
    ):
        assert (
            db.scalar(
                select(func.count())
                .select_from(model)
                .where(model.user_id == users[0].id)
            )
            == 0
        )
    assert db.get(CoachProfile, users[1].id)


def test_retention_and_account_deletion(demo):
    client, db, users = demo
    fix(client)
    expire_examples(db, now() + timedelta(days=5))
    db.commit()
    assert client.get("/coach/profile").json()["lessons"][0]["bad_example"] is None
    client.patch("/coach/profile", json={"retention_days": 0})
    assert "[EMAIL]" in fix(client)["bad_example"]
    assert all(
        row["bad_example"] is None
        for row in client.get("/coach/profile").json()["lessons"]
    )
    db.delete(users[0])
    db.commit()
    assert db.scalar(select(func.count()).select_from(Lesson)) == 0


def test_private_example_controls_and_export(demo):
    from backend.app.services.export_service import export_user_data

    client, db, users = demo
    item = fix(client)
    assert "send the report to [EMAIL] today" in item["better_example"]
    path = f"/coach/lessons/{item['id']}/example"
    assert (
        client.patch(path, json={"text": "Contact other@example.org"}).json()["updated"]
        == 1
    )
    exported = export_user_data(db, users[0].id)["coach"]
    assert exported["lessons"][0]["bad_example"] == "Contact [EMAIL]"
    assert "other@example.org" not in str(exported)
    assert client.patch(path, json={"text": None}).status_code == 200
    assert client.get("/coach/profile").json()["lessons"][0]["bad_example"] is None
    pattern_id = exported["patterns"][0]["id"]
    assert client.delete(f"/coach/patterns/{pattern_id}").status_code == 200
    assert client.get("/coach/profile").json()["patterns"] == []


def test_provider_masking_and_structured_response():
    profile = Onboarding.model_validate(SEED["profiles"][0])
    seen = []

    class Provider:
        def generate(self, instruction, data):
            seen.append(data)
            return '{"better_example":"Please email other@example.org."}'

    output = rewrite(
        profile, "too_blunt", "Email private@example.org", "fallback", Provider()
    )
    assert "private@example.org" not in seen[0] and "[EMAIL]" in seen[0]
    assert output == "Please email [EMAIL]."


def test_coach_routes_require_authentication(demo):
    client, _, _ = demo
    app.dependency_overrides.pop(get_current_user)
    assert client.get("/coach/profile").status_code in (401, 403)
    assert client.delete("/coach/profile/data").status_code in (401, 403)
