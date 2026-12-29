# RNA structure / ensemble / kinetic tool assessment (Agent 04, 2026-10-16)

Author: Agent 04 (RNA structure and ensembles). Sources: `agents/04_rna_structure_and_ensembles/sources.csv` (S##).
Verified API usage with real outputs: `agents/04_rna_structure_and_ensembles/vienna_api_notes.md`.
Labels: VERIFIED = executed/inspected here; DOCUMENTED = per cited source; UNVERIFIED = not checked.

## 1. Feasibility on this machine (Windows 11; no C compiler, WSL or Docker)

| Tool | Usable? | Evidence / notes |
|---|---|---|
| ViennaRNA 2.7.2 Python API (S04, S05) | **Yes (VERIFIED)** | mfe, eval_structure, pf, bpp, MEA, centroid, ensemble_defect, pbacktrack (+non-redundant), subopt, subopt_zuker, temperature, SHAPE Deigan/Zarringhalam, `sc_probing` (Deigan/Zarringhalam/Eddy+DMS priors), sc_add_up / sc_add_f / sc_add_exp_f, hard constraints, pfl_fold / pfl_fold_up / probs_window, findpath, simple/naview/circular coordinates, SVG plot, parameter sets (Turner 2004/1999, Andronescu 2007, Langdon 2018) |
| ViennaRNA CLI (RNAfold, RNAplfold, RNAup, Kinfold) | **No (VERIFIED: absent from pip wheel)** | TBI page lists a Windows installer (S03); not installed (system install needs approval) |
| Kinfold (S06) | **No** | needs C build; source exists in ViennaRNA source trees |
| DrTransformer 1.0 (S02) | **Yes (VERIFIED)** | pure Python, MIT; code inspected, run in isolated venv; README example reproduced |
| CoFold (S01) | **Binary no; re-implemented yes** | source downloaded and inspected (S01c); no compiler; formula re-implemented as ViennaRNA soft-constraint callback |
| RNAstructure (S11, S12) | Not tested | Windows CLI/GUI binaries offered (GPL, v6.6); no pip package; Python interface on Windows UNVERIFIED |
| LinearFold / LinearPartition (S07, S08) | **No** | macOS wheel + sdist only / source only (C++); non-fee licence |
| EternaFold (S09) | **No** | parameters are CONTRAfold-format weights, not ViennaRNA `.par` (VERIFIED by file inspection); binary needs build |

## 2. DrTransformer (VERIFIED)
- Install: throwaway venv `python -m venv; pip install ViennaRNA==2.7.2 drtransformer-1.0-py3-none-any.whl` — clean.
  Never installed into project `.env`. Source scan: no network, subprocess, exec/eval; writes only `NAME.drf`/`NAME.log`.
- Usage: `cat seq.fa | DrTransformer --name X --logfile [--t-ext 0.04] [--t-end 3600] [--pause-sites 82=2e3] [--o-prune 0.05] [--k0 1e5] [-T 37]`.
- Output: `.log` = per transcript length, energy-sorted structures, energy, occupancy (start -> end of step), structure ID,
  final distribution; `.drf` = DrForna time course (`id time occupancy structure energy`).
- ABCD example (S14) final: `.(..(((((((((((((((....)))))))))))))))..).(((((((((.......)))))))))...... -42.60 0.9876`,
  matching README.
- Runtime (defaults, 1 core): 73 nt 1.05 s; random 100 nt 3.1 s; random 200 nt 155.6 s (4.7 MB .drf); random 300 nt
  see §2a. Steep, sequence-dependent growth → use on short/medium RNAs or windows; tune `--o-prune`/`--t-fast`.
- Occupancies are **simulated** with a single Arrhenius prefactor (k0); time scales are model-dependent.

### 2a. rand300 runtime
Random 300 nt with defaults did **not finish**: stopped manually after ~24 min of wall time (15:48 to 16:12) at transcript length 286/300 (log at that point: 0.48 MB, .drf: 2.5 MB). Treat about 10 min as the practical per-sequence budget at around 200 to 300 nt for random-like sequences with default pruning.

## 3. CoFold: formula from source and ViennaRNA re-implementation
From CoFold `lib/fold.c::separationModifier` (VERIFIED, identical in tarball and GitHub mirror):
```
s(d) = alpha*exp(-d/tau) + 1 - alpha,  d = j - i
E' = s*E  if E <= 0 ;  E' = (2 - s)*E  if E > 0   (int truncation, dcal/mol)
```
Applied in the MFE recursion only to: hairpin of (i,j); interior/stack/bulge loop closed by (i,j); multiloop closing
term (closing stem + MLclosing). Defaults from README / arXiv (S01b): alpha = 0.5, tau = 640.
Discrepancy: arXiv Eq. 12/13 multiply energies by gamma(d) = alpha(e^{-d/tau} - 1) + 1 (= s) without the sign-dependent
(2 - s) factor. Our implementation follows the code. CoFold changed only `fold.c`, so its partition function is
plain RNAfold (inferred from README "changed files").

ViennaRNA implementation (`agents/04_rna_structure_and_ensembles/scripts/cofold_like.py`):
`fc.sc_add_f(cb)` returning `scaled(E) - E` for `RNA.DECOMP_PAIR_HP / _IL / _ML` (loop energies from a second plain
fold_compound via `eval_hp_loop`, `eval_int_loop`, and `RNA.E_MLstem(rtype, S[j-1], S[i+1], P) + P.MLclosing`), plus
`fc.sc_add_exp_f` (Boltzmann factor exp(-10*delta/kT_cal)) to obtain a CoFold-like ensemble.
Checks: independent loop-by-loop re-evaluation equals DP MFE for 5/5 test sequences (50–1000 nt); long-range pairing
reduced as expected (random 1000 nt: MFE -297.0 -> -251.5, bp distance 391). Cost ~75–100x RNAfold (1000 nt 116 s).
**Not validated against the CoFold binary** — label as "CoFold-like (re-implemented)".

## 4. Recommended baselines
1. RNAfold MFE (ViennaRNA 2.7.2, Turner 2004, 37 °C, dangles 2).
2. Same-model ensemble baselines: MEA (gamma 1, with sweep), centroid (S18), per-nt P(unpaired), seeded Boltzmann samples.
3. Local folding (RNAplfold-style `pfl_fold_up`; W/L tuned on training split only) — strong baseline for long transcripts (S15).
4. CoFold-like (alpha 0.5, tau 640).
5. DrTransformer (kinetic cotranscriptional) on short/medium sequences; transcription-rate scenarios explicit; pauses only where measured.
6. Probing-constrained: Deigan (m 1.8, b -0.6; S10), Zarringhalam (beta 0.89; S13), Eddy+DMS priors — never scored against
   the same probing data used as constraints.
Optional if toolchains become available: Kinfold, LinearPartition, EternaFold, RNAstructure.

## 5. Scoring against probing data
- Primary: AUROC (Mann–Whitney) of predicted P(unpaired) vs reactivity-derived labels (pre-registered binarization, e.g.
  top 25% reactive vs bottom 50%, middle excluded; report cutoff sensitivity). Equivalent: AUROC of reactivity separating
  predicted unpaired vs paired.
- Secondary: Spearman(reactivity, P(unpaired)); AUPRC; nucleotide-specific analysis (DMS: A/C); calibration/Brier of
  P(unpaired) vs binarized reactivity, remembering reactivity != base pairing.
- Aggregate per transcript/window; CIs by bootstrapping genes, not nucleotides; exclude low-coverage/primer regions;
  record normalization and missingness. With reference structures: bp P/R/F1/MCC (± slip), ensemble defect, expected F1.
  Relevant prior evaluation: Sükösd et al. 2013 (S16).
- Compare MFE (binary) and ensemble (continuous) predictions separately; AUROC favours continuous scores.

## 6. API gotchas (VERIFIED; details in vienna_api_notes.md)
1-indexed bpp and probing vectors; negative = missing reactivity, NaN is NOT missing; pass a fresh `RNA.md()` after
`params_load_*` (stale-parameter result observed); soft-constrained energies include pseudo-energies; `md.uniq_ML=1`
for sampling; `subopt_zuker` stderr noise; `plot_layout` has no Python accessors; callbacks must not evaluate on the
same fold_compound.

## 7. Limitations
No compiled tools tested; DrTransformer timed on random sequences and one designed example; all probing examples
use synthetic reactivities; Deigan/Zarringhalam parameters not tuned. Open items: `agents/04_rna_structure_and_ensembles/unresolved_questions.md`.
