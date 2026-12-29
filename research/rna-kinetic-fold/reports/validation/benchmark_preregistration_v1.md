# Benchmark pre-registration v1 — cotranscriptional probing (written 2026-10-16, BEFORE any model was scored)

Status: frozen at git commit containing this file. Any later change must be logged in the "Amendments" section with
date and reason, and results under the original plan must still be reported.

## Question
Q1. Does a cotranscriptional kinetic model (rnakf kinetic engine) predict per-length nascent-RNA reactivity profiles
better than equilibrium folding of the same transcript, for RNAs probed during transcription?
Q2 (specificity / falsification). Is any advantage specific to cotranscriptionally folded RNA? Prediction if the
kinetic mechanism matters: advantage(kinetic − equilibrium) is larger on cotranscriptional profiles than on the
matched equilibrium-refolded controls. If the advantage is equal or larger on refolded controls, the improvement is
not attributable to cotranscriptional kinetics.

## Data
`data/benchmarks/cotrans_probing_v1` (built by `scripts/data/build_cotrans_benchmark.py` from RMDB, CC0).
Bacterial RNAs transcribed in vitro by E. coli RNAP, BzCN SHAPE (SHAPE-Seq / TECprobe). This tests the generic
cotranscriptional component only; it says nothing about eukaryotic Pol II or splicing (stated limitation).
- Independent units = 5 RNA groups: fluoride_Bce, ZTP_Cbe, SRP_Eco, CBAG4P_Cba (ppGpp riboswitch), yxjA_Bsu.
- Primary set: role = cotranscriptional, ligand = False, mutant = wt, status = ok, quality = ok.
- Control set: role = control_equilibrium, ligand = False, status = ok, quality = ok
  (ZTP_Cbe, SRP_Eco, CBAG4P_Cba, yxjA_Bsu).
- Secondary (perturbation) set: fluoride M18-M23, SRP U21C variants, ZTP PK4/PK5, no ligand.
- Ligand-present profiles are excluded (no ligand term in the energy model).

## Unit of observation and preprocessing
Profile = one (construct file, transcript length L). Replicate files of the same construct/condition are averaged
per position after per-profile scaling (divide by the 90th percentile of positive values; values < 0 set to 0).
Scored positions: 1 .. L − F (F = polymerase footprint, nucleotides inside RNAP), excluding the 5' SC1 leader where
present (it is folded but never scored). Profiles with < 15 scored positions or zero variance are skipped.

## Predictors (all output per-nucleotide unpaired probability; ViennaRNA 2.7.2, Turner 2004, 37 °C)
- P0 `eq_full`: equilibrium partition function of the full length-L transcript (incl. leader).
- P1 `eq_footprint`: equilibrium of the transcript truncated to L − F (incl. leader).
- P2 `kinetic`: rnakf kinetic engine (`rnakf.kinetics.cotrans`), constant rate v, exit offset F, snapshot at length L
  plus a dwell of t_dwell seconds at L (complexes are halted/roadblocked or paused before modification),
  k0 = 2e5 s^-1, chunk 1-5 nt.
- P3 `drtransformer` (reference kinetic method), same v and footprint, if installable (Agent 04).
- P4 `mfe_footprint`: binary unpaired indicator of the MFE of the L − F transcript (single-structure reference).

## Parameters and tuning (no tuning on the evaluated RNA)
Defaults (fixed a priori): F = 14 nt (assumed E. coli RNAP footprint; to be verified by Agent 04/08),
v = 25 nt/s (assumed in vitro E. coli RNAP rate at 100-500 µM NTP; to be verified), t_dwell = 5 s, k0 = 2e5 s^-1.
Primary analysis uses the defaults. A secondary analysis tunes (F ∈ {10,12,14,16,18}, v ∈ {5,25,100} nt/s,
t_dwell ∈ {0,5,30} s) by leave-one-RNA-group-out (LORO): parameters chosen on 4 groups, scored on the 5th.
Equilibrium predictors get the same F grid under LORO.

## Metrics
Per profile: (M1, primary) Spearman ρ between predicted unpaired probability and scaled reactivity;
(M2) AUROC of predicted unpaired probability for "reactive" positions (scaled reactivity in the top 25 % of the
profile) versus "protected" positions (bottom 50 %); middle quartile excluded.
Limitations: reactivity reflects flexibility, not just pairing; ligand-free conditions only; TECprobe neighbour
smoothing makes adjacent lengths dependent.

## Aggregation and statistics
- Per group: mean metric over its profiles. Group is the independent unit (n = 5 for Q1, n = 4 for Q2).
- Paired difference Δ = metric(P2) − metric(P1) per profile; per-group mean Δ with 95 % CI by moving-block bootstrap
  over transcript lengths (block = 10 consecutive lengths, 2000 resamples) to respect length autocorrelation.
- Overall: mean of group means; we report all groups. With n = 5 groups no p-value claims of population generality
  are made; a consistent sign across all groups is reported descriptively.
- Q2: per group, (mean Δ on cotranscriptional) − (mean Δ on control), block-bootstrap CI.

## Decision rules (stated in advance)
- "Kinetic model improves cotranscriptional prediction" only if Δ > 0 with block-bootstrap CI excluding 0 in ≥ 4/5
  groups AND the Q2 interaction is positive in ≥ 3/4 control groups.
- Otherwise report as "no demonstrated improvement" (negative result), with per-group detail.

## Amendments
(none)
