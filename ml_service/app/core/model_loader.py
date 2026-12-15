import os

from functools import lru_cache
from threading import Lock


MODEL_NAME = "unitary/toxic-bert"

MODEL_REVISION = "4d6c22e"

INFERENCE_LOCK = Lock()


@lru_cache(maxsize=1)
def load_toxicity_model():

    import torch

    from transformers import (
        AutoTokenizer,
        AutoModelForSequenceClassification,
    )

    torch.set_num_threads(
        max(
            1,
            min(
                4,
                os.cpu_count() or 1,
            ),
        )
    )

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        revision=MODEL_REVISION,
        trust_remote_code=False,
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        revision=MODEL_REVISION,
        trust_remote_code=False,
        use_safetensors=True,
    )

    model.to("cpu")

    model.eval()

    return tokenizer, model


def predict_toxicity(text: str) -> dict[str, float]:

    import torch

    tokenizer, model = load_toxicity_model()

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False,
    )

    scores = {}

    chunk_size = (
        model.config.max_position_embeddings
        - tokenizer.num_special_tokens_to_add(pair=False)
    )

    for start in range(
        0,
        len(token_ids),
        chunk_size,
    ):

        chunk = token_ids[
            start:start + chunk_size
        ]

        inputs = tokenizer.prepare_for_model(
            chunk,
            return_tensors="pt",
            return_attention_mask=True,
        )

        with INFERENCE_LOCK:

            with torch.inference_mode():

                logits = model(**inputs).logits

                probabilities = torch.sigmoid(
                    logits
                )[0].tolist()

        for index, probability in enumerate(
            probabilities
        ):

            label = model.config.id2label[index]

            scores[label] = max(
                scores.get(label, 0.0),
                float(probability),
            )

    if not scores:

        raise ValueError(
            "No analyzable text tokens."
        )

    return scores