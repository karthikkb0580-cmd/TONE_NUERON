import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from starlette.concurrency import run_in_threadpool

from app.api.inference import router as inference_router

from app.core.model_loader import (
    load_toxicity_model,
    predict_toxicity,
)

from app.inference.registry import (
    available_features,
    register_handler,
)

from app.inference.toxicity import analyze_toxicity


logger = logging.getLogger("tone_neuron.ml")


@asynccontextmanager
async def lifespan(app: FastAPI):

    try:

        await run_in_threadpool(
            load_toxicity_model
        )

        await run_in_threadpool(
            predict_toxicity,
            "Please review the report.",
        )

        register_handler(
            "toxicity",
            analyze_toxicity,
        )

        logger.info(
            "Toxicity model loaded successfully."
        )

    except Exception:

        logger.exception(
            "Unable to initialize toxicity model."
        )

    yield


app = FastAPI(
    title="Tone Neuron ML Service",
    version="1.1.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
)


app.include_router(inference_router)


@app.get("/health")
def health():

    features = available_features()

    return {
        "status": "healthy",
        "service": "tone-neuron-ml",
        "models_ready": "toxicity" in features,
        "available_features": features,
    }


@app.get("/ready")
def readiness():

    features = available_features()

    if "toxicity" not in features:

        raise HTTPException(
            status_code=503,
            detail="Required model is not ready.",
        )

    return {
        "status": "ready",
        "available_features": features,
    }