# rnakf: comprehensive summary of the work (2026-10-25)

This is a plain record of what was built, what was tested, what was found and what was not done. Every number
below comes from a committed result file (paths given). Repository: `<repo>`.

## 1. Aim
Build an RNAfold-class predictor that, besides equilibrium folding, models how RNA folds while it is being
made: polymerase speed and pausing, the time each new segment has to fold, base-pair opening and refolding
(§5.9), splicing timing, alternative conformations and loop–loop contacts. Then test, under pre-registration
and independent review, whether this kinetic information predicts measured structures better than
equilibrium folding.

## 2. What was built (software, all working, 79 tests passing)
- **Equilibrium module** (ViennaRNA 2.7.2, Turner 2004): MFE, partition function, pair probabilities,
  MEA/centroid structures, per-nucleotide pairing probability and entropy, SHAPE-guided folding.
- **Alternative conformations**: Boltzmann sampling plus Sfold-style clustering, with population fractions
  and confidence intervals.
- **Footprint mode**: folds only the part of the RNA that has left the polymerase.
- **Loop–loop module** (opt-in): kissing loops and simple pseudoknots, using pKiss/DP03/DP09 energy rules.
- **Kinetic engine**: grows the RNA nucleotide by nucleotide at a sampled or user-set polymerase speed, with
  pauses. Among a set of candidate structures it solves the master equation, with transition rates from
  findpath energy barriers (Arrhenius, k0 = 2×10⁵ s⁻¹). It includes §5.9 strand displacement and partial
  opening, relaxation after transcription, splicing as a delayed hazard, and a deterministic seed.
- **Six §5.9 scenario tests** (S1–S6) covering reversible opening, competition and kinetic vs
  thermodynamic accessibility; all pass.
- **Web application** (FastAPI): structure drawing, alternatives, mountain plot, dot plot, per-nucleotide
  plots, a kinetic trajectory explorer (heat map, stage viewer, scenario comparison), Vienna/CSV/JSON
  exports, and evidence labels (measured / predicted / simulated) everywhere. It is security-hardened:
  workload limits, timeouts, CSP and input validation.
- **Benchmark framework**: pre-registered protocols, block bootstrap, a sealed hold-out set, and run
  metadata (commit and data hash).
- **Documentation**: methods, user guide, 11-item limitations list, reproducibility files,
  manuscript draft v0.3, and 7 publication figures with source data.
- **Auto-resume**: a Windows scheduled task with safety guards. It is now dormant because the project is
  marked complete (`state/COMPLETE`).

## 3. What was tested and found
| Exp. | Question | Result |
|---|---|---|
| E-003 | Accuracy of equilibrium prediction on 10,727 RNAs of known structure | MFE F1 0.52–0.89 depending on set. Centroid +0.014 to +0.020 over MFE. The best of the top-3 alternatives is +0.06 to +0.09 better (oracle upper bound). Probabilities are over-confident. |
| E-006 | Can probabilities be calibrated? | Helps on bpRNA-like data, hurts on PDB. Does not transfer, so it is opt-in only. |
| E-002/E-004/E-007 | Nascent-RNA SHAPE (bacterial, halted polymerase): kinetic vs equilibrium | Equilibrium folding of the emerged, footprint-truncated RNA was best. The kinetic model was no better than a Boltzmann distribution over its own states (K − P1 ≈ −0.02). |
| E-005 | Sensitivity to k0, state count and DrTransformer | Conclusions unchanged. |
| E-008 | Do loop–loop contacts help? | No; slightly worse. Pseudoknot nucleotides were reactive in ligand-free data. |
| E-010 | Fluoride riboswitch pseudoknot timing vs length | Qualitatively plausible; weakened by E-008. |
| E-011 | Sealed hold-out, glycine riboswitch (TECprobe) | WT kinetic − equilibrium +0.037 (90 % CI 0.017–0.057). Inconclusive by the pre-registered threshold and not consistent across variants. |
| E-012 | Sealed hold-out, 300 E. coli transcripts in vivo (SPET-seq) | Full-length equilibrium at least as good as intermediate folding; kinetic model did not help. |
| E-009 | Human WT vs slow Pol II | Two assays disagreed (pre-registered gate failed), so the test is uninformative. |

**Overall**: the central hypothesis (kinetic and processing history improves structure prediction) was **not
supported** by the available data; results were negative or inconclusive. Eight independent audits
(AUD-001 to AUD-008) found and corrected data errors, engine errors (pruning, findpath width), over-claims and
one false statement in a pre-registration amendment. All corrections are logged in `state/review_ledger.csv`
and `state/issue_ledger.csv`.

## 4. The important gap (raised by the user on 2026-10-25)
The intended question was: **does the race between polymerase speed and RNA folding speed predict the final,
real structure?** The tests above did not answer it well:
- Most nucleotide-resolution data came from halted polymerases probed for 30–120 s. The RNA therefore had
  time to equilibrate, which hides any speed effect.
- The kinetic engine was never run on RNAs of known final structure. E-003 tested equilibrium folding only.

So the negative result means "the kinetic model did not help explain probing data of stalled or nascent RNA".
It does **not** yet mean "polymerase speed does not matter for final structures". Experiment E-013 (below)
was added to address this directly.

## 5. Added now: E-013, polymerase speed vs folding speed on known structures
Pre-registered (`reports/validation/E-013_preregistration_speed_vs_folding.md`, commit e594788) before any
result was computed. About 500 RNAs of 30–200 nt with known structures (PDB, bpRNA, ArchiveII). Each was
simulated at 10, 40 and 200 nt/s with 60 s of relaxation, then the final kinetic structure was compared with
the MFE. RNAs were classed as "trapped" (the kinetic structure differs from the MFE and the barrier to the
MFE takes > 60 s to cross) or "equilibrated".

**Result: no improvement. The kinetic prediction was worse than MFE in every set** (full report:
`reports/validation/E-013_speed_vs_folding_results.md`).
| Set | MFE F1 | Kinetic F1 (40 nt/s) | Difference (95 % CI) |
|---|---|---|---|
| PDB (101) | 0.78 | 0.72 | −0.06 (−0.11, −0.02) |
| bpRNA (200) | 0.50 | 0.43 | −0.07 (−0.11, −0.04) |
| ArchiveII (200) | 0.63 | 0.43 | −0.20 (−0.33, 0.00) |

- In 25 % of RNAs the model predicted a long-lived "trapped" structure (barrier ≈ 13 kcal/mol). The known
  structures did not match these traps (F1 0.23 vs 0.49 for MFE).
- Changing speed from 10 to 200 nt/s changed accuracy by only about 0.01–0.02.
- Meaning: as modelled, the speed race creates non-native traps that the known structures do not show. Two
  causes are possible. (1) The model's energy barriers are upper bounds; real RNA refolds faster through
  routes the model lacks, and ions or proteins help. (2) Most known structures come from refolded RNA or
  sequence comparison, which favours equilibrium folds. This data cannot separate the two. In practice,
  equilibrium (MEA/MFE) should stay the recommended prediction of a final structure.
- What would separate them: measurements where speed demonstrably changes the outcome. Examples are
  riboswitch termination at different NTP concentrations or with pause mutants, and measured hairpin
  folding rates to calibrate the model's folding speed. These are the next proposed tests.

## 6. Not done / waiting for the user
- **lncRNA structure–function phase: not started.** It needs your explicit authorisation.
- Project licence: your decision.
- Splicing predictions are untested against data (no usable data; E-009 gate failed).
- Docker image not tested (no Docker on this machine).
- Further speed tests (proposed): (a) speed-dependent outcomes such as riboswitch termination vs NTP
  concentration or pause mutants; (b) calibrating k0 from measured hairpin folding rates.
