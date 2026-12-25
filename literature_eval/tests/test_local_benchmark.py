import csv
import json
import shutil

import pytest

import benchmark
import local_benchmark as lb


@pytest.mark.parametrize("method,context_size", [
    ("direct", 7),
    ("rag", 2)
])
def test_local_benchmark_export(
    tmp_path, monkeypatch, method, context_size
):
    shutil.copytree(lb.ROOT / "data", tmp_path / "data")

    for name in ["benchmark.py", "local_llm.py"]:
        shutil.copy(lb.ROOT / name, tmp_path / name)

    monkeypatch.setattr(lb, "ROOT", tmp_path)

    def fake_ollama(q, context, model):
        return benchmark.baseline(q, context), "offline-test"

    monkeypatch.setattr(lb, "ollama", fake_ollama)

    lb.run(method, "offline-test", 2)

    prefix = f"ollama_{method}"
    results = tmp_path / "results"

    with (results / f"{prefix}_cases.csv").open() as f:
        rows = list(csv.DictReader(f))

    summary = json.loads(
        (results / f"{prefix}_summary.json").read_text()
    )

    assert len(rows) == 30
    assert "clean_abstention" in rows[0]
    assert summary["n"] == 30
    assert summary["execution_errors"] == 0
    assert summary["metrics"]["clean_abstention"]["n"] == 5

    assert all(
        len(row["context_ids"].split(";")) == context_size
        for row in rows
    )
