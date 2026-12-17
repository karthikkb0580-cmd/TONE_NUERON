"""Adapter for the existing long-message toxicity contract."""
from .pretrained_engine import predict


def predict_toxicity(text: str) -> dict[str, float]:
    return predict("toxicity", text, chunk_multilabel=True)["scores"]
