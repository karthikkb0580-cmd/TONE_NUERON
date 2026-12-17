"""Check pinned public repositories and optionally stage their safetensors locally."""
import argparse
import hashlib
import json
from tempfile import NamedTemporaryFile
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download

from ml_service.app.core.pretrained_registry import (
    ALLOWED_FILES, HUB_CACHE, MANIFEST_PATH, get_models, get_runtime,
    has_artifacts, model_directory, read_manifest,
)


def save_manifest(manifest):
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=MANIFEST_PATH.parent,
                            suffix=".tmp", delete=False) as file:
        json.dump(manifest, file, indent=2)
        file.write("\n")
    Path(file.name).replace(MANIFEST_PATH)


def verify_model(api, spec):
    info = api.model_info(spec.repo, revision=spec.revision, token=False, files_metadata=True)
    if info.sha != spec.revision:
        raise RuntimeError("Model revision mismatch")
    files = {item.rfilename: item for item in info.siblings or []}
    if not {"config.json", "model.safetensors"} <= files.keys():
        raise RuntimeError("Required model artifacts unavailable")
    weights = files["model.safetensors"]
    entry = {
        **spec.model_dump(exclude={"enabled"}),
        "format": "safetensors",
        "license": [tag.removeprefix("license:") for tag in info.tags or []
                    if tag.startswith("license:")] or ["unverified"],
        "production_approved": False,
        "status": "verified",
    }
    if weights.lfs:
        entry["weights_sha256"] = weights.lfs.sha256
    return entry


def check_download(directory, entry):
    if not has_artifacts(directory):
        raise RuntimeError("Incomplete model or tokenizer download")
    if "weights_sha256" in entry:
        with (directory / "model.safetensors").open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != entry["weights_sha256"]:
                raise RuntimeError("Weights checksum mismatch")


def prepare(names, download):
    models = get_models()
    runtime = get_runtime()
    manifest = read_manifest()
    api = HfApi()
    failures = 0
    for name in names:
        spec = models[name]
        try:
            entry = verify_model(api, spec)
            # Reuse complete pinned snapshots, including those from the old Hub loader.
            for storage in ("directory", "hub"):
                directory = model_directory(name, storage)
                if has_artifacts(directory):
                    check_download(directory, entry)
                    entry.update(status="downloaded", storage=storage)
                    break
            else:
                if download:
                    directory = model_directory(name, "directory")
                    snapshot_download(
                        repo_id=spec.repo, revision=spec.revision, token=False,
                        local_dir=directory, cache_dir=HUB_CACHE, allow_patterns=ALLOWED_FILES,
                        max_workers=runtime.download_workers,
                    )
                    check_download(directory, entry)
                    entry.update(status="downloaded", storage="directory")

            save_manifest({**manifest, name: entry})
            manifest[name] = entry
            print(f"{name}: {entry['status']} ({spec.repo} @ {spec.revision})")
        except Exception as exc:
            # Never overwrite a working manifest entry with a transient error.
            failures += 1
            print(f"{name}: FAILED: {type(exc).__name__}: {exc}")

    print(f"Successful: {len(names) - failures}/{len(names)}")
    return failures


def main():
    models = get_models()
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["all", *models], default="all")
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    names = list(models) if args.model == "all" else [args.model]
    raise SystemExit(int(bool(prepare(names, args.download))))


if __name__ == "__main__":
    main()
