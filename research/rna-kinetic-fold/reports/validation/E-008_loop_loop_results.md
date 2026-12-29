# E-008 results — loop-loop (pseudoknot/kissing) ablation (development data; pre-registration v3-dev amendments 1-2)

Date 2026-10-16. Status: **development-set evidence only** (see the correction to Amendment 2: smoke-run scores existed
before Amendment 2). Outputs: `experiments/E-008_loop_loop/` (scores.csv; summary_P1_eq_footprint_profile.md;
secondary_pk1_positions.csv). Engine rnakf 0.2.0; loop-loop model as corrected in Amendment 2.

## Primary (Δ vs P1, Spearman, profile-weighted, block-bootstrap 95 % CI)
| Predictor | fluoride (PK) | ZTP (PK) | SRP (no PK) | CBAG4P | yxjA (descr., kissing) |
|---|---|---|---|---|---|
| P1pk_pkiss (primary) | −0.034 (−0.038, −0.029) | −0.007 (−0.033, +0.013) | −0.031 (−0.047, −0.009) | −0.027 (−0.036, −0.018) | +0.027 |
| P1pk_dp03 | −0.024 (−0.028, −0.017) | −0.002 (−0.015, +0.008) | −0.009 (−0.018, +0.002) | −0.018 | +0.021 |
| P1pk_dp09 | −0.091 | −0.101 | −0.085 | −0.072 | +0.023 |
| Kpk_pkiss | −0.036 | −0.044 | −0.034 | −0.015 | −0.052 |

Pre-registered decision: **no improvement** (0 of the groups with known pseudoknot/kissing contacts show Δ ≥ 0.01 with
CI > 0; SRP, which has no pseudoknot, is harmed by the pKiss variant: Δ −0.031, CI < 0 and < −0.02 → the
"no harm where absent" condition also fails).

## Secondary (pre-registered): fluoride PK1 nucleotides (12-16, 43-47), lengths 62-82, 105 profiles
| | mean scaled reactivity | P1 unpaired | P1pk_pkiss unpaired |
|---|---|---|---|
| PK1 nucleotides | 0.417 | 0.935 | 0.046 |
| other scored nucleotides | 0.357 | 0.462 | 0.445 |
In the ligand-free cotranscriptional data the PK1 nucleotides are **not protected** (slightly more reactive than other
positions). The loop-loop model nevertheless pairs them almost completely, while plain equilibrium leaves them unpaired —
the model over-predicts the pseudoknot here.

## Interpretation
The approximate two-level loop-loop model, which is permissive on random sequences (Amendment 2), does not improve and
mostly worsens reactivity prediction on these data. For the fluoride riboswitch, ligand-free nascent RNA shows no
protection of PK1 nucleotides, consistent with the pseudoknot being stabilised by fluoride binding (ligand-bound
profiles are excluded here). This tempers E-010: the model's PK1 window (62-82 nt) resembles the reported formation
window, but the ligand-free reactivity data do not show PK1 protection, so the timing agreement must not be read as
validation of the loop-loop energy model.

## Consequences
- Loop-loop scoring remains an opt-in, clearly labelled exploratory feature; it is not used by default in predictions
  for the confirmatory hold-out primary analysis (P1pk/Kpk evaluated only as secondary there).
- Future work: calibrate initiation penalties against data (would require held-out pseudoknot benchmarks), or use a
  proper pseudoknot partition function (not available on this platform).
