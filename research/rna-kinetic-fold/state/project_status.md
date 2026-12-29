# Project status (updated 2026-10-17) — CORE PROJECT COMPLETE; WAITING STATE

## Verified milestones
- Phases 0-3 complete (foundation, literature/novelty, data, baseline app). Phase 4 engine v0.2 (5.9 competition,
  splicing, loop-loop dressing, deterministic, audited). Phase 6 kinetic explorer UI. Phases 7-9 audits AUD-001..008
  all completed and fixes applied (review_ledger.csv REV-001..008). 79 tests passing.
- Experiments: E-002/E-004/E-007 (development nascent SHAPE: kinetic ≈ D1, no gain over equilibrium); E-003
  (structure benchmark); E-005 (sensitivity); E-006 (calibration; does not transfer across datasets); E-008
  (loop-loop: no improvement; PK1 nts reactive in ligand-free data); E-010 (PK timing; tempered by E-008);
  **E-011 sealed hold-out set A/C** (glycine WT: K − P1 +0.037, 90 % CI 0.017-0.057, inconclusive by prereg;
  H1 − P1 +0.050, CI > 0; sequence-specific across variants; footprint not replicated on glycine; replicated on
  fluoride DMS).
- Figures 1-7 with source data/captions; methods, user guide, limitations (11 items), manuscript draft v0.3; final reports.

## Final results added since last update
- E-012 hold-out set B (SPET-seq, 300 transcripts): full-length equilibrium ≥ intermediate folding even after correcting
  decile 3'-end artefact; kinetic did not help; H-D part 2 supported. Audited AUD-008.
- E-009: pre-registered cross-assay gate failed → uninformative.
- Figure 7 (runtime). Final reports in reports/final/. 79 tests passing.

## Added 2026-10-25
- E-013 (user-requested): polymerase speed vs folding speed on 501 known structures. Kinetic end state worse than
  MFE in all sets (-0.06 to -0.20 F1); predicted traps not supported; speed effect small. See
  reports/final/comprehensive_summary_2026-10-25.md.

## Waiting state
state/COMPLETE created. Awaiting user decision on the lncRNA phase (not started), project licence, auto-resume task.

## Known limitations
See docs/scientific_limitations/README.md (11 items). Project licence not chosen (owner decision).
