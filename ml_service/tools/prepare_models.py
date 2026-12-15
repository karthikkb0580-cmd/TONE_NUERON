import argparse
import json
import re

from pathlib import Path

from huggingface_hub import HfApi, snapshot_download

from ml_service.app.core.pretrained_registry import (
    MODELS,
    SARCASM_ALTERNATIVE,
    ALLOWED_FILES,
)


MANIFEST = Path("ml_service/model_manifest.json")


def verify_model(spec):

    api = HfApi()

    info = api.model_info(
        repo_id=spec.repo,
        revision=spec.revision,
        token=False,
    )

    revision = info.sha or ""

    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise RuntimeError("Invalid model revision")

    if spec.revision != "main" and revision != spec.revision:
        raise RuntimeError("Model revision mismatch")

    files = {
        item.rfilename
        for item in info.siblings or []
    }

    if "model.safetensors" not in files:
        raise RuntimeError("Safetensors weights unavailable")

    licenses = [
        tag.removeprefix("license:")
        for tag in info.tags or []
        if tag.startswith("license:")
    ]

    return {
        "repo": spec.repo,
        "revision": revision,
        "task": spec.task,
        "max_length": spec.max_length,
        "format": "safetensors",
        "experimental": spec.experimental,
        "license": licenses or ["unverified"],
        "production_approved": False,
        "status": "verified",
    }


def save_manifest(manifest):

    temp = MANIFEST.with_suffix(".tmp")

    temp.write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )

    temp.replace(MANIFEST)


def prepare(names, download, alternative):

    manifest = {}

    if MANIFEST.exists():
        manifest = json.loads(
            MANIFEST.read_text(encoding="utf-8-sig")
        )

    failures = 0

    for name in names:

        spec = MODELS[name]

        if name == "sarcasm" and alternative:
            spec = SARCASM_ALTERNATIVE

        print(f"\nPreparing {name.upper()}")
        print(f"Repository: {spec.repo}")

        try:

            entry = verify_model(spec)

            if download:

                snapshot_download(
                    repo_id=entry["repo"],
                    revision=entry["revision"],
                    allow_patterns=ALLOWED_FILES,
                    token=False,
                    max_workers=2,
                )

                entry["status"] = "downloaded"

            else:

                previous = manifest.get(name, {})

                if (
                    previous.get("revision") == entry["revision"]
                    and previous.get("repo") == entry["repo"]
                    and previous.get("status") == "downloaded"
                ):
                    entry["status"] = "downloaded"

            manifest[name] = entry

            print(f"Status: {entry['status']}")
            print(f"Revision: {entry['revision']}")
            print(f"License: {entry['license']}")

        except Exception as exc:

            failures += 1

            manifest[name] = {
                "repo": spec.repo,
                "status": "failed",
                "error": str(exc),
            }

            print(f"FAILED: {exc}")

        save_manifest(manifest)

    print("\n" + "=" * 55)
    print(f"Successful: {len(names) - failures}/{len(names)}")
    print(f"Failed: {failures}")
    print("=" * 55)

    return failures


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--model",
        choices=["all", *MODELS],
        default="all",
    )

    parser.add_argument(
        "--download",
        action="store_true",
    )

    parser.add_argument(
        "--alternative-sarcasm",
        action="store_true",
    )

    args = parser.parse_args()

    names = (
        list(MODELS)
        if args.model == "all"
        else [args.model]
    )

    raise SystemExit(
        1 if prepare(
            names,
            args.download,
            args.alternative_sarcasm,
        ) else 0
    )


if __name__ == "__main__":
    main()
