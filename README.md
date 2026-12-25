# Wind SCADA Quality & Exploratory Analysis

**Status: preliminary implementation successfully executed on real SCADA data.**

A small learning project for reproducible screening of wind turbine operational records. The intended input is the ENGIE La Haute Borne 2014–2015 SCADA CSV, documented in OpenOA. This is not a validated energy yield assessment or a production-ready monitoring system.

## Data

[OpenOA source archive (pinned revision)](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip). Download, extract, and locate `la-haute-borne-data-2014-2015.csv`. [Schema and QA documentation](https://openoa.readthedocs.io/en/develop/examples/00_intro_to_plant_data.html). Respect source licensing and attribution; do not commit the full dataset. Only original SCADA readings are used, not the synthetic plant-level data in the example archive.

## Run (tested with Python 3.14.0)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python pipeline.py --input /path/to/la-haute-borne-data-2014-2015.csv --output outputs
```

## Method

Select turbine ID, timestamp, mean wind speed and mean power; convert timestamps with embedded offsets to UTC; flag invalid/missing fields, duplicate turbine-time keys, negative wind speeds, and timestamps outside the expected 10-minute grid. Preserve all records with flags; exclude all ambiguous duplicate keys from EDA. Negative power is flagged for review, not excluded automatically (it may be legitimate). Estimate timestamp coverage within each turbine's observed date range, not necessarily the complete intended campaign. Produce descriptive statistics, wind distributions, and exploratory power curves with 0.5 m/s bins. Plot binned means only for bins containing at least 10 eligible observations. A run summary includes input SHA-256 and runtime. Overlapping QA flags are not additive.

## Limitations

No ERA5 comparison, independent validation, availability classification, curtailment adjustment, formal IEC power performance test, or energy yield estimate. Nacelle wind speed may be biased; power curves include unknown operating states. Missing data at the beginning/end of the intended campaign cannot be inferred from observed coverage alone. Test fixture is synthetic and is not evidence about the wind farm. Inspect suspicious records and confirm units, metadata and sampling conventions before interpreting results.

## Preliminary results

Successfully executed on the ENGIE La Haute Borne
2014-2015 operational SCADA dataset.

| Metric | Result |
|---|---:|
| Input records | 420,480 |
| Eligible records | 417,815 |
| Excluded from EDA | 2,665 |
| Eligible records (%) | 99.3662% |
| Pipeline runtime | 2.323 seconds |
| Automated tests | 2 passed |
| Python | 3.14.0 |
| Pandas | 2.3.3 |
| NumPy | 2.3.5 |
| Matplotlib | 3.10.8 |

Runtime corresponds to one local execution on an
Apple Silicon Mac. No comparative performance
benchmark has been conducted.

### Data quality checks

| check | flagged_rows | percent_of_input |
| --- | --- | --- |
| missing_key | 0 | 0.0 |
| missing_measurement | 2569 | 0.611 |
| duplicate_key | 96 | 0.0228 |
| negative_wind | 0 | 0.0 |
| off_grid | 0 | 0.0 |
| negative_power_review | 77431 | 18.4149 |

Quality flags may overlap. Eligibility does not
constitute independent measurement validation.

### Temporal coverage

| turbine_id | start_utc | end_utc | expected_slots | observed_slots | missing_slots | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- |
| R80711 | 2014-01-01 00:00:00+00:00 | 2015-12-31 23:50:00+00:00 | 105120 | 105108 | 12 | 99.9886 |
| R80721 | 2014-01-01 00:00:00+00:00 | 2015-12-31 23:50:00+00:00 | 105120 | 105108 | 12 | 99.9886 |
| R80736 | 2014-01-01 00:00:00+00:00 | 2015-12-31 23:50:00+00:00 | 105120 | 105108 | 12 | 99.9886 |
| R80790 | 2014-01-01 00:00:00+00:00 | 2015-12-31 23:50:00+00:00 | 105120 | 105108 | 12 | 99.9886 |

Coverage measures timestamp availability within each
turbine's observed time range, not necessarily
measurement validity or turbine availability.

### Observed power curves

![SCADA power curves](outputs/power_curve.png)

Exploratory wind-speed and active-power relationships.
Binned means use 0.5 m/s intervals.

### Wind speed distribution

![Wind distribution](outputs/wind_distribution.png)

### Reproducible outputs

- [Quality report](outputs/quality_report.csv)
- [Temporal coverage](outputs/coverage_by_turbine.csv)
- [Descriptive statistics](outputs/descriptive_statistics.csv)
- [Power curve bins](outputs/power_curve_bins.csv)
- [Execution metadata](outputs/run_summary.json)

### Input provenance

SHA-256: `9be32aabe7e6b911f58ad3a9f292aed1e5b48cdc603b35d3feccb94f4c043cf4`

The raw dataset and full flagged-record table are
excluded from this repository.

## Phase 2 — WindLit-QA

[**LLM-Assisted Scientific Information Extraction and Data Quality Evaluation**](literature_eval/README.md)

A scientific AI evaluation prototype extending the operational
SCADA analysis with literature-derived physical parameters.

- 30 preliminary scientific benchmark cases.
- Local Ministral 3 8B inference using Ollama.
- Comparative evaluation of rule-based extraction, direct
  LLM inference and retrieval-augmented generation.
- Numerical accuracy, evidence fidelity, unit validation
  and systematic failure mode analysis.

RAG improved the LLM strict-pass rate from 30% to 70%
in this exploratory benchmark.

[Explore the methodology, results and reproducible code.](literature_eval/README.md)

The integration of literature-derived information with
SCADA-based predictive modelling is a future research
objective, not a demonstrated capability of the prototype.

## Technical References and Documentation

The implementation draws extensively on official Python documentation and the technical documentation of its scientific computing libraries, particularly for data processing, temporal harmonisation, statistical analysis, visualisation and automated testing.

- [Python 3.14 Documentation](https://docs.python.org/3.14/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Matplotlib Documentation](https://matplotlib.org/stable/)
- [pytest Documentation](https://docs.pytest.org/)
- [OpenOA Documentation](https://openoa.readthedocs.io/)

## Project authorship

Development and Analytical Approach

Developed as an independent applied data analytics project focused on wind energy operational data, automated quality screening and reproducible analytical workflows.

The project draws on my background in quantitative research, experimental data analysis, statistical modelling and cloud engineering.

Particular attention was given to data integrity, temporal consistency, transparent quality criteria, automated testing and reproducibility.

AI-assisted development tools supported initial code scaffolding. 

The implementation was subsequently reviewed, adapted, tested and executed locally on real operational SCADA data, with documented methodology, results and limitations.

Douglas Norberto, PhD
Berlin, Germany — December 2026
