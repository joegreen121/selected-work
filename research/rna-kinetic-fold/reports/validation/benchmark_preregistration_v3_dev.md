# Pre-registration v3-dev — re-analysis of the development benchmark with engine v0.2 (written before running)

Date 2026-10-16. NOT blind: v1/v2 results on these data are known. Purpose: measure the effect of the engine changes
required by section 5.9 and AUD-002, using the v2 data and design, with corrected statistics. Confirmatory evidence
can only come from the sealed hold-out (separate pre-registration v3-holdout, to be written after the model is final).

## Engine (commit 19c4e14, rnakf 0.2.0)
Displacement/partial-opening candidates (5.9); unified state selection (prune 1e-4, max_states 30, 8 reserved
candidate slots incl. MFE; removed mass recorded); findpath width 16 (converged); deterministic ordering; splice
deferral; per-draw seeds.

## Data, sets, windows, predictors
As v2 (`benchmark_preregistration_v2.md`), same data checksums.

## Changes in analysis (from AUD-002)
- Primary contrast: Δ = K − P1 (equilibrium of the footprint-truncated transcript). Secondary: K − max(P0, P1).
- New primary contrast for the kinetic question: K − D1 (do kinetic occupancies add information beyond the state set?).
- H1 − P1 reported (post hoc model).
- Series aggregation: profile-weighted within group (primary) and series-mean (sensitivity); series with < 10 profiles
  reported separately.
- Q2 interactions computed against P1 and with matched lengths only.
- Total removed (pruned) mass reported per series.

## Decision rules
As v2 (≥ 3/4 core groups Δ ≥ 0.03 with CI > 0, yxjA same sign), applied to K − P1 and H1 − P1.
"Kinetic occupancies informative" iff K − D1 > 0 with CI > 0 in ≥ 3/4 core groups.

## Sensitivity (exploratory, E-005 on engine v0.2)
max_states 30 / 60; k0 2e3 / 2e5 / 2e7; DrTransformer with per-length dwell (k0 sweep) on constructs ≤ 150 nt.

## Amendment 1 (2026-10-16, written BEFORE any pseudoknot-aware predictor was scored on benchmark data)
Reason: user request (directive §5.9, loop-loop interactions); Agent 04 assessment
(`reports/modeling/loop_loop_interactions_assessment.md`). Experiment E-008 (same data, windows, statistics as v3-dev).
New predictors (src/rnakf/folding/pseudoknot.py; nested Boltzmann samples (500, seed 1) re-weighted by the
loop-loop partition factor; at most one crossing helix ≥ 4 bp):
- P1pk_pkiss (primary): footprint-truncated equilibrium + crossing helices, pKiss penalties (H 9.0+0.3, K 12.0+0.4).
- P1pk_dp03, P1pk_dp09 (sensitivity): Dirks-Pierce 2003 / Andronescu 2010 parameters as implemented in HotKnots.
- Kpk_pkiss: kinetic states dressed with fast-equilibrating crossing helices (assumption: loop-loop helices
  equilibrate within each nested state faster than the dwell; formation rates unmeasured).
Primary contrast: P1pk_pkiss − P1 per group (Spearman, block bootstrap, profile weighting as v3-dev).
Decision: "loop-loop scoring improves prediction" iff Δ ≥ 0.01 with CI > 0 in ≥ 2 of the 3 groups with known
pseudoknot/kissing contacts (fluoride, ZTP, yxjA-descriptive counts as sign only) AND no group with known absence
(SRP) shows Δ < −0.02 with CI < 0. Position-masked analysis (known PK nucleotides from Agent 04 table) as
secondary. Hold-out untouched.

## Amendment 2 (2026-10-16, still BEFORE any pseudoknot-aware predictor was scored on benchmark data)
Corrections to the loop-loop model after product audit AUD-006 (no benchmark data were inspected):
(i) pKiss unpaired-base term now counts every unpaired base in the pseudoknot loops (host hairpin loop remainder +
linker), as in fold-grammars, instead of a fixed 3 (H) / 4 (K); (ii) crossing helices touching nucleotides forced
unpaired (polymerase footprint) are excluded; (iii) helices whose pairs already form as nested pairs with
P ≥ 0.1 in at least half of their pairs are excluded (not loop-loop specific). Known limitation recorded before
scoring: on random 100-nt sequences the model still assigns P(any crossing helix) 0.01-0.94 (median ≈ 0.66),
i.e. it is permissive; E-008 tests whether it nevertheless improves reactivity prediction.

## Correction to Amendment 2 (2026-10-16, after independent audit AUD-005)
Amendment 2 states it was written "still BEFORE any pseudoknot-aware predictor was scored on benchmark data". This is
**incorrect**. Commit ec81f0c (17:32) committed a quick smoke run (`experiments/E-008_loop_loop/quick_smoke/scores.csv`)
that computed Spearman/AUROC scores of P1pk_pkiss and Kpk_pkiss on 6 lengths per series of the development benchmark,
before the pKiss model change in Amendment 2 (e0030b8, 17:46). The orchestrator printed only per-predictor row counts
from that file and states it did not view the score values, but this cannot be verified from the record. Consequences:
(i) E-008 is classified as development-set evidence only (it never was confirmatory); (ii) any loop-loop claim requires
the sealed hold-out; (iii) the runner was changed so that `--quick` smoke runs no longer compute any metric against
measured data (they only check prediction shapes). The smoke-run file is retained unaltered for the record.
