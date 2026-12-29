# Model validation report (consolidated; 2026-10-16)

All experiments are registered in `state/experiment_registry.csv`; each has a results report in `reports/validation/`
and outputs in `experiments/`. Pre-registrations: `benchmark_preregistration_v1.md`, `_v2.md`, `_v3_dev.md`
(+ amendments and correction), `_v3_holdout.md` (final; execution notes), `E-009_preregistration_slow_polII.md`.

## 1. Thermodynamic ensemble on reference structures (E-003; 10,727 RNAs; no fitting)
MFE F1 0.52-0.89 by dataset; centroid/MEA +0.01-0.02 over MFE on bpRNA/ArchiveII (CIs > 0), none on PDB; best of
top-3 alternatives (oracle) +0.06-0.09; ensemble per-nucleotide probabilities beat the MFE indicator on Brier score in
every set. Base-pair probabilities are over-confident.

## 2. Probability calibration (E-006; fit TR0, select VL0)
Calibrated on bpRNA TS0 (same distribution); does not transfer: under-confident above ~0.2 on bpRNA-new, ArchiveII and
PDB. Offered only as an opt-in labelled view.

## 3. Cotranscriptional nascent-RNA SHAPE, development data (E-002 → E-004 → E-007, E-005, E-008)
Five bacterial RNAs, E. coli RNAP halted at roadblocks. Equilibrium folding of the footprint-truncated transcript is
the best predictor. Kinetic engine v0.2 and its macrostate variant H1: K − P1 ≈ −0.02 (3/4 core groups CI < 0);
kinetic occupancies add nothing beyond Boltzmann weighting of the engine's own state set (K − D1 ≈ 0). Not rescued by
more states, faster/slower k0, or DrTransformer with per-length dwell. The polymerase footprint (14-18 nt) is the most
robust cotranscriptional signal in TECprobe data. Loop-loop scoring (E-008) does not help and over-predicts the fluoride
pseudoknot in ligand-free data. Several earlier defects were found by independent audits and corrected; the
development analyses are not blind and are reported as such.

## 4. Sealed hold-out (E-011; confirmatory)
Glycine riboswitch (new RNA; DMS; A/C scoring): wild type K − P1 +0.037 (90 % CI 0.016-0.057) — inconclusive by the
pre-registered criterion; H1 − P1 +0.050 (no pre-registered rule); across six variants K − P1 ranges ≈ −0.06 to +0.06
(construct-level mean −0.004, 90 % CI −0.046 to +0.039). Pre-registered footprint test not met on glycine (P1 − P0
positive but small in all 7 constructs). Same-RNA DMS sets: intervals unreliable (few blocks). Strongest defensible
statement: no consistent kinetic advantage; equivalence not confirmed. Audited (AUD-007).
Set B (in vivo E. coli SPET-seq, E-012; 300 transcripts; decile-pooled intermediates): footprint-truncated
intermediate folding did not beat full-length equilibrium (H-A median −0.021; after a post hoc safe-window correction
of the decile 3'-end artefact still −0.012); kinetic predictions worse (K − P1 −0.085, magnitude overstated by the
artefact); mature profiles better predicted by full-length than intermediate folding (H-D part 2 +0.022, CI > 0).
Audited (AUD-008).

## 5. Human WT vs slow Pol II (E-009)
Pre-registered cross-assay gate failed (ΔDMS vs ΔPIP-seq: ρ = +0.014, CI > 0, opposite to required) → uninformative;
the eukaryotic/splicing predictions remain untested against data.

## 6. Model-behaviour checks (not experimental validation)
Section 5.9 scenarios S1-S6 (persistence, replacement, kinetic delay, capture via transient opening, coexistence,
splicing-enabled pairing) pass as automated tests (Figure 5). Engine correctness: detailed balance, Boltzmann limit,
determinism across hash seeds, splice mapping.

## Overall conclusion
The platform reliably delivers equilibrium ensembles, alternatives and a footprint-aware nascent mode. Explicit
cotranscriptional kinetic simulation is implemented and behaves as intended, but on the available nucleotide-resolution
data it does not provide a consistent predictive advantage over equilibrium folding of the emerged transcript; the
splicing-aware predictions could not be tested. These are reported as negative/inconclusive results.
