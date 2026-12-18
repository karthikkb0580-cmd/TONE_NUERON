"""Adapter for the existing long-message toxicity contract."""
from typing import Any


def predict(
    name: str,
    text: str,
    hypothesis: str | None = None,
    *,
    chunk_multilabel: bool = False,
) -> dict[str, Any]:
    from .pretrained_engine import predict as engine_predict

    return engine_predict(name, text, hypothesis, chunk_multilabel=chunk_multilabel)


def predict_toxicity(text: str) -> dict[str, float]:
    return predict("toxicity", text, chunk_multilabel=True)["scores"]
