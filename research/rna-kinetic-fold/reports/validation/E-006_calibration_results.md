# E-006 results — probability calibration (isotonic, fit on bpRNA TR0, selected on VL0)

Date 2026-10-16. Code `scripts/benchmarks/run_calibration.py`; outputs `experiments/E-006_calibration/`; map
`models/release/calibration_v1.json`. Fit: 3,000 TR0 RNAs (≤ 500 nt); selection: VL0 (isotonic beat Platt on
log-loss for both levels); evaluation: held-out sets, no refitting.

## Results (pair level; ECE = expected calibration error, 10 bins)
| set | ECE raw → cal | Brier raw → cal |
|---|---|---|
| bpRNA TS0 | 0.146 → 0.006 | 0.155 → 0.101 |
| bpRNA-new (family-held-out) | 0.111 → 0.034 | 0.133 → 0.105 |
| ArchiveII | 0.102 → 0.051 | 0.136 → 0.114 |
| PDB TS1 | 0.081 → 0.106 (worse) | 0.123 → 0.131 (worse) |
| PDB TS2 | 0.038 → 0.180 (worse) | 0.072 → 0.128 (worse) |
Nucleotide level shows the same pattern (bpRNA-new ECE 0.170 → 0.046; PDB TS2 0.051 → 0.182).

## Interpretation
Turner-model probabilities are over-confident relative to bpRNA/ArchiveII comparative annotations, and a monotone map
fitted on bpRNA corrects this, including for families not in training. But for PDB-derived structures the raw
probabilities are already reasonably calibrated and the bpRNA map makes them worse. "Calibration" is therefore
reference-set specific: annotation quality and RNA class differ between bpRNA (many long rRNA/comparative
annotations) and PDB (well-folded, structurally determined RNAs).

## Product decision
Calibrated probabilities are offered only as an opt-in, labelled view ("calibrated to bpRNA comparative annotations;
worsens calibration on crystal-structure RNAs"), never as the default. Default display stays the Turner-model
Boltzmann probability with a statement that it is a model probability, not a probability of correctness.

## Limitations / next steps
Single global map (no conditioning on length, family or ensemble diversity); TR0 subsample ≤ 500 nt; PDB sets small
(n = 62/39 RNAs). Conditional calibration (e.g., by ensemble defect) is future work.

## Correction after inspecting reliability diagrams (Figure 6; 2026-10-16)
The summary ECE values above are dominated by the very large number of low-probability candidate pairs. The full
reliability diagrams (`experiments/E-006_calibration/reliability_tables.csv`, Figure 6) show that the bpRNA-fitted map
**overshoots**: on bpRNA-new, ArchiveII and PDB, calibrated pair probabilities above ~0.2 are systematically
*under*-confident (e.g. bpRNA-new: calibrated 0.45 → observed 0.55; 0.65 → 0.76; PDB: 0.35 → 0.62), whereas raw
Turner probabilities are over-confident (bpRNA-new raw 0.85 → 0.48). The earlier statement that the map "corrects"
over-confidence for bpRNA-like RNAs is therefore overstated: it improves the low-probability range and aggregate
scores but is not calibrated at intermediate/high probabilities on any held-out set. The opt-in view is relabelled
accordingly; a better-founded calibration (e.g. fitted on a length/family-matched split, or conditional on ensemble
diversity) is future work.
Check: on bpRNA TS0 (same distribution as the TR0 training split) the calibrated curve lies on the diagonal (e.g.
0.451 → 0.436, 0.736 → 0.744), confirming the implementation is correct; the failure is **distribution shift**: raw
model over-confidence is weaker on family-held-out bpRNA-new, ArchiveII and PDB than on TR0, so a TR0-fitted map
over-corrects there. Calibration of Turner probabilities does not transfer across reference datasets.
