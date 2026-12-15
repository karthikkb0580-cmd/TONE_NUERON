import json
import math
import os

from pathlib import Path
from functools import lru_cache
from threading import RLock
from time import perf_counter

import torch

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
)


MANIFEST = Path("ml_service/model_manifest.json")

LOCK = RLock()


def get_entry(name):

    manifest = json.loads(
        MANIFEST.read_text(encoding="utf-8-sig")
    )

    entry = manifest.get(name)

    if not entry:
        raise RuntimeError(f"Model not registered: {name}")

    if entry["status"] != "downloaded":
        raise RuntimeError(f"Model not downloaded: {name}")

    if entry["format"] != "safetensors":
        raise RuntimeError("Unsupported weight format")

    return entry


@lru_cache(maxsize=1)
def load_model(repo, revision):

    torch.set_num_threads(
        min(4, os.cpu_count() or 1)
    )

    tokenizer = AutoTokenizer.from_pretrained(
        repo,
        revision=revision,
        local_files_only=True,
        trust_remote_code=False,
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        repo,
        revision=revision,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
    )

    model.to("cpu")

    model.eval()

    return tokenizer, model


def activate_logits(logits, task):

    if task == "multilabel":
        return torch.sigmoid(logits)

    if task in ("multiclass", "nli"):
        return torch.softmax(logits, dim=-1)

    raise ValueError(f"Unknown task: {task}")


def predict(name, text, hypothesis=None):

    text = text.strip()

    if not text:
        raise ValueError("Empty text")

    entry = get_entry(name)

    task = entry["task"]

    if task == "nli" and not hypothesis:
        raise ValueError("Context model requires a hypothesis")

    if task != "nli" and hypothesis is not None:
        raise ValueError("Unexpected hypothesis")

    started = perf_counter()

    with LOCK:

        tokenizer, model = load_model(
            entry["repo"],
            entry["revision"],
        )

        inputs = tokenizer(
            text,
            text_pair=hypothesis,
            truncation=False,
            return_tensors="pt",
        )

        if inputs["input_ids"].shape[-1] > entry["max_length"]:
            raise ValueError("Input exceeds model token limit")

        with torch.inference_mode():

            logits = model(**inputs).logits

            probabilities = activate_logits(
                logits,
                task,
            )[0].tolist()

        scores = {
            str(model.config.id2label[index]).lower(): float(value)
            for index, value in enumerate(probabilities)
        }

    if not scores or not all(
        math.isfinite(value) and 0 <= value <= 1
        for value in scores.values()
    ):
        raise RuntimeError("Invalid prediction scores")

    scores = dict(
        sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True,
        )
    )

    top_label = next(iter(scores))

    return {
        "feature": name,
        "model": entry["repo"],
        "revision": entry["revision"],
        "task": task,
        "prediction": top_label,
        "model_score": round(scores[top_label], 6),
        "scores": {
            label: round(value, 6)
            for label, value in scores.items()
        },
        "calibrated": False,
        "experimental": entry["experimental"],
        "processing_time_ms": round(
            (perf_counter() - started) * 1000,
            2,
        ),
    }
