# Scientific Error Analysis

## Experimental configuration

- Model: Ministral 3 8B
- Backend: Ollama (local inference)
- Benchmark: 30 scientific extraction cases
- Comparison: rule-based baseline, direct LLM and lexical RAG
- Annotation status: preliminary, pending human review

## Representative failure modes

| Case | Failure type | Interpretation |
|---|---|---|
| W04 | Entity consistency and evidence fidelity | Correct numerical extraction but inconsistent identifiers and punctuation |
| W25 | Numerical conversion | Correct source value but incorrect unit conversion under RAG |
| W30 | Semantic confusion and failed abstention | Maximum rotor speed incorrectly interpreted as rated rotor speed |

### W04 — Evidence fidelity

The expected cut-in wind speed was 3 m/s.

Both LLM approaches extracted the correct physical value.
However, the model replaced an em dash with an en dash,
violating the strict evidence-matching criterion.

RAG resolved the entity identifier mismatch but not the
textual fidelity error.

This is a formatting error rather than a factual error.

### W25 — Numerical accuracy

The reference value was 10.59 m/s.

The correct conversion is:

10.59 * 3.6 = 38.124 km/h

Direct inference returned the correct numerical value but
failed strict evidence matching.

RAG returned 37.72 km/h despite retrieving the correct
supporting evidence.

This illustrates the importance of deterministic numerical
validation in scientific information extraction.

### W30 — Semantic accuracy and abstention

The question concerned rated rotor speed.

The supplied corpus reported maximum rotor speed (7.56 rpm),
not rated rotor speed.

Direct inference produced an inconsistent response with
reported status but no value.

RAG incorrectly returned maximum rotor speed as the answer.

An authentic source citation does not necessarily establish
that the requested scientific claim is supported.

## Implications

- Exact evidence matching may penalise harmless formatting changes.
- Numerical transformations should be validated computationally.
- Related physical parameters must not be treated as interchangeable.
- Retrieval success does not guarantee extraction accuracy.
- Unsupported answers require explicit abstention.
- Human scientific review remains necessary.

## Limitations

This is an exploratory evaluation based on a small,
curated scientific corpus and preliminary annotations.

The results do not establish general model performance
or predictive accuracy for wind farm development.
