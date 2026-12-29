# AUD-002 — Independent scientific audit of E-004 (and E-002)

Agent 09, 2026-10-16. Saved by the orchestrator from the agent's returned text (subagent .md writes are blocked).
Scripts/outputs: `agents/09_independent_scientific_audit/` (incl. frozen engine copy at commit 213bc13, reproducing
E-004 exactly and deterministic across PYTHONHASHSEED 0-3). Findings F1-F7 were written before reading the E-002/E-004
results reports.

## Verdict
Main negative conclusion supported in sign (no kinetic predictor beats equilibrium baselines; robust to baseline
choice, pruning, k0, v, F, register shift, weighting) but **overstated** as a test of cotranscriptional kinetics: it
mostly compares a coarse state set to the full equilibrium ensemble. Q2 "driven by baseline" is correct.

## Findings (severity-ranked)
1. HIGH — State-space coarseness. K vs D1 r = 0.951, mean Δ −0.008; K − D1: CBAG4P −0.009 (−0.025, 0.000), SRP +0.001,
   ZTP −0.017 (−0.033, −0.005), fluoride 0.000. D1 − P1 ≈ whole K − P1 gap (SRP −0.037, ZTP −0.060, fluoride −0.053).
   Short constructs: population sits on the MFE (FLUORSW MFE occupancy 0.61; 1.5 bp from MFE vs 4.6 for the equilibrium
   ensemble); long constructs: trapped states 18-24 bp from MFE. Fair test of kinetics is K vs D1: no added value.
   H1 − P1: CBAG4P −0.006, SRP −0.002, ZTP −0.077, fluoride −0.024.
2. HIGH — Pruning artefact. grow() drops p < 0.01 after every 1/15-s step → transitions with k < 0.15 s⁻¹ (barrier
   > 8.7 kcal/mol) impossible during growth. Cumulative pruned mass ZTPRSW 1.14, SRPECLI 1.39, FLUORSW 0.12 (not
   recorded by the runner). _refresh adds candidates only into free slots: when full (61-77 % of steps at prune 1e-4,
   max_states 20) no new candidates and the MFE missing 58-77 % → K collapses (ZTPRSW 0.045). Prune 1e-4, max_states 60:
   ZTPRSW 0.346 → 0.425 (P1 0.461); SRPECLI 0.370 → 0.387 (0.417); FLUORSW 0.313 → 0.311 (0.421).
3. MEDIUM — Baseline: per-profile max(P0, P1) inflates the baseline by 0.016-0.042. K − P1 alone: SRP −0.036
   (−0.058, −0.011); ZTP −0.077 (−0.100, −0.054); fluoride −0.053 (−0.098, −0.026); CBAG4P +0.004 (−0.025, +0.034).
4. MEDIUM — Footprint F is identifiable on TECprobe (cotranscriptional optimum F 14-18; refolded control F 0) — the only
   robust cotranscriptional signal. Gln111 SHAPE-Seq: pre-registered F 14 too large (optimum 8-11; FLUORSW-Gln111 peaks
   at F 0); K at F 8/11 does not flip vs P1.
5. MEDIUM — Identifiability: v no effect (≤ 0.01 for 5-30 nt/s); k0 monotone (ZTPRSW 0.292/0.346/0.436/0.448 for
   2e3/2e5/2e7/2e9), confounded with barriers (×10 k0 ≡ −1.42 kcal/mol); dwell helps (T = 0 lowers K). The data say only
   "closer to equilibrium is better".
6. MEDIUM — Q2: with P1 baseline interactions ≈ 0 (CBAG4P +0.034, ZTPRSW −0.002, SRPECLI −0.018); raw K cot − ctrl
   negative for all. Reported ZTP +0.161 weights a 9-profile SSIV series equally with the 96-profile series.
7. LOW — CBAG4P Q2 pair not processing-matched (smoothing); TECprobe lacks a noise ceiling; working-copy engine (edited
   16:53, mid-change) was non-deterministic and worse on SRP (0.18 vs 0.37) — do not re-run without pre-registration;
   simulate() drops a splice whose 3'SS has not emerged instead of deferring; timing draws depend on n_draws.
   Verified correct: rates, detailed balance, dcal→kcal.

## Required corrections
Add D1 and K − D1 to E-004 and narrow the claim; report vs P1 alone; record pruned mass, fix _refresh, add pruning/k0/v
sensitivity; report the TECprobe footprint finding; disclose the ZTP Q2 weighting; do not open the hold-out for H1 until
items 2-3 are fixed.

## Next experiment
GSE149018 (Saldi 2021, WT vs slow Pol II DMS): pre-register predicted Δunpaired(slow − WT); null = equilibrium (Δ = 0)
and K at k0 → ∞. Gates: replicate-reproducible Δ, A/C positions only, coverage thresholds, gene grouping, control for
splicing/population changes induced by the slow mutant. Fix F2/F3 first.
