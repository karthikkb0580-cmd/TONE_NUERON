"""Offline sequence classification using the configured, pinned models."""
import math
from functools import lru_cache
from threading import RLock
from time import perf_counter

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from .pretrained_registry import get_model, get_runtime, read_manifest, resolve_model

LOCK = RLock()
RUNTIME = get_runtime()


def resolve_device():
    device = RUNTIME.device
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable")
    return device


@lru_cache(maxsize=RUNTIME.cache_size)
def load_model(directory):
    torch.set_num_threads(RUNTIME.cpu_threads)
    device = resolve_device()
    options = {"local_files_only": True, "trust_remote_code": False}
    tokenizer = AutoTokenizer.from_pretrained(str(directory), **options)
    model = AutoModelForSequenceClassification.from_pretrained(
        str(directory), use_safetensors=True, **options
    )
    model.to(device)
    model.eval()
    return tokenizer, model, device


def activate_logits(logits, task):
    if task == "multilabel":
        return torch.sigmoid(logits)
    if task in ("multiclass", "nli"):
        return torch.softmax(logits, dim=-1)
    raise ValueError("Unsupported model task")


def _score(model, inputs, task, device):
    inputs = {key: value.to(device) for key, value in inputs.items()}
    with torch.inference_mode():
        probabilities = activate_logits(model(**inputs).logits, task)[0].cpu().tolist()
    scores = {
        str(model.config.id2label[index]).lower(): float(value)
        for index, value in enumerate(probabilities)
    }
    if (not scores or len(scores) != len(probabilities)
            or not all(math.isfinite(v) and 0 <= v <= 1 for v in scores.values())):
        raise RuntimeError("Invalid prediction scores")
    return scores


def _chunk_scores(tokenizer, model, device, text, limit):
    # Preserve the legacy toxicity endpoint's maximum per label over all chunks.
    size = limit - tokenizer.num_special_tokens_to_add(pair=False)
    ids = tokenizer.encode(text, add_special_tokens=False, verbose=False)
    if size < 1 or not ids:
        raise ValueError("No analyzable tokens within the configured limit")
    scores = {}
    for start in range(0, len(ids), size):
        inputs = tokenizer.prepare_for_model(
            ids[start:start + size], return_tensors="pt", return_attention_mask=True,
            prepend_batch_axis=True,
        )
        for label, score in _score(model, inputs, "multilabel", device).items():
            scores[label] = max(scores.get(label, 0.0), score)
    return scores


def predict(name, text, hypothesis=None, *, chunk_multilabel=False):
    started = perf_counter()
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text is required")
    spec = get_model(name)
    if spec.task == "nli":
        if not isinstance(hypothesis, str) or not hypothesis.strip():
            raise ValueError("A hypothesis is required for NLI")
        hypothesis = hypothesis.strip()
    elif hypothesis is not None:
        raise ValueError("Unexpected hypothesis")
    if chunk_multilabel and spec.task != "multilabel":
        raise ValueError("Chunk aggregation requires a multilabel model")

    directory = resolve_model(name, read_manifest())
    with LOCK:
        tokenizer, model, device = load_model(directory)
        limit = min(spec.max_length, tokenizer.model_max_length,
                    getattr(model.config, "max_position_embeddings", spec.max_length))
        if chunk_multilabel:
            scores = _chunk_scores(tokenizer, model, device, text.strip(), limit)
        else:
            inputs = tokenizer(text.strip(), text_pair=hypothesis,
                               truncation=False, return_tensors="pt")
            if inputs["input_ids"].shape[-1] > limit:
                raise ValueError("Input exceeds model token limit")
            scores = _score(model, inputs, spec.task, device)

    scores = dict(sorted(scores.items(), key=lambda item: item[1], reverse=True))
    prediction = next(iter(scores))
    return {
        "feature": name,
        "model": spec.repo,
        "revision": spec.revision,
        "task": spec.task,
        "prediction": prediction,
        "model_score": scores[prediction],
        "scores": scores,
        "calibrated": False,
        "experimental": spec.experimental,
        "device": device,
        "processing_time_ms": round((perf_counter() - started) * 1000, 2),
    }
