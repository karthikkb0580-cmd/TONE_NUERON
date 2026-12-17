from time import perf_counter

from fastapi import HTTPException

from starlette.concurrency import run_in_threadpool

from ..core.model_loader import predict_toxicity
from ..core.pretrained_registry import get_model

from ..schemas.inference import (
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
        model_name=get_model("toxicity").repo,
        processing_time_ms=int(
            (perf_counter() - started) * 1000
        ),
    )
