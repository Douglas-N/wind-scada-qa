# Draft annotation and audit guidelines (v0.1)

**Unit of annotation:** one question about a physical quantity for one named turbine/model in the supplied corpus. Do not equate reported reference model parameters with measured site data.

1. Open the source URL and verify the referenced table, section or abstract against the original. Check turbine identity, physical quantity (e.g. rated electrical vs aerodynamic power), value, unit, qualifiers and source location. If the source is inaccessible, mark `unverified`; do not approve.
2. Check that the corpus paraphrase preserves the source meaning. Verify the draft expected value independently, applying any deterministic unit conversion. For example, 10.59 m/s × 3.6 = 38.124 km/h. The answer must be supported by the supplied context, not inferred from the model name or prior knowledge.
3. For an answerable question, identify the shortest unambiguous span including the variable, value and unit. A grouped table row can be necessary. For `not_reported`, confirm absence in the bounded supplied corpus, not the complete published report.
4. Review the model output against these same rules. Classify issues as wrong entity, wrong physical parameter, wrong magnitude, incompatible/missing unit, requested-unit noncompliance, missing/fabricated/misattributed evidence, incorrect abstention, unsupported answer, retrieval miss, or execution failure. Multiple errors may apply. Write a short rationale and corrected answer when appropriate.
5. Record reviewer, review date, decision and correction in `data/review_template.csv`. Do not edit the gold answers in response to model output unless you first document an independent source-based reason. Review all labels, record disagreements, and version/freeze the benchmark before comparing methods.

The 30 draft cases are AI-assisted development annotations. No human audit or inter-annotator agreement is claimed. For the next benchmark, collect separate independent assessments, document agreement, then adjudicate and hold out entire source documents.
