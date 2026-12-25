# Scientific Source Audit

## Scope

AI-assisted source cross-check conducted on 2026-12-25.

The benchmark contains seven curated text passages and
30 evaluation cases: 25 answerable and five unanswerable
within the supplied corpus.

Independent human review remains pending.

## Reference verification

### NREL 5-MW

Cases: W01-W06, W13, W22.

The numerical values were corroborated using:

Jonkman et al. (2009).
Definition of a 5-MW Reference Wind Turbine for
Offshore System Development.

NREL/TP-500-38060, Table 1-1, PDF page 13.
https://docs.nlr.gov/docs/fy09osti/38060.pdf#page=13

Blade length: Table 2-2, PDF page 17.

The original corpus cites report 45891. Its specified
page was not independently inspected during this audit.
The primary definition report above corroborates the values.

### IEA 15-MW

Cases: W07-W12, W14, W23, W25.

Hall et al. (2024).
The IEA Wind Task 49 Reference Floating Wind Array Design Basis.

NREL/TP-5000-89709, Table 4, PDF page 27.
https://docs.nlr.gov/docs/fy24osti/89709.pdf#page=27

The reported turbine parameters were corroborated.

### IEA 3.4-MW and IEA 10-MW

Cases: W15-W21, W24.

Bortolotti et al. (2019).
IEA Wind Task 37: WP2.1 Reference Wind Turbines.

NREL/TP-5000-73492.
https://www.nrel.gov/docs/fy19osti/73492.pdf
DOI: 10.2172/1529216

Abstract: PDF page 3.
Section 4: PDF page 21.

Geometry and electrical and aerodynamic power values
were corroborated.

## Unit conversions

- W22: 5 MW = 5000 kW
- W23: 150 m = 0.15 km
- W24: 3.37 MW = 3370 kW
- W25: 10.59 m/s = 38.124 km/h

## Negative cases

Cases W26-W30 test abstention within the supplied corpus.

The label not_reported does not imply that the information
is absent from the complete source documents or the wider
scientific literature.

For example, the full IEA Task 37 report provides the
rated wind speed of the 10-MW turbine in Table 16.

W30 specifically tests whether evidence about maximum
rotor speed is sufficient to support a claim about rated
rotor speed. The supplied passage does not establish
that equivalence.

## Data integrity

Original corpus, reference annotations and benchmark
results are preserved without modification.

The corpus consists of curated paraphrases rather than
verbatim transcriptions of complete scientific documents.

This audit is preliminary and does not constitute
independent expert validation.
