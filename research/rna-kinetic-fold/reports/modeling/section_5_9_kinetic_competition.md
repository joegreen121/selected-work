# Section 5.9 — reversible opening, refolding and structural competition: implementation and checks

Date 2026-10-16. Requested by the user (directive section 5.9, marked important).

## What the engine represents (src/rnakf/kinetics/cotrans.py)
- **Reversible transitions** between secondary structures by a continuous-time master equation; forward/back rates
  obey detailed balance (Arrhenius over the findpath saddle; test `test_master_equation_reaches_boltzmann`).
- **Stepwise, not all-or-none, opening**: barriers are computed along base-pair-by-base-pair findpath routes (Flamm et
  al. 2001), so a helix need not melt entirely to rearrange.
- **New (this change) — competition with newly available partners anywhere in the molecule**: for each occupied state
  the engine proposes rearrangement targets (current MFE + 3 seeded Boltzmann samples) and generates
  *partial-opening* intermediates (only conflicting pairs opened = fraying / branch-migration waypoints) and
  *full-displacement* endpoints (conflicting helices opened, compatible target pairs added). Previously only helices
  near the growing 3' end could be re-folded, so an early helix far upstream could not be challenged (gap found
  while implementing 5.9).
- **Relaxation keeps exploring**: after transcription ends, candidates are refreshed at 12 log-spaced snapshots.
- **Timing**: nucleotide availability from the transcription model (rate, pauses, exit offset); splicing removes
  intron nucleotides while exon–exon pairs survive and new interactions become possible.
- **Equilibrium vs kinetic ensembles** are reported separately (UI, API, figure).

## Defects found and fixed during this work
- ISS-003 (major): candidate/state ordering depended on Python hash randomisation (set iteration), so results could
  differ between processes with tied energies. Fixed by deterministic (energy, string) ordering; regression test runs
  two processes with different PYTHONHASHSEED. Affects reproducibility of E-002/E-004 → re-run with engine v0.2.
- Scenario design errors corrected: a toehold accidentally present in the first S3 design (fast displacement is the
  correct physics there), and register slippage in a repetitive design (signatures made register-independent).

## Required scenarios (tests/scientific/test_kinetic_scenarios.py; Figure 5)
All six pass: S1 persistence, S2 replacement, S3 kinetic delay of a favoured alternative, S4 capture through transient
opening (with ablation), S5 time-dependent coexistence, S6 splicing-enabled interaction.

## What is NOT supported by data (stated limitations)
- Absolute rates: single attempt frequency k0 (2e5 /s, DrTransformer default range); not identifiable from available
  measurements → only orderings/regimes are interpretable.
- Base-pair opening/closing rates per pair are not measured in the benchmark data; barriers come from the Turner
  energy landscape along findpath routes, which is an approximation (direct paths, limited width).
- Coarse-grained state space (≤ max_states); pruning removes low-occupancy states (reported as pruned mass).
- **Loop–loop interactions (kissing loops, pseudoknots) are not represented** (nested structures only). See
  `loop_loop_interactions_assessment.md` (next action).
- Benchmarks (E-004) showed no accuracy gain of kinetic over equilibrium predictors on nascent SHAPE data; the
  scenario checks show the engine can represent the regimes, not that it predicts them accurately in cells.
