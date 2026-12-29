# E-002 results — cotranscriptional probing benchmark v1 (pre-registered analysis)

Date: 2026-10-16. Pre-registration: `benchmark_preregistration_v1.md` (frozen at commit 2067188, before scoring).
Code: `scripts/benchmarks/run_cotrans_benchmark.py`, `analyze_cotrans_benchmark.py`. Raw outputs:
`experiments/E-002_cotrans_benchmark/` (scores.csv 133,913 rows; summary.md; summary.json; loro_*.csv).
Data: 40 conditions, 2,489 replicate-averaged profiles from 5 independent bacterial RNAs (RMDB, CC0).
One scoring defect (ISS-001, leader offset) was found in a smoke run and fixed before the full run.

## Question
Does the rnakf cotranscriptional kinetic engine predict per-length nascent-RNA SHAPE reactivity better than
equilibrium folding of the same (footprint-truncated) transcript?

## Result (pre-registered defaults: F = 14 nt, v = 25 nt/s, dwell = 5 s, k0 = 2e5 s^-1)
**No demonstrated improvement — negative result.** Kinetic minus equilibrium (Spearman) per RNA group:
CBAG4P +0.004 (CI −0.019, +0.026); SRP −0.043 (−0.058, −0.027); ZTP −0.068 (−0.105, −0.035);
fluoride −0.046 (−0.079, −0.015); yxjA −0.083 (−0.184, +0.008; only 3 profiles). AUROC gives the same picture
(all Δ ≤ 0; 0/5 groups with CI > 0). Leave-one-RNA-out tuning did not rescue the kinetic model (Δ < 0 for every
held-out group, Spearman −0.03 to −0.12).

Q2 (specificity): the kinetic − equilibrium deficit is smaller on cotranscriptional profiles than on matched
equilibrium-refolded controls in 4/4 groups (interaction +0.004 to +0.258 Spearman; +0.002 to +0.174 AUROC).
This is the direction expected if cotranscriptional history carries some signal, but the per-group CIs of the
interaction were not computed in v1 and the effect is small except for yxjA (3 profiles). It is not evidence of
a useful predictor.

## Observations (exploratory, not pre-registered)
1. Kinetic scores track the single-structure MFE predictor closely, suggesting the coarse state space (≤ 20
   structures) — not the kinetics per se — may drive the deficit (resolution confound). Diagnostic D1 below.
2. LORO tuning always selected the grid edge (F = 18, dwell = 30 s), i.e. more equilibrium-like settings and a
   larger footprint. The grid edge means the optimum may lie outside the tested range.
3. For refolded controls, eq_full (no footprint) is best — expected, because refolded RNA is not in a polymerase.
   The footprint truncation applied to controls in v1 is therefore a modelling error for the control arm; it
   affects both kinetic and equilibrium predictors equally (same F), so the Δ comparison is unaffected, but the
   absolute control scores are underestimated. Logged as amendment candidate.
4. eq_full slightly exceeds eq_footprint on several cotranscriptional groups too, consistent with F = 14 being too
   large or the 3'-most scored nucleotides behaving differently; needs Agent 08's verification of F.

## Interpretation
On these bacterial in vitro datasets, an equilibrium ensemble of the emerged transcript is a stronger predictor of
cotranscriptional SHAPE reactivity than our kinetic engine as currently configured. This agrees with literature
reporting that nascent local structure largely resembles equilibrium/mature structure for many RNAs (Agent 01:
Schärfen 2025 CoSTseq; Yu 2023 eSPET-seq), and with roadblocked/paused complexes having time to equilibrate.

## Limitations
Bacterial RNAs, E. coli RNAP in vitro, no splicing; 5 independent RNAs; F and v are literature assumptions pending
verification (Agent 08); reactivity is an indirect observable; TECprobe neighbour smoothing correlates adjacent lengths.

## Decisions / next actions
- D1 diagnostic: equilibrium (Boltzmann) weighting restricted to the kinetic engine's state set, to separate
  state-space resolution from kinetics.
- DrTransformer reference (E-002b) on short constructs.
- Any revised kinetic model will be pre-registered as v2 and validated on data not used in v1 (hold-out to be
  identified by Agent 05); v1 results remain the primary record.
