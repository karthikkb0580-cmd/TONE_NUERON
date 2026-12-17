"""Validated catalogue and local storage shared by preparation and inference."""
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

ROOT = Path(__file__).resolve().parents[2]


def configured_path(variable: str, default: Path) -> Path:
    path = Path(os.getenv(variable) or default).expanduser()
    return (ROOT / path).resolve()


CATALOGUE_PATH = configured_path("TONE_MODEL_CATALOGUE", ROOT / "config/models.json")
MANIFEST_PATH = configured_path("TONE_MODEL_MANIFEST", ROOT / "model_manifest.json")
HF_HOME = configured_path("HF_HOME", ROOT.parent / ".hf_cache")
HUB_CACHE = configured_path("HF_HUB_CACHE", HF_HOME / "hub")
MODEL_STORAGE = configured_path("TONE_MODEL_STORAGE", HF_HOME / "artifacts")

ALLOWED_FILES = [
    "config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
    "special_tokens_map.json", "added_tokens.json", "vocab.json", "vocab.txt",
    "merges.txt", "bpe.codes", "spm.model", "sentencepiece.bpe.model",
    "README.md", "LICENSE", "LICENSE.*",
]


class ConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ModelSpec(ConfigModel):
    repo: str = Field(pattern=r"^[a-zA-Z0-9_][a-zA-Z0-9_.-]*/[a-zA-Z0-9_][a-zA-Z0-9_.-]*$")
    revision: str = Field(pattern=r"^[a-f0-9]{40}$")
    task: Literal["multilabel", "multiclass", "nli"]
    max_length: PositiveInt
    experimental: bool = False
    enabled: bool = True


class Runtime(ConfigModel):
    device: Literal["cpu", "cuda", "auto"]
    cpu_threads: PositiveInt
    cache_size: PositiveInt
    download_workers: PositiveInt


ModelName = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9_-]*$")]


class Catalogue(ConfigModel):
    runtime: Runtime
    models: dict[ModelName, ModelSpec]

    @model_validator(mode="after")
    def check_names(self):
        if "all" in self.models:
            raise ValueError("'all' is reserved for bulk preparation")
        return self


@lru_cache(maxsize=1)
def read_catalogue() -> Catalogue:
    return Catalogue.model_validate_json(CATALOGUE_PATH.read_text(encoding="utf-8-sig"))


def get_models() -> dict[str, ModelSpec]:
    return {name: spec for name, spec in read_catalogue().models.items() if spec.enabled}


def get_model(name: str) -> ModelSpec:
    spec = read_catalogue().models.get(name)
    if spec is None or not spec.enabled:
        raise ValueError(f"Unknown or disabled model: {name}")
    return spec


def get_runtime() -> Runtime:
    values = read_catalogue().runtime.model_dump()
    for key in values:
        override = os.getenv(f"TONE_ML_{key.upper()}")
        if override is not None:
            values[key] = override if key == "device" else int(override)
    return Runtime.model_validate(values)


def read_manifest() -> dict:
    if not MANIFEST_PATH.exists():
        return {}
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    if not isinstance(manifest, dict) or not all(isinstance(v, dict) for v in manifest.values()):
        raise ValueError("Invalid model manifest")
    return manifest


def model_directory(name: str, storage: str) -> Path:
    spec = get_model(name)
    if storage == "directory":
        return MODEL_STORAGE / name / spec.revision
    if storage == "hub":
        return HUB_CACHE / ("models--" + spec.repo.replace("/", "--")) / "snapshots" / spec.revision
    raise ValueError("Invalid model storage")


def has_artifacts(directory: Path) -> bool:
    def present(filename):
        path = directory / filename
        return path.is_file() and path.stat().st_size > 0

    return (present("config.json") and present("model.safetensors")
            and any(present(f) for f in ("tokenizer.json", "vocab.txt", "spm.model",
                                         "sentencepiece.bpe.model", "vocab.json")))


def resolve_model(name: str, manifest: dict) -> Path:
    spec = get_model(name)
    entry = manifest.get(name, {})
    if (entry.get("status") != "downloaded" or entry.get("format") != "safetensors"
            or entry.get("repo") != spec.repo or entry.get("revision") != spec.revision):
        raise RuntimeError(f"No matching downloaded model: {name}")
    directory = model_directory(name, entry.get("storage", "hub"))
    if not has_artifacts(directory):
        raise RuntimeError(f"Missing local model files: {name}")
    return directory
