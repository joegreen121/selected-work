# Scientific limitations (living document; updated 2026-10-16)

1. **Energy model.** Turner 2004 nearest-neighbour parameters (1 M NaCl reference). Mg²⁺, crowding, proteins (RBPs),
   modifications and ligands are not modelled. Replicate noise ceilings (0.84-0.89 Spearman) far exceed the best
   prediction (~0.46) on nascent SHAPE data: most reproducible signal is unexplained by any energy-model predictor.
2. **Probabilities.** Boltzmann probabilities under the model are over-confident against reference structures; a
   bpRNA-fitted calibration map helps bpRNA-like RNAs but harms crystal-structure RNAs (E-006).
3. **Kinetics.** The cotranscriptional engine is a coarse-grained master equation over ≤ 30 sampled structures with
   findpath barriers and one attempt frequency k0 (not identifiable). On bacterial in vitro nascent SHAPE data its
   occupancies add no information beyond Boltzmann weighting of its own state set (E-007), and it does not outperform
   equilibrium folding of the emerged, footprint-truncated transcript. Elongation rate (5-30 nt/s) had no detectable
   effect there. Simulated trajectories are not observed trajectories.
4. **Splicing.** Splicing is a delayed first-order hazard per intron with literature priors; introns independent.
   Splicing-related structural predictions have NOT been validated against data yet (GSE149018 test pending).
5. **Loop-loop interactions.** Approximate two-level model (≤ 1 crossing helix, literature penalties from pKiss /
   Dirks-Pierce / Andronescu; effective H-type initiation spans ~3.5-10 kcal/mol across models). Reproduces the
   reported fluoride-riboswitch pseudoknot window within ~4-5 nt (E-010, no fitting); benchmark ablation (E-008) pending.
   Kinetic treatment assumes fast loop-loop equilibration within nested states (rates unmeasured).
6. **Data scope.** Validation data are mostly bacterial RNAs transcribed in vitro by E. coli RNAP with halted
   complexes (5 independent RNAs); structure benchmarks use comparative/crystal annotations. Eukaryotic Pol II and
   cellular conditions are untested so far.
7. **Statistics.** With 4-5 independent RNA groups, population-level generalisation claims are not possible; results
   are reported per RNA with block-bootstrap intervals.
8. **Not novel.** Cotranscriptional folding prediction, kinetic ensembles and structure-based splicing prediction
   exist (reports/literature/novelty_assessment.md). The contribution is the integration plus a rigorous,
   pre-registered benchmark with honest negative results.
9. **Loop-loop model false positives.** After correcting the pKiss loop term, random 100-nt sequences still receive
   P(any crossing helix) of 0.01-0.94 (median ≈ 0.66). The loop-loop output is therefore shown as an approximate
   relative score, not a calibrated probability, pending benchmark evidence (E-008) and comparison with dedicated
   pseudoknot predictors (pKiss/IPknot not installable on the development machine).
10. **Loop-loop model fails the benchmark (E-008).** It does not improve, and mostly worsens, nascent-reactivity
    prediction; for the fluoride riboswitch it pairs PK1 nucleotides that are reactive in ligand-free data. The E-010
    timing similarity is therefore not validation. The feature is opt-in/exploratory.
11. **Eukaryotic/slow-Pol II test uninformative (E-009).** In the processed GSE149018 files, WT-vs-slow Pol II changes in
    DMS and PIP-seq structure scores do not agree (pre-registered gate failed), so the kinetic model's eukaryotic
    predictions remain untested against data.
