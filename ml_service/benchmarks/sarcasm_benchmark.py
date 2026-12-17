import argparse
import csv
import json

from pathlib import Path
from collections import Counter
from statistics import mean, median

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

from ml_service.app.core.pretrained_engine import predict
from ml_service.app.core.pretrained_registry import ROOT, get_models


DATASET = ROOT / "data/diagnostics/sarcasm.csv"


def evaluate(expected, predicted):

    return {
        "accuracy": float(accuracy_score(expected, predicted)),
        "precision": float(
            precision_score(expected, predicted, zero_division=0)
        ),
        "recall": float(
            recall_score(expected, predicted, zero_division=0)
        ),
        "macro_f1": float(
            f1_score(
                expected,
                predicted,
                average="macro",
                zero_division=0
            )
        ),
        "confusion_matrix": confusion_matrix(
            expected,
            predicted,
            labels=[0, 1]
        ).tolist()
    }


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=list(get_models()), default="sarcasm")
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--report", type=Path)

    parser.add_argument(
        "--positive-label",
        default=None
    )

    args = parser.parse_args()
    spec = get_models()[args.model]
    if spec.task != "multiclass":
        parser.error("Select a binary classifier")
    report_path = args.report or ROOT / f"reports/{args.model}_diagnostic.json"

    with args.dataset.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows or any(row.get("label") not in {"0", "1"} or not row.get("text", "").strip()
                       for row in rows):
        parser.error("Expected a nonempty CSV with text and binary label columns")

    results = []
    errors = []

    for index, row in enumerate(rows, start=1):

        try:
            result = predict(args.model, row["text"])
            if len(result["scores"]) != 2:
                raise ValueError("Expected exactly two labels")

            results.append({
                "text": row["text"],
                "expected": int(row["label"]),
                "prediction": result["prediction"],
                "score": result["model_score"],
                "scores": result["scores"],
                "latency_ms": result["processing_time_ms"]
            })

            print(
                f"[{index}/{len(rows)}] "
                f"{result['prediction']} "
                f"{result['model_score']:.4f}"
            )

        except Exception as exc:
            errors.append({
                "text": row["text"],
                "error": str(exc)
            })

    if not results:
        raise RuntimeError("No successful predictions")

    distribution = dict(
        Counter(row["prediction"] for row in results)
    )

    report = {
        "dataset_type": "synthetic_diagnostic" if args.dataset.resolve() == DATASET else "external",
        "dataset": args.dataset.name,
        "model": spec.repo,
        "revision": spec.revision,
        "positive_label": args.positive_label,
        "production_validated": False,
        "total_samples": len(rows),
        "successful": len(results),
        "failed": len(errors),
        "coverage": len(results) / len(rows),
        "prediction_distribution": distribution,
        "single_class_prediction": len(distribution) == 1,
        "mean_latency_ms": mean(
            row["latency_ms"] for row in results
        ),
        "median_latency_ms": median(
            row["latency_ms"] for row in results
        ),
        "metrics": None,
        "results": results,
        "errors": errors
    }

    if args.positive_label:

        available_labels = set(results[0]["scores"])

        if args.positive_label not in available_labels:
            raise ValueError("Unknown positive label")

        expected = [
            row["expected"] for row in results
        ]

        predicted = [
            int(row["prediction"] == args.positive_label)
            for row in results
        ]

        report["metrics"] = evaluate(
            expected,
            predicted
        )

    report_path.parent.mkdir(parents=True, exist_ok=True)

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    summary = {
        key: value
        for key, value in report.items()
        if key not in ("results", "errors")
    }

    print("\n" + "=" * 60)
    print(json.dumps(summary, indent=2))
    print("=" * 60)


if __name__ == "__main__":
    main()
