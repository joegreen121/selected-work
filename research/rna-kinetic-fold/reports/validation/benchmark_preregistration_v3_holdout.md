# Pre-registration v3-holdout (FINAL — committed before any sealed file is parsed)

Status: FINAL 2026-10-16. Model/engine frozen at commit 018c0caf823c3cfc6b20dacd19f28e904020fb74 (rnakf 0.2.0). Hold-out contents known only from metadata (`data/metadata/holdout_catalog.csv`); no
reactivity/count values have been read. Checksums: `data/raw/holdout_sealed/SHA256SUMS.txt` (verify before use).

## Model freeze (applied)
E-008 did not meet its criterion, so the primary predictor set is {P0 eq_full, P1 eq_footprint, P4 MFE_footprint,
K kinetic (engine v0.2 defaults: max_states 30, prune 1e-4, findpath width 16, k0 2e5), H1 macrostate}; P1pk_pkiss and
Kpk_pkiss are secondary only. H-C is therefore secondary. No parameter is tuned on hold-out data. Hold-out integrity:
verify SHA256 against data/metadata/holdout_SHA256SUMS.txt before parsing.

## Data and processing
A. Glycine riboswitch (BSUGLY_DMS, TECprobe-VL, E. coli RNAP, biotin-SAv roadblocks, probe 120 s):
   primary set = wild type, glycine:none (BSUGLY_DMS_0001); secondary = variants without glycine (0003/5/7/9/11/13);
   ligand conditions excluded. Footprint F_model 18, F_eval 20 (as development). Depositor quality flags honoured.
   DMS: score A and C positions only. Lengths with < 15 scored A/C positions skipped.
B. SPET-seq in vivo E. coli nascent transcriptome (GSE95567, RNA Framework RC per intermediate) and in vivo mature
   DMS-seq comparator: in vivo RNAP actively elongating; v = 45 nt/s (literature-typical E. coli in vivo rate;
   sensitivity 25/60); F_model 14, F_eval 14. Reactivity per position = RT-stop count / coverage (RNA Framework
   rf-count convention: counts assigned to the modified nucleotide), A/C only, positions with coverage ≥ 50, ≥ 15 such
   positions per intermediate; 90 % winsorised scaling per intermediate. Sensitivity: index shift ±1.
   Unit of independence = transcript (gene); analyses aggregate intermediates within transcript first.
   rrlB (23S rRNA) and rnpB in vitro intermediates reported separately (descriptive).
C. Same-RNA DMS sets (CBAG4P/CRCBFL/PFLZTP/SRPECLI_DMS): cross-chemistry robustness only; not counted as new RNAs.

## Hypotheses and decision rules (Spearman; block bootstrap for A; transcript bootstrap for B)
H-A (footprint; replication of the development finding): P1 − P0 > 0 with 95 % CI > 0 on glycine WT, and on
    SPET-seq in vivo (median over transcripts, transcript-level bootstrap).
H-B (no kinetic gain; equivalence): K − P1 lies within (−0.03, +0.03) with 90 % CI inside the bounds (TOST-style) on
    glycine WT and on SPET-seq. A CI entirely > +0.03 would be reported as a kinetic gain (contradicting dev results).
H-C (loop-loop; only if E-008 positive): P1pk − P1 > 0 with CI > 0 on glycine WT.
H-D (nascent vs mature, in vivo): for SPET-seq intermediates, footprint equilibrium of the intermediate (P1) predicts
    nascent reactivity better than equilibrium of the full-length mature transcript evaluated on the same positions;
    and the mature DMS-seq profile is better predicted by full-length equilibrium than by intermediate folding.
All results reported regardless of outcome; failures of H-A would indicate the footprint finding does not generalise.

## Execution order (fixed)
1. Verify checksums. 2. Build hold-out profiles with `scripts/data/build_holdout.py` (same curation rules as v2;
DMS A/C-only scoring). 3. Run `run_cotrans_benchmark_v2.py --data data/benchmarks/holdout_v1 --ac-only
--prereg reports/validation/benchmark_preregistration_v3_holdout.md` for set A and C. 4. Run
`scripts/benchmarks/run_spetseq.py` for set B. 5. Analyse with the decision rules above; report every outcome.

## Execution notes (appended during execution; no hold-out score had been computed at this point)
- 2026-10-16: checksums verified (29/29). First build labelled all glycine variants "wt" because the development
  mutant parser did not recognise hold-out naming ("U81G, U179G variant", "delta P0 variant", "C69A variant").
  Fixed in build_holdout.py before any scoring so that the primary set is BSUGLY_DMS_0001 only, as pre-registered.
- 2026-10-16 (feasibility amendment for set B, written BEFORE any SPET-seq/DMS-seq RC value was read; only tar member
  names were listed: one folder per transcript with intermediates 1..10 .rc, rnpB/rrlB files named by 3' end):
  set B is restricted to transcripts whose full-length RC sequence is ≤ 600 nt; eligibility = ≥ 3 intermediates with
  ≥ 15 A/C positions of coverage ≥ 50 (coverage only; reactivity not inspected for eligibility); up to 300 eligible
  transcripts sampled at random (seed 20261016). Kinetic K for in vivo actively elongating RNAP: v = 45 nt/s, exit
  offset 14, no dwell (readout at the intermediate length). If the RC "intermediates" are not 3'-truncated sequences
  (i.e., all intermediates carry the full-length sequence), the intermediate 3' end is taken from the last covered
  position, and this is reported.
- 2026-10-16: first set-A run crashed in a worker before any scoring (variable shadowing in the loop-loop dressing
  block of the runner, only reachable when loop-loop and kinetic predictors run together). Fixed (rename) and re-run;
  no hold-out scores existed from the crashed run.
- 2026-10-16: first set-B run aborted while parsing (no scores computed): GSE95567 RC files use an undocumented legacy
  layout (marker "[efrtc]"). Determined from byte structure only (file sizes, headers, the unambiguous
  multi-transcript Mature.rc): no per-transcript read count, uint64 total before the marker. Reader extended (tested);
  intermediates carry the full-length sequence, so the pre-registered contingency applies (3' end = last covered
  position). Set B re-run.
- Correction (AUD-007): the execution-notes header states no hold-out score had been computed; this is false for the
  RC legacy-reader note, which was written after the set-A scores existed (set B scores had not been computed).
  SRPECLI_DMS (set C) was not scored (unknown roadblock excluded by the runner's primary-set rule).
