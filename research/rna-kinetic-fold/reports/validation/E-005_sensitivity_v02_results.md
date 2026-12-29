# E-005 results — sensitivity analyses on engine v0.2 (exploratory; development data)

Date 2026-10-16. Outputs: `experiments/E-005_sensitivity_v02/` (per-run scores; `summary.csv` from
`scripts/benchmarks/analyze_e005.py`). Baseline P1 taken from E-007 (same profiles/windows). Mean Spearman difference
vs P1 per group (primary set, shift 0). An earlier attempt on engine v0.1 was aborted when the engine changed mid-run
(`experiments/E-005_sensitivity_ABORTED_engine_v0.1/`).

| Setting | fluoride | ZTP | SRP | CBAG4P | yxjA |
|---|---|---|---|---|---|
| K, default (E-007; max_states 30, k0 2e5) | −0.021 | −0.023 | −0.022 | +0.010 | −0.082 |
| K, max_states 60 | −0.023 | −0.018 | −0.018 | +0.014 | −0.013 |
| K, k0 2e3 (slower) | −0.026 | −0.080 | −0.046 | −0.004 | −0.087 |
| K, k0 2e7 (faster) | −0.021 | −0.017 | −0.026 | +0.011 | −0.017 |
| DrTransformer, per-length dwell, k0 2.5e4 | −0.115 | −0.065 | −0.090 | n/a | −0.013 |
| DrTransformer, per-length dwell, k0 2e5 | −0.118 | −0.007 | −0.098 | n/a | n/a |

(In the DrTransformer runs the rnakf engine was run with max_states 4 only to save time; its K values from those runs
are not meaningful and are omitted.)

## Interpretation
- Doubling the state cap does not close the gap to equilibrium; faster k0 approaches the D1 (state-set Boltzmann)
  limit; slower k0 is worse. Consistent with AUD-002: on these data, "closer to equilibrium is better".
- DrTransformer with the experimental halt modelled (per-length dwell; AUD-003 request) remains below footprint
  equilibrium on fluoride and SRP; on ZTP it approaches P1 at its default k0. No kinetic method beats equilibrium.
