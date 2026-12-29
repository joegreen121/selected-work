# E-003 results — base-pair accuracy and calibration of the thermodynamic baseline

Date 2026-10-16. Code: `scripts/benchmarks/run_structure_benchmark.py`, `analyze_structure_benchmark.py`.
Outputs: `experiments/E-003_structure_benchmark/` (scores.csv, summary.md/json, pair_reliability.csv,
nucleotide_brier.csv). 10,727 RNAs: bpRNA TS0 1,288; bpRNA-new 5,388; PDB TS1 62 / TS2 39; ArchiveII 3,950
(<= 1000 nt). No parameters were fitted (pure evaluation of ViennaRNA 2.7.2 defaults + rnakf clustering).

## Results (canonical nested reference pairs; full tables in summary.md)
- MFE F1: bpRNA TS0 0.521, bpRNA-new 0.625, PDB TS1 0.712, PDB TS2 0.888, ArchiveII 0.581.
- Ensemble-derived single structures help slightly: centroid − MFE = +0.014 to +0.020 F1 (CIs exclude 0) on
  bpRNA TS0, bpRNA-new and ArchiveII; no difference on the small PDB sets.
- **Alternatives contain better structures**: best of the top-3 cluster centroids (ORACLE: picked with the reference)
  exceeds MFE by +0.06 to +0.09 F1 on four of five sets (CIs exclude 0). This supports showing ranked alternatives,
  but it is an upper bound, not a deployable accuracy gain.
- Per-nucleotide paired probabilities have lower Brier scores than the MFE indicator on every set
  (e.g., bpRNA-new 0.185 vs 0.241).
- **Pair probabilities are over-confident**: pairs with predicted p ≈ 0.85 are in the reference 47 % of the time;
  p ≈ 0.98 → 72 %; p ≈ 0.45 → 22 %.

## Interpretation
Scores are in the range reported for Turner-model MFE prediction on these benchmarks. The ensemble view is more
informative than a single MFE structure, but its probabilities are model probabilities, not calibrated
probabilities of correctness. This motivates (i) the UI's wording, and (ii) E-006 (calibration map fitted on the
bpRNA training split and evaluated on held-out sets).

## Limitations
bpRNA labels are comparative-sequence-analysis annotations (not all experimentally determined); ArchiveII overlaps
in families with bpRNA (not independent of each other, but no fitting was done here); PDB sets are small; length cap
1000 nt; pseudoknots unpredictable by nested models (penalised under "all").
