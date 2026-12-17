"""Opt-in integration checks using real local weights. No external requests."""
import os

import pytest

pytestmark = pytest.mark.skipif(
    os.getenv("TONE_TEST_LOCAL_MODELS") != "1", reason="Requires prepared local models"
)


def test_offline_service(monkeypatch):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("ML_SERVICE_API_KEY", "local-test-key")
    from fastapi.testclient import TestClient
    from ml_service.app.main import app
    from ml_service.app.core.pretrained_registry import get_models

    models = get_models()
    with TestClient(app) as client:
        assert client.get("/ready").status_code == 200
        assert client.get("/internal/v1/capabilities").status_code == 401
        assert client.post("/internal/v1/models/toxicity/predict",
                           json={"text": "Hello"}).status_code == 401
        client.headers["x-internal-api-key"] = "local-test-key"
        capabilities = client.get("/internal/v1/capabilities").json()
        assert set(capabilities["local_models"]) == set(models)
        assert "toxicity" in capabilities["available_features"]
        for name, model in models.items():
            path = f"/internal/v1/models/{name}/predict"
            payload = {"text": "Thank you for fixing the issue."}
            if model.task == "nli":
                assert client.post(path, json=payload).status_code == 422
                payload["hypothesis"] = "The issue was resolved."
            response = client.post(path, json=payload)
            assert response.status_code == 200, response.text
            result = response.json()
            assert result["model"] == model.repo and result["revision"] == model.revision
            assert result["calibrated"] is False
            assert all(0 <= score <= 1 for score in result["scores"].values())
            if model.task != "multilabel":
                assert sum(result["scores"].values()) == pytest.approx(1.0)
            print(name, result["prediction"], result["model_score"])

        assert client.post("/internal/v1/models/unknown/predict",
                           json={"text": "Hello"}).status_code == 404
        long_text = "Please check this. " * 170
        assert client.post("/internal/v1/models/toxicity/predict",
                           json={"text": long_text}).status_code == 422

        def toxicity(text):
            response = client.post("/internal/v1/inference",
                                   json={"feature": "toxicity", "text": text})
            assert response.status_code == 200, response.text
            return response.json()["toxicity_score"]

        assert toxicity(long_text + " You are an idiot.") > toxicity(long_text)
