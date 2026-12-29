# E-012 results — sealed hold-out set B: E. coli SPET-seq in vivo nascent RNA (GSE95567)

Date 2026-10-17. Pre-registration: `benchmark_preregistration_v3_holdout.md` (final) + set-B feasibility amendment
(committed before any RC value was read) + execution notes (legacy RC layout). Code: `scripts/benchmarks/run_spetseq.py`.
Outputs: `experiments/E-012_holdout_spetseq/` (eligibility.csv, scores.csv, summary.json, run_info.json).

## Data
1,148 transcripts ≤ 600 nt met the coverage-based eligibility rule; 300 were sampled at random (seed 20261016).
Each intermediate RC file carried the full-length sequence, so the pre-registered contingency applied: the
intermediate's 3' end was taken as the last covered position. DMS, A/C positions with coverage ≥ 50, 90 % winsorised
scaling. In vivo RNAP: v = 45 nt/s, exit offset 14, no dwell.

## Results (transcript-level means; bootstrap over transcripts; Spearman)
Mean correlation: mature full-length equilibrium 0.317, P0 (equilibrium of intermediate, full length) 0.310,
P1 (footprint-truncated) 0.277, H1 0.217, K 0.193.
| Hypothesis | estimate | interval | decision |
|---|---|---|---|
| H-A footprint: P1 − P0 | −0.032 | 95 % CI (−0.040, −0.025) | **not supported** (footprint truncation worse) |
| H-B kinetic: K − P1 | −0.085 | 90 % CI (−0.092, −0.077) | **not equivalent; kinetic clearly worse** |
| H1 − P1 | −0.060 | 95 % CI (−0.068, −0.052) | worse |
| H-D (part 1): P1 − mature full-length equilibrium on nascent reactivity | −0.040 | 95 % CI (−0.051, −0.030) | **opposite to prediction** |
H-D part 2 (mature DMS-seq profile predicted better by full-length than intermediate folding) was pre-registered but
**not implemented** in the runner; disclosed as an omission.

## Interpretation (with caveats)
In living E. coli, nascent-RNA DMS reactivity of the sampled intermediates is better predicted by equilibrium folding
of the full-length (mature) transcript than by folding of the inferred nascent intermediate, and explicit kinetic
simulation performs worst. Two non-exclusive explanations: (i) genuine — in vivo nascent structure largely resembles
mature/full-length structure at this resolution (consistent with reports from CoSTseq/eSPET-seq, Agent 01); (ii)
methodological — the intermediate 3' ends inferred from coverage may be imprecise (the RC files do not encode the
RNAP position), which handicaps all intermediate-based predictors (P1, K, H1) relative to full-length predictors.
These cannot be separated with the processed files. Absolute correlations are low (0.2-0.3).

## Limitations
3' end inference; ≤ 600 nt transcripts only; DMS A/C only; transcript-level bootstrap treats transcripts as
independent; H-D part 2 not run.

## Corrections after independent audit AUD-008 (2026-10-17)
Timing verified: set-B amendment and legacy-RC note precede all set-B scores; decisions reproduce exactly.
- **R1 Intermediates are decile pools.** Per Incarnato et al. 2017 (doi:10.1093/nar/gkx617) each RC file pools nascent
  chains whose RNAP lies anywhere within one of 10 equal gene deciles; "last covered position" is the decile's upper
  edge (median 6 nt below it, ~9 reads there), so typical chains are ~18 nt (up to ~30 nt) shorter than the L used.
  Positions inside RNAP or not yet synthesised in most chains were scored, penalising P1, K and H1; in decile 10, P0
  and the mature full-length predictor are identical by construction.
- **R2 "Cannot be separated" withdrawn.** The auditor's post hoc safe-window re-scoring (only positions present and
  outside the footprint for every chain in the pool) shrinks P1 − P0 to −0.012 and P1 − mature to −0.017 (≈ 60 % of the
  effect was the 3'-end artefact) but the sign persists; a decile-length-averaged model still trails the mature
  predictor (−0.012). K was not re-run (≈ 6 h), so the size of K's deficit is likely overstated by the same artefact.
- **Pre-registered median for H-A:** −0.021 (95 % CI −0.026 to −0.017) (the mean −0.032 was reported above).
- **R5 H-D part 2 now run as pre-registered** (`scripts/benchmarks/run_spetseq_hd2.py`; hd2_summary.json): the
  mature DMS-seq profile is better predicted by full-length equilibrium than by intermediate folding,
  +0.022 (95 % CI +0.013 to +0.032; 295 transcripts) — supported.
- **R6 Not run (disclosed):** v 25/60 nt/s sensitivity, ±1 index-shift sensitivity, rrlB/rnpB descriptive analyses.
- **R4** The CoSTseq/eSPET-seq consistency argument concerns yeast; additional explanations: decile pooling, mature-RNA
  contamination of early deciles (mature predictor's lead is largest at decile 1, −0.155), operon context.
- **R7-R9** run_info.json records the commit at the end of the run (4178d32) rather than the executing commit (5fbaaf1);
  eligibility.csv is git-ignored (data/ rule) — both noted here.
**Corrected interpretation:** in vivo nascent DMS profiles (pooled by decile) are at least as well, and modestly better,
predicted by full-length equilibrium than by footprint-truncated intermediate folding even after removing the 3'-end
artefact; explicit kinetic simulation did not help (magnitude uncertain). This is consistent with nascent local
structure resembling full-length structure in this system, but decile pooling limits the resolution of the test.
