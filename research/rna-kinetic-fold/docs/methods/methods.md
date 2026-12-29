# rnakf — Methods (draft v0.2, 2026-10-16)

All numbers below refer to code at the commit that contains this file; parameters marked *assumed* are not
experimentally determined. Literature sources are listed in `reports/literature/literature_database.csv` and the
agent `sources.csv` files.

## 1. Thermodynamic ensemble
- Software: ViennaRNA 2.7.2 (Python API), Turner 2004 parameters, 37 °C, dangles = 2, `uniq_ML = 1`.
- Outputs: MFE; partition function and base-pair probabilities P(i,j); per-nucleotide paired probability
  Σ_j P(i,j) and unpaired probability; positional entropy −Σ_j P log2 P − q log2 q; MEA (γ = 1); centroid;
  probability of MFE; mean base-pair distance.
- Mountain plot: height after position i counts pairs enclosing/opened at i; ensemble-expected version uses P(i,j)
  (verified equal to the sample average of single-structure mountains; `tests/scientific`).
- Alternatives: 1000 seeded stochastic samples (Ding & Lawrence 2003); clustering by base-pair distance (equal to
  squared Euclidean distance between pair-indicator vectors) with average linkage; k ∈ 2..6 by Calinski-Harabasz;
  merged to one cluster when all centroids are < 4 bp apart; cluster centroid = pairs in > 50 % of members (Sfold;
  Ding et al. 2005). Cluster fraction = Monte Carlo estimate with Wilson 95 % interval (sampling error only).
  Stochastic backtracking shortfalls are topped up with further seeded draws (ISS-002).
- Constrained mode: Deigan et al. 2009 SHAPE pseudo-energies (m = 1.8, b = −0.6 kcal/mol), 1-indexed, missing = −999.
- Nascent-RNA option: 3'-most F nucleotides forced unpaired (hard constraints), representing the RNA polymerase
  footprint (benchmark-supported F ≈ 14-18 for E. coli RNAP on TECprobe data; ~15 nt Pol II literature estimate).
- Optional calibration (E-006): isotonic map fitted on bpRNA TR0, selected on VL0; nucleotide-level map applied for
  display only.

## 2. Loop-loop interactions (approximate)
Nested structure S plus at most one crossing helix H (≥ 4 bp) between unpaired nucleotides of different loops of S
(H-type: one strand in a hairpin loop; kissing: both strands in hairpin loops). E(S,H) = E(S) + ΔΔG(H|S), with
ΔΔG = helix stacking (Turner, terminal AU/GU) − hairpin loop energies of host loops + initiation penalty:
pKiss 9.0 (H) / 12.0 (K) + 0.1 per unpaired base (primary); Dirks-Pierce 2003 and Andronescu 2010 parameter sets as
implemented in HotKnots 2.4 (sensitivity). Ensemble: nested Boltzmann samples re-weighted by
Z_S = 1 + Σ_H exp(−ΔΔG/RT) (importance estimator for the restricted state space). Assessment and parameter sources:
`reports/modeling/loop_loop_interactions_assessment.md`.

## 3. Transcription timing (Agent 02)
Gene-level elongation rate ~ truncated lognormal (median 2.5 kb/min, σ_ln 0.44, bounds 0.3-6 kb/min) unless a measured
rate is supplied; optional regional multipliers and explicit pauses with exponential dwell; global multiplier for
scenarios (e.g. R749H 0.3-0.73×). Nucleotide i becomes available when Pol II reaches i + L (exit offset L = 15 nt,
range 12-20); the last L nucleotides are released after a termination dwell. Each timing realisation has its own seed.

## 4. Splicing (Agent 03)
Per intron, a delayed first-order hazard: licensed when Pol II is d nt past the 3'SS (default 26 nt; sensitivity
150/300), then rate ln2/t½ with measured acceptor half-life if supplied, otherwise lognormal prior (median 5 min,
σ_ln 1.15, flagged imputed); optional retention probability. Introns independent. A splice event whose 3'SS has not
emerged is deferred. Splicing removes intron nucleotides from every structure; exon-exon pairs are kept.

## 5. Kinetic engine (`src/rnakf/kinetics/cotrans.py`, v0.2)
- State space: ≤ 30 secondary structures per molecule state (≤ 22 occupied with p ≥ 1e-4 plus ≥ 8 candidate slots
  always including the current MFE); removed mass recorded.
- Candidates from each occupied state: itself; constrained MFE keeping its pairs; helices touching the most recent
  40 nt opened (± refolded); section-5.9 displacement candidates toward the current MFE and 3 seeded Boltzmann samples
  (partial opening of conflicting pairs only, and full opening of conflicting helices, plus compatible target pairs).
- Rates: k_ab = k0 exp(−(E_saddle − E_a)/RT), E_saddle from findpath (width 16; converged on test cases), k0 = 2e5 s⁻¹
  (*assumed*; not identifiable); transitions only between states ≤ 30 bp apart; detailed balance holds.
- Dynamics: master equation solved by matrix exponential between molecule changes (extensions in chunks or per nt;
  splicing events); after transcription, relaxation sampled at 12 log-spaced times with candidate refresh.
- Readouts: occupancy-weighted unpaired probability; H1 macrostate variant (core helices ≥ 3 bp enforced, rest at
  local equilibrium); loop-loop dressing (fast local equilibrium of crossing helices within each nested state;
  *assumed*).
- Deterministic ordering of states (cross-hash-seed regression test).

## 6. Benchmarks and statistics
- Cotranscriptional probing (RMDB; 5 bacterial RNA groups; SHAPE-Seq and TECprobe): replicate averaging after
  90th-percentile scaling; scored window 1..L − F_eval; Spearman (primary) and AUROC (top 25 % vs bottom 50 %);
  group = independent unit; moving-block bootstrap (block 30 lengths) within series; profile or series weighting;
  sign-flip tests across groups; pre-registered decision rules (`reports/validation/benchmark_preregistration_*.md`).
- Structure benchmarks: bpRNA TS0, bpRNA-new, PDB TS1/TS2, ArchiveII ≤ 1000 nt; base-pair P/R/F1/MCC; paired
  bootstrap (ArchiveII by family); Brier scores; reliability tables.
- Section 5.9 scenarios: designed sequences, register-independent signatures, equilibrium comparison.

## 7. Software
FastAPI backend, static JS/SVG frontend, background kinetic jobs (process pool, 2 workers), exports (Vienna, CT, CSV,
JSON, zip bundle with run metadata). Tests: unit, scientific, integration (`pytest`).
