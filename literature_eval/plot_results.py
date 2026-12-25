import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)

methods = ["baseline", "ollama_direct", "ollama_rag"]
labels = ["Rule-based", "LLM Direct", "LLM + RAG"]
colors = ["#64748b", "#2563eb", "#059669"]

results = [
    json.loads(
        (ROOT / "results" / f"{m}_summary.json").read_text()
    )
    for m in methods
]

for key in ["corpus_sha256", "benchmark_sha256", "harness_sha256"]:
    assert len({r[key] for r in results}) == 1, key

metrics = [
    ("numeric", "Numerical\naccuracy"),
    ("requested_unit", "Unit\naccuracy"),
    ("entity", "Entity\nconsistency"),
    ("evidence", "Evidence\nfidelity"),
    ("clean_abstention", "Clean\nabstention"),
    ("strict_pass", "Strict\npass")
]

x = np.arange(len(metrics))
width = 0.25

fig, ax = plt.subplots(figsize=(12, 6))

for i, result in enumerate(results):
    values = [
        result["metrics"][key]["rate"] * 100
        for key, _ in metrics
    ]

    bars = ax.bar(
        x + (i - 1) * width,
        values,
        width,
        label=labels[i],
        color=colors[i]
    )

    ax.bar_label(
        bars,
        fmt="%.1f",
        padding=3,
        fontsize=8
    )

ax.set_xticks(x, [label for _, label in metrics])
ax.set_ylim(0, 115)
ax.set_ylabel("Pass rate (%)")
ax.set_title("WindLit-QA: Scientific Extraction Benchmark")
ax.legend(loc="upper center", ncol=3, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.15)
ax.set_axisbelow(True)

fig.text(
    0.5, 0.01,
    "Exploratory benchmark: 30 cases; draft annotations.",
    ha="center",
    fontsize=9
)

fig.tight_layout(rect=[0, 0.05, 1, 1])
fig.savefig(OUT / "benchmark_comparison.png", dpi=180)
plt.close(fig)

errors = [
    "entity", "evidence", "numeric", "status",
    "compatible_unit", "requested_unit", "clean_abstention"
]

fig, ax = plt.subplots(figsize=(10, 6))
y = np.arange(len(errors))

for i, result in enumerate(results):
    values = [
        result["error_counts"].get(e, 0)
        for e in errors
    ]

    ax.barh(
        y + (i - 1) * width,
        values,
        width,
        color=colors[i],
        label=labels[i]
    )

ax.set_yticks(y, [e.replace("_", " ").title() for e in errors])
ax.invert_yaxis()
ax.set_xlabel("Number of failures")
ax.set_title("WindLit-QA: Failure Mode Analysis")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout()
fig.savefig(OUT / "error_counts.png", dpi=180)
plt.close(fig)

print("Scientific figures generated successfully.")
