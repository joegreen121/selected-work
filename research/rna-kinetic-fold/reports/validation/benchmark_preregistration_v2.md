# Benchmark pre-registration v2 (amendment of v1) — written 2026-10-16 BEFORE any v2 scoring

## Disclosure (why v2 is not blind)
v1 was executed and its results are known (negative; `E-002_cotrans_benchmark_v1_results.md`). The independent
audit AUD-001 found critical defects in v1 data labelling and design (ligand-bound ppGpp data in the primary set,
yxjA RT linker scored, role mislabels, ignored depositor quality flags, one footprint/dwell for all methods, scored
window depending on model F, weak statistics). v2 implements the audit's amendments. Because v1 results were seen:
- v1 remains the primary historical record and is reported unchanged.
- v2 results on this benchmark are a *corrected re-analysis*, not an independent test.
- Model H1 (below) was conceived after seeing v1 + diagnostic D1 and is labelled **post hoc**. Any claim about H1
  requires confirmation on the sealed hold-out set (`data/raw/holdout_sealed/`, catalogued by Agent 05, unopened).
- The ISS-001 smoke run (leader offset bug) is disclosed in `state/issue_ledger.csv`.

Frozen inputs: `data/benchmarks/cotrans_probing_v2` (SHA256SUMS.txt; commit 353f360) and engine
`src/rnakf/kinetics/cotrans.py` at the commit containing this file.

## Sets
Series = (construct, method, roadblock, readout, condition name). Units for inference = RNA groups.
- Primary: role cotranscriptional, no ligand, wt, status ok, quality ok, not TECprobe-LM, roadblock known.
- Controls (Q2), method-matched pairs only: CBAG4P TECprobe (0001 vs 0003), ZTPRSW SHAPE-Seq (0001-0003 vs 0011),
  SRPECLI SHAPE-Seq (0001-0003 vs 0004), yxjA COTR vs EQR (descriptive).
- Secondary: mutants (fluoride M18-M23, ZTP PK4/PK5; SRP mutants with unknown roadblock reported separately).

## Design parameters (from AUD-001 §3, cited there)
v = 15 nt/s (range 5-30). Footprint: Gln111 F_model 14 / F_eval 14; biotin-SAv F_model 18 / F_eval 20.
Probe time T: SHAPE-Seq 30 s, TECprobe 120 s. Dwell at length L = max(0, T − L/v).
Scored window: positions 1 .. L − F_eval, identical for every predictor (independent of model F).
5' SC1 leader folded, never scored. SHAPE-Seq indices as deposited (sensitivity: +1 shift).

## Predictors
- P0 eq_full: equilibrium of the full length-L transcript (no footprint).
- P1 eq_footprint: equilibrium of the L − F_model transcript.
- P4 mfe_footprint: MFE indicator of the L − F_model transcript.
- K kinetic: rnakf engine, growth at v, F_model, method dwell; occupancy-weighted unpaired fraction.
- K0 kinetic, dwell 0 (reference to DrTransformer-like readout).
- H1 (post hoc) kinetic macrostates with local equilibrium (core helices >= 3 bp enforced; rest at equilibrium),
  same kinetics as K.
- D1 (diagnostic) Boltzmann weights over K's state set.
- P3 DrTransformer (constructs <= 150 nt only; dwell 0).
For controls the same cotranscriptional predictions are scored (specificity test) and additionally eq_full with F = 0
(physically correct for protein-free refolded RNA) as positive control.

## Metrics
Primary M1: Spearman ρ (predicted unpaired probability vs scaled reactivity). Secondary M2: AUROC (top 25 % vs
bottom 50 %). Replicate noise ceiling: Spearman between split-replicate averages where ≥ 2 replicates exist.
n scored per group and predictor reported.

## Statistics
Δ_X = metric(X) − max(metric(P0), metric(P1)) per profile (the kinetic model must beat the better equilibrium
baseline). Average Δ within series, then across series within group. 95 % CI by moving-block bootstrap within series
(block = 30 lengths; sensitivity 10/20/50). yxjA (3 profiles per arm) reported descriptively only.
Across groups: sign-flip permutation test (exact; with 4 groups minimum p = 1/16, stated as such).

## Decision rules
"K (or H1) improves cotranscriptional prediction on this benchmark" iff, in ≥ 3 of the 4 groups
{fluoride, ZTP, SRP, CBAG4P}: Δ ≥ 0.03 AND block-bootstrap CI excludes 0; and yxjA has the same sign.
Q2 specificity: interaction (Δ on cotranscriptional − Δ on matched control) > 0 with CI excluding 0 in ≥ 2 of the 3
method-matched pairs (CBAG4P, ZTPRSW, SRPECLI). Positive control: eq_full(F=0) ≥ eq_footprint on controls.
For H1, a positive result on this benchmark is only "supportive"; confirmation requires the sealed hold-out.

## Amendments
(none yet)
