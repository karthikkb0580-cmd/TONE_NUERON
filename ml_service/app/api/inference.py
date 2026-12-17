from fastapi import APIRouter, Depends, HTTPException

from ..core.security import verify_internal_api_key
from ..core.pretrained_engine import predict
from ..core.pretrained_registry import get_models, read_manifest, resolve_model
from ..schemas.inference import MLRequest, AIResponse, ModelRequest
from ..inference.registry import (
    get_handler,
    available_features,
)


router = APIRouter(
    prefix="/internal/v1",
    dependencies=[Depends(verify_internal_api_key)],
)


@router.post(
    "/inference",
    response_model=AIResponse,
)
async def inference(data: MLRequest):

    handler = get_handler(data.feature)

    if handler is None:

        raise HTTPException(
            status_code=501,
            detail="Requested model is not implemented yet.",
        )

    return await handler(data)


@router.get("/capabilities")
def capabilities():
    manifest = read_manifest()
    models = {}
    for name, spec in get_models().items():
        try:
            resolve_model(name, manifest)
        except (RuntimeError, ValueError, OSError):
            continue
        models[name] = {"task": spec.task, "experimental": spec.experimental,
                        "max_length": spec.max_length, "revision": spec.revision}
    return {
        "available_features": available_features(),
        "local_models": models,
    }


@router.post("/models/{name}/predict")
def model_prediction(name: str, data: ModelRequest):
    if name not in get_models():
        raise HTTPException(status_code=404, detail="Unknown or disabled model.")
    try:
        return predict(name, data.text, data.hypothesis)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    except (RuntimeError, OSError):
        raise HTTPException(status_code=503, detail="Model unavailable.") from None
