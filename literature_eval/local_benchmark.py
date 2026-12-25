import argparse
import csv
import json
import time
from pathlib import Path
from collections import Counter

from benchmark import load, input_for, retrieve, evaluate, FIELDS, digest
from local_llm import ollama

ROOT = Path(__file__).resolve().parent

METRICS = (
    "entity", "parameter", "status", "numeric",
    "compatible_unit", "requested_unit", "evidence",
    "clean_abstention", "retrieval_hit", "strict_pass"
)


def run(method, model, top_k):
    corpus = load("corpus")
    cases = load("benchmark")
    rows = []
    models = set()
    start = time.perf_counter()

    for case in cases:
        q = input_for(case)

        context = (
            retrieve(q, corpus, top_k)
            if method == "rag"
            else corpus
        )

        api_error = ""

        try:
            answer, actual_model = ollama(q, context, model)
            models.add(actual_model)
            score = evaluate(case, answer, context)
        except Exception as exc:
            answer = {}
            api_error = type(exc).__name__
            score = evaluate(case, answer, context)
            score["strict_pass"] = False
            score["errors"] = "execution_error;" + score["errors"]

        row = {
            "id": case["id"],
            "question": case["question"],
            "expected_status": case["expected_status"],
            "expected_value": case["expected_value"],
            "expected_unit": case["requested_unit"],
            "expected_chunk": case["evidence_chunk"],
            "context_ids": ";".join(c["id"] for c in context),
            "api_error": api_error
        }

        row.update({
            "predicted_" + k: answer.get(k)
            for k in FIELDS
        })

        row.update(score)
        rows.append(row)

        print(
            case["id"],
            "PASS" if score["strict_pass"] else "FAIL",
            score["errors"],
            api_error,
            flush=True
        )

    metrics = {}

    for metric in METRICS:
        values = [
            r[metric] for r in rows
            if r.get(metric) is not None
        ]

        metrics[metric] = {
            "passed": sum(values),
            "n": len(values),
            "rate": sum(values) / len(values) if values else None
        }

    summary = {
        "method": "ollama_" + method,
        "backend": "ollama_local",
        "model_requested": model,
        "models_returned": sorted(models),
        "top_k": top_k if method == "rag" else None,
        "n": len(rows),
        "runtime_seconds": round(time.perf_counter() - start, 2),
        "corpus_sha256": digest(ROOT / "data/corpus.json"),
        "benchmark_sha256": digest(ROOT / "data/benchmark.json"),
        "harness_sha256": digest(ROOT / "benchmark.py"),
        "adapter_sha256": digest(ROOT / "local_llm.py"),
        "runner_sha256": digest(Path(__file__)),
        "metrics": metrics,
        "execution_errors": sum(bool(r["api_error"]) for r in rows),
        "annotation_status": "draft_needs_human_review",
        "error_counts": dict(Counter(
            e for r in rows
            for e in r["errors"].split(";") if e
        ))
    }

    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    prefix = "ollama_" + method

    with (out / f"{prefix}_cases.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)

    (out / f"{prefix}_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--method", choices=["direct", "rag"], required=True)
    parser.add_argument("--model", default="ministral-3:8b")
    parser.add_argument("--top-k", type=int, default=2)
    args = parser.parse_args()

    if args.top_k < 1:
        parser.error("--top-k must be positive")

    run(args.method, args.model, args.top_k)
