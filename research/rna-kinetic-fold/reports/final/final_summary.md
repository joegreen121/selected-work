# rnakf — final project summary and completion report (2026-10-17)

## What was built
An RNAfold-class research platform (`rnakf` 0.2.0) with:
- equilibrium ensembles (ViennaRNA 2.7.2): MFE, pair probabilities, MEA/centroid, per-nucleotide probabilities,
  positional entropy; Sfold-style alternative conformations with Monte Carlo fractions; SHAPE-constrained mode;
  footprint-aware nascent-RNA mode; opt-in calibrated and loop-loop (pseudoknot/kissing) views;
- a splicing-aware cotranscriptional kinetic engine (master equation over structure states; findpath barriers;
  section-5.9 displacement / partial-opening competition; transcription timing and splicing hazards; deterministic);
- a web application (structure, alternatives, mountain, dot plot, per-nucleotide, kinetic trajectory explorer,
  scenario comparison) with evidence labelling and complete exports/run metadata;
- a reproducible, pre-registered benchmarking framework, 12 experiments (E-002..E-012), 8 independent audits (AUD-001..008), 7 publication figures.

## What was found (honest summary)
1. Equilibrium ensembles are more informative than single MFE structures, and the ranked alternatives often contain a
   better structure; model probabilities are over-confident and calibration does not transfer across datasets.
2. On development nascent-RNA SHAPE data (bacterial, in vitro, halted RNAP), equilibrium folding of the emerged,
   footprint-truncated transcript was the best predictor; kinetic occupancies added no information beyond the
   engine's state set.
3. On the sealed hold-out: glycine riboswitch wild type showed a kinetic advantage (+0.037, inconclusive by the
   pre-registered rule) but no consistent advantage across variants; in living E. coli (SPET-seq), nascent
   profiles were at least as well predicted by full-length equilibrium as by intermediate folding even after
   correcting the decile 3'-end artefact, and kinetic predictions did not help.
4. The approximate loop-loop model did not improve predictions.
5. The human WT vs slow Pol II test was uninformative (assays disagreed); splicing-related predictions remain
   untested against data.
The central hypothesis — that kinetic/processing history improves structure-ensemble prediction — is **not supported**
by the available nucleotide-resolution data; the evidence is negative or inconclusive. The platform remains useful as
an ensemble predictor and as an explicitly labelled scenario explorer.

6. (Added 2026-10-25, E-013) On 501 RNAs of known structure, the kinetic end state predicted the known structure
   worse than MFE (-0.06 to -0.20 F1); model-predicted kinetic traps were not supported; speed had little effect.

## Deliverables (index)
Code `src/`, `app/`; tests `tests/` (79 passing); reports `reports/` (literature, data, validation, audits, final,
publication manuscript draft v0.2); figures `figures/publication/figure_01..07`; docs `docs/` (methods, user guide,
limitations, reproducibility); state `state/` (status, decisions, issues, reviews, experiments, data, figures,
release checklist).

## Not completed / blocked (with reason)
- Docker image not tested (no Docker on the build machine).
- Splicing/eukaryotic validation: no usable processed data (E-009 gate failed); requires raw-read re-analysis.
- Project licence: owner decision.
- lncRNA structure-function phase: **not started; awaiting explicit authorisation.**

## Waiting state
On completion of this report the project creates `state/COMPLETE`, which stops the auto-resume task, and waits for the
user's decision on the lncRNA phase.
