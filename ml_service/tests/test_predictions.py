from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from ml_service.app.api import inference
from ml_service.app.core import model_loader, security
from ml_service.app.core.pretrained_registry import get_model
from ml_service.app.inference import registry
from ml_service.app.main import app


@pytest.fixture
def fake_model(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str, bool]]:
    calls: list[tuple[str, str, bool]] = []

    def predict(
        name: str,
        text: str,
        hypothesis: str | None = None,
        *,
        chunk_multilabel: bool = False,
    ) -> dict[str, Any]:
        calls.append((name, text, chunk_multilabel))
        spec = get_model(name)
        if spec.task == "nli" and not hypothesis:
            raise ValueError("A hypothesis is required for NLI")
        if text == "model unavailable":
            raise RuntimeError("fake failure")
        score = 0.91 if "insult" in text else 0.02
        return {
            "scores": {"toxicity": score, "insult": score / 2},
            "model": spec.repo,
            "revision": spec.revision,
            "prediction": "toxicity",
            "model_score": score,
            "calibrated": False,
        }

    monkeypatch.setattr(model_loader, "predict", predict)
    monkeypatch.setattr(inference, "predict", predict)
    return calls


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, fake_model: list) -> Iterator[TestClient]:
    monkeypatch.setattr(
        security.settings, "ML_SERVICE_API_KEY", SecretStr("test-internal-key")
    )
    monkeypatch.setattr(registry, "handlers", {})
    with TestClient(
        app, headers={"X-Internal-API-Key": "test-internal-key"}
    ) as test_client:
        yield test_client


def test_fake_model_adapter_aggregates_scores(fake_model: list) -> None:
    scores = model_loader.predict_toxicity("An insult")
    assert scores["toxicity"] == pytest.approx(0.91)
    assert fake_model[-1] == ("toxicity", "An insult", True)


def test_model_readiness(client: TestClient) -> None:
    assert client.get("/ready").status_code == 200
    assert client.get("/health").json()["models_ready"] is True


def test_toxicity_prediction(client: TestClient, fake_model: list) -> None:
    payload = {"feature": "toxicity", "language": "en", "text": "An insult"}
    response = client.post("/internal/v1/inference", json=payload)
    assert response.status_code == 200
    assert response.json()["toxicity_score"] == pytest.approx(0.91)
    assert response.json()["model_name"] == get_model("toxicity").repo
    assert fake_model[-1] == ("toxicity", "An insult", True)
    payload["text"] = "Thank you for your help."
    assert client.post("/internal/v1/inference", json=payload).json()[
        "toxicity_score"
    ] == pytest.approx(0.02)


def test_model_metadata(client: TestClient, fake_model: list) -> None:
    response = client.post(
        "/internal/v1/models/toxicity/predict", json={"text": "Thank you"}
    )
    assert response.status_code == 200
    assert response.json()["revision"] == get_model("toxicity").revision
    assert fake_model[-1] == ("toxicity", "Thank you", False)


@pytest.mark.parametrize("key", ["", "wrong-key"])
def test_rejects_unauthorized_predictions(client: TestClient, key: str) -> None:
    response = client.post(
        "/internal/v1/inference",
        json={"feature": "toxicity", "text": "hello"},
        headers={"X-Internal-API-Key": key},
    )
    assert response.status_code == 401


def test_validates_requests(client: TestClient) -> None:
    assert (
        client.post(
            "/internal/v1/inference", json={"feature": "toxicity", "text": " "}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/internal/v1/models/not-a-model/predict", json={"text": "hello"}
        ).status_code
        == 404
    )
    assert (
        client.post(
            "/internal/v1/inference", json={"feature": "grammar", "text": "hello"}
        ).status_code
        == 501
    )


def test_prediction_failure_is_sanitized(client: TestClient) -> None:
    response = client.post(
        "/internal/v1/inference",
        json={"feature": "toxicity", "text": "model unavailable"},
    )
    assert response.status_code == 503
    assert response.json() == {"detail": "Toxicity inference is unavailable."}
    response = client.post(
        "/internal/v1/models/toxicity/predict", json={"text": "model unavailable"}
    )
    assert response.status_code == 503
    assert "fake failure" not in response.text


def test_startup_reports_missing_model(monkeypatch: pytest.MonkeyPatch) -> None:
    def unavailable(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("Fake model load failure")

    monkeypatch.setattr(model_loader, "predict", unavailable)
    monkeypatch.setattr(registry, "handlers", {})
    with TestClient(app) as client:
        assert client.get("/ready").status_code == 503
        assert client.get("/health").json()["models_ready"] is False
