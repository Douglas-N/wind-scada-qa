# WindLit-QA
## LLM-Assisted Scientific Information Extraction and Data Quality Evaluation for Wind Energy

An exploratory scientific LLM evaluation project developed as
an extension of [Wind SCADA QA](https://github.com/Douglas-N/wind-scada-qa).

WindLit-QA investigates how scientific literature can be
converted into structured, traceable physical parameters
using language models, information retrieval and automated
quality assessment.

## Research question

Can a locally deployed LLM extract scientifically accurate
values, physical units and supporting evidence, while
recognising when the requested information is absent from
the supplied context?

## Experimental results

| Metric | Rule-based baseline | LLM Direct | LLM + RAG |
|---|---:|---:|---:|
| Numerical accuracy | 20/25 (80%) | 25/25 (100%) | 24/25 (96%) |
| Requested unit accuracy | 20/25 (80%) | 25/25 (100%) | 25/25 (100%) |
| Entity consistency | 30/30 (100%) | 19/30 (63.3%) | 30/30 (100%) |
| Parameter consistency | 30/30 (100%) | 30/30 (100%) | 30/30 (100%) |
| Status accuracy | 25/30 (83.3%) | 29/30 (96.7%) | 29/30 (96.7%) |
| Evidence fidelity | 20/25 (80%) | 7/25 (28%) | 18/25 (72%) |
| Clean abstention | 5/5 (100%) | 4/5 (80%) | 4/5 (80%) |
| Strict pass | 25/30 (83.3%) | 9/30 (30%) | 21/30 (70%) |
| Execution errors | 0 | 0 | 0 |
| Runtime | 0.0014 s | 233.5 s | 162.4 s |

![Scientific extraction benchmark](figures/benchmark_comparison.png)

In this exploratory experiment, lexical RAG increased the
LLM strict-pass rate from 30% to 70%, improved evidence
fidelity from 28% to 72% and reduced observed runtime by 30.4%.

The rule-based baseline retained the highest strict-pass
rate, whereas both LLM approaches achieved higher
numerical extraction accuracy.

These results demonstrate complementary strengths and
limitations, rather than universal superiority of one method.

## Scientific corpus and benchmark

- 30 preliminary evaluation cases.
- 25 answerable cases and five abstention cases.
- Four reference wind turbine designs: NREL 5-MW,
  IEA 3.4-MW, IEA 10-MW and IEA 15-MW.
- Seven curated passages based on three technical reports.
- Physical parameters, numerical values, unit conversions
  and supporting evidence.
- AI-assisted preliminary annotations, pending independent
  human review.

The corpus contains curated paraphrases of published facts,
not full PDF documents or verbatim source transcriptions.

Multiple questions share underlying scientific facts.
This is a development benchmark, not an independent
held-out evaluation dataset.

## Architecture

    Scientific literature
             |
       Curated corpus
             |
       +-----+-----------+
       |     |           |
    Baseline Direct LLM  Lexical retrieval
       |     |           |
       |     |        LLM + RAG
       |     |           |
       +-----+-----------+
             |
    Scientific evaluation harness
             |
    Metrics, error analysis, structured outputs

### Methods

1. Rule-based extraction using regular expressions and
   deterministic unit conversion.
2. Direct LLM inference using the complete curated corpus.
3. Retrieval-augmented generation using the two most
   relevant passages selected by lexical retrieval.

Direct and RAG experiments use the same local model,
prompt and evaluation criteria.

The model receives the question and relevant context,
but not the expected answer.

Entity and parameter identifiers are supplied in the task,
so consistency scores do not measure independent
named-entity recognition.

## Evaluation rubric

Each response is evaluated for:

- Numerical accuracy and physical unit compatibility.
- Requested-unit compliance.
- Entity and parameter consistency.
- Correct reporting status.
- Supporting evidence and source-chunk attribution.
- Clean abstention for unavailable information.
- Strict pass across all applicable criteria.

Numerical comparisons use a relative tolerance of 1e-6
and an absolute tolerance of 1e-9 in requested units.

Evidence matching requires an exact substring of the
supplied curated passage containing the reference fact.
It is a conservative proxy for evidence fidelity,
not a semantic entailment judgment or direct PDF quotation.

The label not_reported means absent from the supplied
corpus, not absent from the scientific literature.

## Failure mode analysis

![Failure mode analysis](figures/error_counts.png)

Representative failures:

- W04: correct physical value but inconsistent entity
  identification and evidence punctuation.
- W25: incorrect numerical unit conversion despite
  retrieval of the correct source value.
- W30: substitution of maximum rotor speed for rated
  rotor speed, without sufficient supporting evidence.

See [ERROR_ANALYSIS.md](ERROR_ANALYSIS.md) for the detailed
analysis and [SOURCE_AUDIT.md](SOURCE_AUDIT.md) for the
preliminary literature cross-check.

## Computational environment

- Apple M4, arm64, 16 GB RAM.
- macOS 15.6.1.
- Python 3.14.
- Ollama 0.40.25.
- Ministral 3 8B, model tag: ministral-3:8b.
- Observed model digest prefix: 1922accd5827.
- NumPy, Matplotlib and pytest.

The reported LLM experiments used the local Ollama API
at 127.0.0.1:11434.

No paid inference API was used for these benchmark runs.
Model tags can change; exact reproducibility requires
the same model artifact and inference configuration.

## Reproduce the experiments

Clone the repository:

    git clone https://github.com/Douglas-N/wind-scada-qa.git
    cd wind-scada-qa

Create a Python environment:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install pytest numpy matplotlib
    cd literature_eval

Run the tests and conventional benchmark:

    python -m pytest -q
    python benchmark.py --method baseline
    python benchmark.py --method retrieval

Install Ollama from https://ollama.com/ and start its
local service if it is not already running.

Download the model:

    ollama pull ministral-3:8b

Run the local LLM benchmarks:

    python local_benchmark.py --method direct
    python local_benchmark.py --method rag --top-k 2

Generate the scientific figures:

    python plot_results.py

Re-running experiments overwrites the corresponding
results files. Preserve previous results when comparing
different model versions or configurations.

The original evaluation harness also retains an optional
Mistral cloud API implementation. This was not used for
the reported LLM benchmark results and may incur costs.

## Project structure

    literature_eval/
    ├── README.md
    ├── ANNOTATION_GUIDELINES.md
    ├── ERROR_ANALYSIS.md
    ├── SOURCE_AUDIT.md
    ├── benchmark.py
    ├── local_llm.py
    ├── local_benchmark.py
    ├── plot_results.py
    ├── data/
    ├── tests/
    ├── results/
    └── figures/

CSV files contain case-level predictions, reference values,
component scores and error classifications.

JSON summaries contain aggregate metrics, model details,
runtime and SHA-256 hashes for reproducibility.

## Scientific sources

- Jonkman et al. (2009). Definition of a 5-MW Reference
  Wind Turbine for Offshore System Development.
  NREL/TP-500-38060.
  https://docs.nlr.gov/docs/fy09osti/38060.pdf

- Hall et al. (2024). The IEA Wind Task 49 Reference
  Floating Wind Array Design Basis.
  NREL/TP-5000-89709.
  https://www.nrel.gov/docs/fy24osti/89709.pdf

- Bortolotti et al. (2019). IEA Wind TCP Task 37:
  WP2.1 Reference Wind Turbines.
  NREL/TP-5000-73492.
  https://doi.org/10.2172/1529216

See SOURCE_AUDIT.md for source locators, the supplementary
NREL 5-MW reference and remaining limitations.

## Limitations and future development

- Small curated development corpus.
- Preliminary, AI-assisted annotations.
- Independent human scientific review is pending.
- No automatic full-PDF extraction or table parsing.
- No independent held-out documents.
- No model fine-tuning or training.
- Single model configuration and recorded timing run
  per reported method.
- No demonstrated predictive or commercial performance.

Future work will investigate deterministic numerical
validation, evidence normalisation, expanded scientific
benchmarks and document-level evaluation.

Longer-term development aims to integrate literature-derived
scientific parameters with operational SCADA data using
compatible turbine, site and measurement metadata.

Potential applications include wind resource assessment,
energy-production modelling and scientific decision support.
These applications remain future research objectives.

## Project authorship

Douglas Ricardo Norberto

PhD in Biochemistry | Scientific Computing | Quantitative Data Analytics & AI

Developed with initial AI coding scaffolding and assistence, documentation,
hands-on local execution and experimental evaluation.

Version 0.1 — December 2026.
