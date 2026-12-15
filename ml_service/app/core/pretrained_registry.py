from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    repo: str
    revision: str
    task: str
    max_length: int
    experimental: bool = False


MODELS = {
    "toxicity": ModelSpec(
        "unitary/toxic-bert",
        "4d6c22e74ba2fdd26bc4f7238f50766b045a0d94",
        "multilabel",
        512,
    ),
    "sarcasm": ModelSpec(
        "surrey-nlp/bertweet-base-finetuned-SARC-combined-DS",
        "bea5c1db0638594841de9aa6811ba480b225b880",
        "multiclass",
        128,
        True,
    ),
    "irony": ModelSpec(
        "cardiffnlp/twitter-roberta-base-irony",
        "0afc3e5d9e3a7c01e5bb4a52605abad22cae3c7e",
        "multiclass",
        512,
        True,
    ),
    "sentiment": ModelSpec(
        "cardiffnlp/twitter-roberta-base-sentiment-latest",
        "b995b77f45ae7ed76649b47d04952ec8be9f3591",
        "multiclass",
        512,
        True,
    ),
    "emotion": ModelSpec(
        "SamLowe/roberta-base-go_emotions",
        "d75048347613a25d77de8cf6412eaae9fa7b26be",
        "multilabel",
        512,
    ),
    "context": ModelSpec(
        "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
        "6f5cf0a2b59cabb106aca4c287eed12e357e90eb",
        "nli",
        512,
    ),
}


SARCASM_ALTERNATIVE = ModelSpec(
    "vyshnav112233/distilbert-base-sarcasm",
    "main",
    "multiclass",
    64,
    True,
)


ALLOWED_FILES = [
    "config.json",
    "model.safetensors",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "added_tokens.json",
    "vocab.json",
    "vocab.txt",
    "merges.txt",
    "bpe.codes",
    "spm.model",
    "sentencepiece.bpe.model",
    "README.md",
    "LICENSE",
    "LICENSE.*",
]


def get_model(name):
    if name not in MODELS:
        raise ValueError(f"Unknown model: {name}")

    return MODELS[name]
