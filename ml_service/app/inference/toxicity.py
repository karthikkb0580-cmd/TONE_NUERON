from time import perf_counter

from fastapi import HTTPException

from starlette.concurrency import run_in_threadpool

from app.core.model_loader import (
    MODEL_NAME,
    predict_toxicity,
)

from app.schemas.inference import (
    MLRequest,
    AIResponse,
)


async def analyze_toxicity(
    data: MLRequest,
) -> AIResponse:

    if data.language not in (
        None,
        "en",
    ):

        raise HTTPException(
            status_code=422,
            detail="Only English inference is currently supported.",
        )

    started = perf_counter()

    try:

        scores = await run_in_threadpool(
            predict_toxicity,
            data.text,
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Toxicity inference is unavailable.",
        ) from None

    toxicity = max(
        scores.values()
    )

    return AIResponse(
        feature=data.feature,
        detected_language=data.language,
        toxicity_score=round(toxicity, 4),
        confidence=None,
        model_name=MODEL_NAME,
        processing_time_ms=int(
            (perf_counter() - started) * 1000
        ),
    )