"""Exercise the local inference API. Only public dataset queries leave this machine."""

import csv
import json
from collections import Counter
from datetime import datetime, timezone, UTC
from pathlib import Path

import httpx
import yaml

from ml_service.app.core.config import settings

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".hf_cache" / "test_splits"
REPORT = ROOT / "ml_service/reports/playground.json"
DATA = {
    "sentiment": ("cardiffnlp/tweet_eval", "sentiment"),
    "irony": ("cardiffnlp/tweet_eval", "irony"),
    "emotion": ("google-research-datasets/go_emotions", "simplified"),
    "context": ("stanfordnlp/snli", "plain_text"),
    "toxicity": ("google/civil_comments", "default"),
}
POLICY = yaml.safe_load(
    (ROOT / "backend/app/intelligence/configs/policy.yaml").read_text()
)
THRESHOLD = POLICY["thresholds"]["toxicity_medium"]


def samples(name):
    if name == "sarcasm":
        path = ROOT / "ml_service/data/diagnostics/sarcasm.csv"
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                yield {"text": row["text"]}, ["label_" + row["label"]]
        return
    dataset, config = DATA[name]
    CACHE.mkdir(exist_ok=True, parents=True)
    for offset in (0, 100, 200):
        path = CACHE / f"{name}-{offset}.json"
        if not path.exists():
            response = httpx.get(
                "https://datasets-server.huggingface.co/rows",
                params={
                    "dataset": dataset,
                    "config": config,
                    "split": "test",
                    "offset": offset,
                    "length": 100,
                },
                timeout=45,
                follow_redirects=True,
            )
            response.raise_for_status()
            payload = response.json()
            if len(payload["rows"]) != 100:
                raise ValueError("Incomplete test page")
            path.write_bytes(response.content)
        page = json.loads(path.read_bytes())
        features = {f["name"]: f["type"] for f in page["features"]}
        for entry in page["rows"]:
            row = entry["row"]
            if row.get("label") == -1 or entry.get("truncated_cells"):
                yield None, None
                continue
            inputs = {"text": row.get("text", row.get("premise"))}
            if name == "context":
                inputs["hypothesis"] = row["hypothesis"]
            if name == "emotion":
                labels = [
                    features["labels"]["feature"]["names"][i] for i in row["labels"]
                ]
            elif name == "toxicity":
                labels = ["flagged" if row["toxicity"] >= 0.5 else "clear"]
            else:
                labels = [features["label"]["names"][row["label"]]]
            yield inputs, labels


def evaluate(client, name):
    confusion = Counter()
    expected, predictions = Counter(), Counter()
    correct = skipped = failed = total = tp = fp = fn = 0
    revision = None
    for payload, labels in samples(name):
        if not payload:
            skipped += 1
            continue
        response = client.post(f"/internal/v1/models/{name}/predict", json=payload)
        if response.status_code in (422, 503):
            failed += 1
            continue
        response.raise_for_status()
        output = response.json()
        revision = output["revision"]
        predicted = output["prediction"]
        if name == "toxicity":
            predicted = (
                "flagged" if max(output["scores"].values()) >= THRESHOLD else "clear"
            )
        if name == "emotion":
            hits = {k for k, v in output["scores"].items() if v >= 0.5}
            tp += len(hits.intersection(labels))
            fp += len(hits.difference(labels))
            fn += len(set(labels).difference(hits))
        else:
            confusion[f"{labels[0]} -> {predicted}"] += 1
        total += 1
        correct += predicted in labels
        expected.update(labels)
        predictions[predicted] += 1
    if not total:
        raise RuntimeError(f"No predictions for {name}")
    result = {
        "dataset": DATA[name][0] if name in DATA else "Local synthetic examples",
        "revision": revision,
        "total": total,
        "skipped": skipped,
        "failed": failed,
        "expected": expected,
        "predictions": predictions,
        "confusion": confusion,
        "correct": correct,
        "accuracy": correct / total,
        "majority": max(expected.values()) / total,
    }
    if name == "sarcasm":
        result.update(
            accuracy=None,
            correct=None,
            label_mapping_verified=False,
            correct_if_label_1_positive=correct,
            correct_if_label_0_positive=total - correct,
        )
    if name == "toxicity":
        result["threshold"] = THRESHOLD
    if name == "emotion":
        result["micro_f1"] = 2 * tp / max(1, 2 * tp + fp + fn)
    return result


def main():
    report = {"started": datetime.now(UTC).isoformat(), "models": {}}
    headers = {"X-Internal-API-Key": settings.ML_SERVICE_API_KEY.get_secret_value()}
    with httpx.Client(
        base_url="http://127.0.0.1:8001", headers=headers, trust_env=False, timeout=60
    ) as client:
        client.get("/ready").raise_for_status()
        for name in [*DATA, "sarcasm"]:
            result = evaluate(client, name)
            report["models"][name] = result
            print(
                name,
                result["correct"],
                result["total"],
                result["failed"],
                result["skipped"],
                flush=True,
            )
            REPORT.parent.mkdir(exist_ok=True)
            temp = REPORT.with_suffix(".tmp")
            temp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            temp.replace(REPORT)


if __name__ == "__main__":
    main()
