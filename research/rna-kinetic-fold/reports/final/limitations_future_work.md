# Limitations and future work (2026-10-16)

Limitations: see `docs/scientific_limitations/README.md` (items 1-11), summarised: Turner-model fidelity dominates error
(noise ceiling ≈ 0.85 vs best ≈ 0.45-0.6); probabilities not calibrated and calibration does not transfer; kinetic engine
coarse-grained with unidentifiable k0; no consistent kinetic advantage on development or hold-out data; loop-loop model
approximate and harmful on benchmarks; splicing predictions untested (E-009 uninformative); evidence base mostly
bacterial in vitro with halted polymerases; few independent RNAs.

Future work (ranked by expected information gain):
1. Replicate-resolved re-analysis of GSE149018 (and similar WT vs slow Pol II data) from raw reads, with
   pre-registration, to test eukaryotic kinetic predictions.
2. Time-resolved cotranscriptional data with actively elongating polymerase (single-molecule or rapid-quench probing)
   — the regime where kinetics should matter most.
3. Finer kinetic state spaces (e.g. helix-level coarse graining with exact enumeration for short windows) to separate
   resolution from kinetics (AUD-002).
4. Probing-aware energy refinement (e.g. reactivity-informed parameter estimation) to move toward the noise ceiling.
5. Proper pseudoknot partition functions (or calibrated loop-loop penalties) evaluated on pseudoknot benchmarks.
6. Conditional probability calibration (by length, family, ensemble diversity).
7. lncRNA structure-function phase — **requires explicit user authorisation** (not started).
