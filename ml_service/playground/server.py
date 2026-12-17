"""Local-only diagnostic UI. Run from the repository root using the backend venv."""

import json
from pathlib import Path
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend.app.core.ml_config import ml_settings
from backend.app.intelligence.orchestrator import analyze_communication
from backend.app.intelligence.privacy_guard import mask_pii
from backend.app.intelligence.risk_engine import load_policy
from backend.app.schemas.ai import AIResponse
from backend.app.schemas.communication import CommunicationRequest

HERE = Path(__file__).resolve().parent
STATIC = HERE / "ui"
REPORT = HERE.parent / "reports/playground.json"
SERVICE = "http://127.0.0.1:8001"
HEADERS = {"X-Internal-API-Key": ml_settings.ML_SERVICE_API_KEY.get_secret_value()}
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.mount("/ui", StaticFiles(directory=STATIC), name="ui")


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.method == "POST" and (
        request.headers.get("origin", "").rstrip("/")
        != str(request.base_url).rstrip("/")
        or request.headers.get("content-type", "").split(";")[0] != "application/json"
    ):
        return JSONResponse({"detail": "Use the local playground."}, status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; "
        "base-uri 'none'; form-action 'none'; object-src 'none'"
    )
    return response


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


def ml_client():
    return httpx.AsyncClient(
        base_url=SERVICE, headers=HEADERS, trust_env=False, timeout=60
    )


@app.get("/status")
async def status():
    try:
        async with ml_client() as client:
            ready = await client.get("/ready")
            response = await client.get("/internal/v1/capabilities")
            response.raise_for_status()
            return {
                "ready": ready.is_success,
                "models": response.json()["local_models"],
                "thresholds": load_policy()["thresholds"],
            }
    except (httpx.HTTPError, KeyError, ValueError):
        raise HTTPException(503, "Local model service unavailable.") from None


@app.get("/benchmark")
def benchmark():
    if not REPORT.exists():
        raise HTTPException(404, "No evaluation report yet.")
    return json.loads(REPORT.read_text(encoding="utf-8"))


class Draft(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    text: str = Field(min_length=1, max_length=2000)
    hypothesis: str | None = Field(default=None, min_length=1, max_length=500)


@app.post("/check/{name}")
async def check(name: str, draft: Draft):
    if not name.isascii() or not name.replace("_", "").replace("-", "").isalnum():
        raise HTTPException(404, "Unknown model.")
    text = mask_pii(draft.text)
    payload = {"text": text.masked_text}
    if draft.hypothesis:
        payload["hypothesis"] = mask_pii(draft.hypothesis).masked_text
    try:
        async with ml_client() as client:
            if name == "protect":

                async def infer(data):
                    response = await client.post(
                        "/internal/v1/inference", json=data.model_dump(mode="json")
                    )
                    response.raise_for_status()
                    return AIResponse.model_validate(response.json())

                return await analyze_communication(
                    uuid4(), CommunicationRequest(text=draft.text, consent=True), infer
                )
            response = await client.post(
                f"/internal/v1/models/{name}/predict", json=payload
            )
            if response.status_code == 422:
                raise HTTPException(422, "Check the input length and context claim.")
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError:
        raise HTTPException(503, "Local model unavailable.") from None
