# AUD-008 — Independent audit of hold-out set B (E-012, E. coli SPET-seq in vivo)

Auditor: Agent 09 (independent scientific audit). Date: 2026-10-17.
Scope: pre-registration timing, runner/reader conformance, validity of the inferred intermediate 3' end, independent
recomputation and length/3'-window sensitivity, then (only afterwards) assessment of
`reports/validation/E-012_holdout_setB_results.md`.
Independence: Part 1 (sections 1-5) was written before the E-012 report was opened. Part 2 (section 6) was written
after reading it. Nothing in project source, data or reports was modified; auditor scripts and outputs are in
`agents/09_independent_scientific_audit/aud008_*`.

---------------------------------------------------------------------------------------------------------------------
## PART 1 — findings written BEFORE reading the E-012 report

### 1. Pre-registration timing (git history and file times)

| Event | Commit / file time (+0300) |
|---|---|
| FINAL hold-out pre-registration | fd664d6, 2026-10-16 18:20:29 |
| Set-B feasibility amendment ("written BEFORE any SPET-seq/DMS-seq RC value was read") | ad2ccdd, 18:22:27 |
| Set-B runner `scripts/benchmarks/run_spetseq.py` committed | 4e0ba39, 18:23:32 (file mtime 18:23:30, unchanged since) |
| Legacy RC reader (`rc.py`) + legacy-RC execution note ("3' end = last covered position") | 5fbaaf1, 18:40:01 (rc.py mtime 18:39:44) |
| `eligibility.csv` written by the run (git-ignored, not committed) | mtime 18:46:55 |
| `scores.csv`, `summary.json`, `run_info.json` written | mtime 2026-10-17 00:26:14-15; first committed 63087ad 00:27:18 |
| `run_info.json` wall time | 20 771 s → run started ≈ 18:40, i.e. immediately after 5fbaaf1 |

Verdict: both the feasibility amendment and the legacy-RC execution note were committed before `scores.csv` existed
(`git log --diff-filter=A` shows scores.csv first appears in 63087ad). The amendment pre-dates the runner, and the
"last covered position" contingency was pre-specified in the amendment (18:22), not invented after the data were seen.
The legacy-RC note was written after the reader had parsed RC files (by necessity: the layout had to be inferred from
bytes), so the auditor cannot verify that no coverage/count values were looked at; the note claims only byte-structure
inspection. No later edits to the runner or reader occurred.

Provenance defects (minor):
- P1. `run_info.json` records `git_commit` = 4178d32 (19:39:48), which is HEAD at the END of the run, not the code
  that ran (5fbaaf1 state at ≈18:40). The runner calls `git rev-parse HEAD` after scoring. During the run, 5f7a154
  (19:19) changed `src/rnakf/kinetics/cotrans.py`, `timing.py`, `folding/thermo.py` (ignoring CRLF changes: an RNG
  lock around `RNA.init_rand`+`pbacktrack`, bounded rate rejection sampling). Pool workers were spawned at ≈18:47 and
  import `rnakf.kinetics.cotrans` on their first task, so they used the pre-19:19 code; the later changes do not alter
  single-threaded results for this runner (rate sampling is not used; the lock is a no-op per process). Effect on
  results: none expected; effect on provenance: the recorded commit is wrong and should be corrected to 5fbaaf1.
- P2. `eligibility.csv` is git-ignored; it is needed to reproduce the sample (and its full-length column is needed
  for any length analysis). It should be committed (it contains only lengths/counts, no reactivities).

### 2. Runner and reader vs pre-registration

Source: `scripts/benchmarks/run_spetseq.py` (4e0ba39), `src/rnakf/data_processing/rc.py` (5fbaaf1),
`reports/validation/benchmark_preregistration_v3_holdout.md` (set B + amendment).

| Pre-registered item | Implementation | Conformance |
|---|---|---|
| Full-length ≤ 600 nt | `len(full) <= MAX_LEN` (600) | yes |
| ≥ 3 intermediates with ≥ 15 A/C at coverage ≥ 50 | `len(inters) >= 3`, `reactivity()` A/C, cov ≥ 50, ≥ 15 | yes at eligibility; but scoring re-filters to positions ≤ L−14, so 2/300 sampled transcripts end with < 3 scored intermediates (min 2) |
| Coverage only for eligibility | eligibility uses `reactivity()` which returns None if the 90th percentile of counts/coverage is 0 | technically reads reactivity (q90 > 0 check); negligible |
| Random 300, seed 20261016 | `default_rng(SEED).choice(..., replace=False)`, sorted | yes |
| Reactivity = RT-stop count / coverage, rf-count convention | `counts/coverage` at position i | yes (convention not independently verified for legacy files; index-shift ±1 sensitivity, pre-registered, NOT run) |
| A/C only, 90 % winsorised scaling per intermediate | yes (`min(r/q90, 1)`) | yes |
| F_model = F_eval = 14 | P1 = eq of `seq[:L-14]`, scored on positions ≤ L−14; K grown to L−14 | yes |
| v = 45 nt/s, exit offset 14, no dwell | `times = (i + 14)/45`, dwell 0 | yes |
| Sensitivity v = 25 / 60 nt/s | not implemented | **missing** |
| Sensitivity index shift ±1 | not implemented | **missing** |
| Unit = transcript; aggregate within transcript first; transcript bootstrap | mean of Spearman within transcript, bootstrap over transcripts (4000) | yes |
| H-A "median over transcripts" | runner reports the **mean** over transcripts | **deviation** (see §4: conclusion unchanged) |
| H-B TOST, 90 % CI within ±0.03 | 90 % percentile CI, equivalence flag | yes |
| H-D part 1: P1 vs full-length equilibrium on the same nascent positions | `P1 − Pmature_eq_fulllength` | yes |
| H-D part 2: mature DMS-seq profile, full-length eq vs intermediate folding | not implemented (DMS-seq tar present in `data/raw/holdout_sealed/geo_gse95567_spetseq/`) | **missing** |
| rrlB / rnpB in vitro intermediates, descriptive | not implemented | **missing** |

Other implementation notes:
- `full` is the longest sequence among a transcript's RC files; since all intermediates carry the full sequence this
  is the annotated reference sequence (extracted by the depositors from U00096.2; Incarnato et al. 2017 Methods).
  For operon-internal genes the nascent chain also contains upstream genes; all predictors fold the gene sequence
  only. This is a common limitation of P0/P1/K/Pmature, not a differential bias, but it caps all correlations.
- Transcript-level differences are computed as difference of transcript means taken per predictor (pivot mean).
  K has 5 NaN intermediates; pairing within intermediate first changes K−P1 by 0.0002 (§4). Immaterial.
- The RC legacy reader accepts the first candidate layout that consumes the file exactly; (False, 8) is tried first
  and was established on the multi-transcript Mature.rc. Exact consumption by a single-entry file is a weak test (a
  per-transcript uint64 read count and a uint64 EOF total are the same 8 bytes), but for these files the two
  interpretations give identical sequence/count/coverage arrays, so scoring is unaffected.
- The auditor's re-implementation (independent bpp→unpaired code) reproduced E-012 P0, P1 and Pmature transcript means
  exactly (0.3096 / 0.2773 / 0.3171; `aud008_setB_window_sensitivity_output.txt`, window W_full), confirming parsing,
  reactivity, windowing and predictor code for the equilibrium predictors.

### 3. Is "last covered position" a valid 3' end for SPET-seq? — No; it is a systematic over-estimate

What SPET-seq intermediates are (Incarnato et al. 2017, NAR 45:9716, doi:10.1093/nar/gkx617; read via the OUP article
page, untrusted web content, quoted passages): DMS-treated nucleoid RNA; a pre-adenylated adapter is ligated to the
nascent 3' end and primes RT; cDNA size-selected 40-200/200-400/400-600 nt; paired-end sequencing, where the reverse
mate gives "the 3′-end of the nascent transcript (RNA Polymerase position)" and the forward read the RT stop;
"forward reads were split into separate SAM files for each transcription intermediate"; for the transcriptome
analysis "genes were split into 10 equally sized deciles"; "the intrinsic limitation of SPET-seq is to allow the
resolution of the 3′-most portion of nascent RNA chains only". The GEO page (GSE95567) could not be fetched
(reCAPTCHA interstitial); the per-gene files named 1..10 are therefore, by the paper's description, decile pools.

Consequences:
1. Each per-gene RC file pools chains whose RNAP position lies anywhere in decile k, i.e. 3' ends spread over
   ((k−1)·len/10, k·len/10]. The last covered position is the *maximum* 3' end in the pool, not a typical one.
2. Empirical confirmation from the E-012 data (`aud008_setB_recompute_output.txt`): inferred L − ceil(k·len/10) has
   median −6 nt, IQR −6 to −5, max 0, for 2 395 scored intermediates; i.e. L sits at the upper decile edge (a constant
   ≈ 6-nt offset, likely trimming/adapter or decile-edge convention, unexplained). Coverage at L itself is tiny
   (median 9 reads, 24 % ≤ 2 reads) vs median 250 reads 20 nt upstream (`aud008_setB_window_sensitivity_output.txt`):
   L is defined by the extreme tail of the 3'-end distribution.
3. Size of the error: decile width = len/10, median 36 nt (range 6-60 nt) for the 300 sampled transcripts. If RNAP
   positions are roughly uniform within a decile, the mean chain is ≈ len/20 (median ≈ 18 nt, up to 30 nt) shorter
   than L — comparable to or larger than the 14-nt footprint that P1/K are designed to model. The population is also
   heterogeneous in length, which no single-length predictor represents.
4. Decile 10 (12.4 % of intermediates) has L = full length, so P0 ≡ Pmature there by construction (P0−Pmature = 0.0000
   exactly), diluting H-D part 1 contrasts toward P1−P0.

Expected direction of bias:
- Positions in (true end − 14, L − 14] are, for a large share of the pooled chains, inside the RNAP (protected from
  DMS / not single-stranded in solution) or not yet synthesized; their reactivity comes only from the longest chains.
  Short-context predictors (P1, K, H1 — folded to L−14) tend to predict these 3'-proximal positions as unpaired
  (dangling 3' tail of the folded fragment), which is penalised if they are protected or paired in most chains;
  P0 and especially Pmature can pair them with downstream sequence. So the mis-specified 3' end biases the window
  against P1/K/H1 and in favour of P0/Pmature, i.e. in the direction of the observed results. It cannot by itself
  create the P0 > P1 ordering in the 5' part of the window.
- The footprint offset is effectively mis-calibrated: the pre-registered F = 14 assumes the 3' end is known; with L
  over-estimated by ~len/20 the "true" exit-channel boundary for the mean chain is ≈ L − 14 − len/20.
- Because L is too long for most chains, P0/P1/K all fold more sequence than exists; this makes all intermediate
  predictors more mature-like and shrinks nascent-vs-mature contrasts (biasing H-D part 1 toward the null).

Net: the contingency was pre-registered (good), but it is not a valid 3' end for decile-pooled SPET-seq files and the
resulting comparisons are not a clean test of the footprint/kinetic hypotheses. Results must be labelled as
"3' end = upper decile edge (inferred), pooled over decile chain lengths".

### 4. Independent recomputation from scores.csv (`aud008_setB_recompute.py`, output `..._output.txt`)

300 transcripts, 2 395 intermediates, 11 975 rows; median full length 360 nt; median 8 scored intermediates per
transcript; median 71 scored A/C positions per intermediate. Bootstrap: 4 000 transcript resamples.

| Contrast (transcript-level) | Mean [95 % CI] | Median [95 % CI] | summary.json |
|---|---|---|---|
| Transcript-mean ρ: P0 0.310, P1 0.277, K 0.193, H1 0.217, Pmature 0.317 | | | matches |
| H-A P1 − P0 | −0.0323 [−0.0396, −0.0252] | −0.0212 [−0.0258, −0.0169] | −0.0323 [−0.0401, −0.0250] |
| H-B K − P1 (90 % CI) | −0.0846 [−0.0926, −0.0767] | −0.0841 [−0.0912, −0.0749] | −0.0846 [−0.0924, −0.0768] |
| H1 − P1 | −0.0600 [−0.0682, −0.0516] | −0.0631 | −0.0600 |
| H-D1 P1 − Pmature | −0.0398 [−0.0501, −0.0294] | −0.0281 [−0.0374, −0.0228] | −0.0398 |
| P0 − Pmature | −0.0075 [−0.0150, −0.0001] | −0.0041 [−0.0121, +0.0030] | n/a |
| K − Pmature | −0.1244 [−0.1374, −0.1116] | −0.1190 | n/a |

Point estimates match summary.json exactly; CIs match to bootstrap noise. Using the pre-registered median for H-A does
not change the decision (H-A fails, CI < 0). H-B: not equivalent; K is worse than P1 by ≈ 0.085 (CI entirely below
−0.03): a kinetic *loss*, not equivalence. H-D part 1 fails (P1 worse than full-length equilibrium).

Length sensitivity (paired within intermediate, transcript bootstrap, means):

| Subset | n tx / int | P1−P0 | K−P1 | P1−Pmature | P0−Pmature |
|---|---|---|---|---|---|
| all | 300 / 2395 | −0.032 | −0.084 | −0.040 | −0.008 |
| L ≤ 0.5·len (deciles 1-5) | 266 / 1012 | −0.029 [−0.040, −0.018] | −0.090 | −0.052 [−0.067, −0.038] | −0.024 [−0.036, −0.011] |
| L ≤ 0.7·len | 289 / 1537 | −0.038 | −0.083 | −0.055 | −0.018 |
| L ≤ len − 50 nt | 269 / 1814 | −0.022 | −0.093 | −0.035 | −0.013 |
| deciles 6-10 | 300 / 1383 | −0.025 | −0.079 | −0.023 | +0.002 |
| last decile (L = len) | 298 / 298 | −0.021 | −0.064 | −0.021 | 0.000 (identical) |

Per decile (intermediate level, descriptive): P1−Pmature −0.155 (k=1), −0.113 (k=2), −0.043 (k=3), then −0.01 to
−0.03; P0−Pmature −0.074 (k=1), −0.049 (k=2), ≈ 0 from k ≥ 6. The conclusions do not depend on including long
intermediates: restricting to intermediates well below full length makes P1, P0 and K *worse* relative to Pmature.
The mature full-length fold is the best (or tied-best) predictor of nascent reactivity at every decile, and its
advantage is largest for the shortest intermediates — the opposite of H-D part 1. This pattern (mature fold best
exactly where nascent and mature contexts differ most) is itself a warning sign: it is what one would expect if early
decile pools contain mature-like or fully-synthesised RNA (e.g. contaminating mature/fragmented RNA ligated in the
nucleoid fraction) or if short-fragment equilibrium folds are poor predictors per se; it cannot be resolved from
scores.csv and is flagged as unresolved.

### 5. Post-hoc 3'-window sensitivity on the raw RC files (auditor-only; NOT pre-registered; non-confirmatory)

`aud008_setB_window_sensitivity.py` (output `aud008_setB_window_sensitivity_output.txt`, per-intermediate rows
`aud008_window_sensitivity.csv`). Same 300 transcripts, same reactivity definition. Window W_safe keeps only
positions ≤ Llo − 14 with Llo = floor((k−1)·len/10), i.e. positions that exist and are outside the 14-nt footprint in
*every* chain of the decile pool. Added predictors: P1lo = eq of seq[:Llo−14]; Pmix = mean of P1 over chain lengths
l ∈ [Llo, L] (step 3 nt), a length-mixture footprint equilibrium. K/H1 not recomputed (cost).

| Window | n tx / int | P0 | P1 | Pmature | P1−P0 | P1−Pmature | P0−Pmature |
|---|---|---|---|---|---|---|---|
| W_full (E-012) | 300 / 2395 | 0.310 | 0.277 | 0.317 | −0.032 [−0.040, −0.025] | −0.040 [−0.050, −0.029] | −0.008 [−0.015, −0.000] |
| W_safe | 299 / 2153 | 0.325 | 0.313 | 0.329 | −0.012 [−0.019, −0.006] | −0.017 [−0.028, −0.006] | −0.005 [−0.012, +0.003] |

W_safe extra: P1lo−P0 −0.032 [−0.040, −0.024]; P1lo−Pmature −0.037 [−0.049, −0.025]; Pmix−Pmature −0.012
[−0.024, −0.001]; Pmix−P1lo +0.024 [+0.020, +0.028].

Interpretation:
- About 60 % of the E-012 P1 deficit (vs P0 and vs Pmature) is located in the ambiguous 3'-proximal window that the
  inferred end puts into scoring; the 3'-end error therefore materially inflates the reported effect sizes.
- The direction survives: on positions unaffected by the 3'-end ambiguity, P1 is still slightly worse than P0 and
  Pmature (CIs exclude 0, small effects ≈ −0.01 to −0.02). A correctly placed footprint for the shortest chain (P1lo)
  is worse still, and a length-mixture footprint model (Pmix) is better than P1lo but still not better than the
  mature full-length fold. No footprint variant tested beats full-length equilibrium on these data.
- The kinetic contrast (K−P1 ≈ −0.085) was not re-tested in W_safe; given its size it is unlikely to reverse, but
  its magnitude is not established.

### Pre-read conclusions (Part 1)
C1. Timing is clean: amendment and contingency committed before any score existed; runner/reader unchanged since.
C2. The 3' end used for every intermediate is the upper decile edge, not the chains' 3' ends; this is a known
    property of the published SPET-seq transcriptome processing (decile pools). The "last covered position"
    contingency is therefore invalid as a 3'-end estimate for these files, and P1/K/H1 are evaluated with a
    mis-located footprint (median error ≈ 18 nt, up to 30 nt) on a length-heterogeneous pool.
C3. Recomputed decisions: H-A fails (P1−P0 −0.032 mean / −0.021 median, CI < 0); H-B fails as a kinetic loss
    (K−P1 −0.085, 90 % CI [−0.093, −0.077]); H-D part 1 fails (P1−Pmature −0.040). Direction robust to length
    subsetting and to a post-hoc 3'-safe window, but effect sizes for P1 shrink by ≈ 60 % in the safe window.
C4. Pre-registered elements not executed: H-D part 2 (mature DMS-seq), v sensitivity (25/60), index shift ±1,
    rrlB/rnpB descriptive; H-A reported as mean instead of the pre-registered median.
C5. Provenance: run_info git_commit wrong (end-of-run HEAD); eligibility.csv not committed.

---------------------------------------------------------------------------------------------------------------------
## PART 2 — assessment of reports/validation/E-012_holdout_setB_results.md (read after Part 1 was written)

### 6.1 Claims verified
- "1,148 transcripts ≤ 600 nt met the eligibility rule; 300 sampled": confirmed (eligibility.csv: 4 491 transcripts,
  1 148 eligible).
- All numbers in the results table match the auditor's recomputation (§4) to the third decimal; the decisions for
  H-A (not supported), H-B (not equivalent; kinetic worse) and H-D part 1 (opposite to prediction) are correct.
- Pre-registration timing claims are correct (§1).

### 6.2 Claims requiring correction or qualification

| # | Report text | Issue | Severity | Required correction |
|---|---|---|---|---|
| R1 | "the intermediate's 3' end was taken as the last covered position"; "intermediates" treated as single-length chains | Per Incarnato et al. 2017 (doi:10.1093/nar/gkx617) the per-gene files 1..10 are **decile pools** of chains with RNAP anywhere in the decile. The inferred L equals the upper decile edge (median L − ceil(k·len/10) = −6 nt; coverage at L median 9 reads). The report never mentions deciles. | major | State that each "intermediate" is a decile pool, that L is the decile's upper edge (maximum, not typical, 3' end; mean over-estimate ≈ len/20, median ≈ 18 nt, up to 30 nt), and that pools are length-heterogeneous. |
| R2 | "These cannot be separated with the processed files." | Too strong. The decile index is known, so a 3'-safe window (positions outside the footprint for every chain in the pool) can be scored. Auditor post-hoc analysis (§5): the P1 deficit shrinks from −0.032 to −0.012 (vs P0) and from −0.040 to −0.017 (vs Pmature) but stays < 0; a length-mixture footprint model does not beat Pmature (−0.012). So explanation (ii) accounts for ≈ 60 % of the P1 effect size but not its sign. | major | Replace with the safe-window result (labelled post-hoc, auditor, non-confirmatory) and say the direction is robust while the effect size is inflated by the 3'-end error; K/H1 not re-tested. |
| R3 | "(ii) ... handicaps all intermediate-based predictors (P1, K, H1) relative to full-length predictors" | P0 is also intermediate-based and is within 0.008 of Pmature overall; in decile 10 P0 ≡ Pmature by construction (L = full length for 12.4 % of intermediates). The mechanism is specific: the mis-placed window scores 3'-proximal positions that are inside RNAP or absent in most pooled chains, which short-context predictors call unpaired. | minor | Describe the mechanism and note the P0 ≡ Pmature identity in decile 10. |
| R4 | "(i) genuine — ... consistent with reports from CoSTseq/eSPET-seq" | Both are yeast/eukaryotic studies (Scharfen et al. 2025 Mol Cell doi:10.1016/j.molcel.2025.02.025; Yu et al. 2023 Nat Commun doi:10.1038/s41467-023-41550-w per `reports/literature/literature_database.csv` L32-L33), not E. coli; no citation in the report. Also the per-decile pattern (mature fold's advantage is largest for the earliest deciles: P1−Pmature −0.155 at k=1, −0.113 at k=2) is not discussed and is hard to reconcile with (i): it is what contamination of early-decile pools by mature/full-length RNA, or poor equilibrium prediction for short fragments, would produce. | moderate | Cite with organism; add the per-decile pattern and a third explanation (pool contamination / short-fragment fold quality / operon context: predictors fold the gene sequence only, while nascent chains of operon-internal genes include upstream genes). |
| R5 | "H-D part 2 ... not implemented in the runner; disclosed as an omission." | Disclosure is good, but this is a pre-registered confirmatory hypothesis whose data are on disk (`GSE95567_DMS-seq.rc.tar.gz`) and were never scored. The omission is an execution failure, not a data limitation. | major | Run H-D part 2 now exactly as pre-registered (no design changes), clearly labelled "executed after set-B part-1 results were known" (the mature DMS-seq values themselves are still unscored), or record it as a failed pre-registered analysis in the review/issue ledgers. |
| R6 | (not mentioned) | Pre-registered sensitivities not run: v = 25/60 nt/s, index shift ±1; rrlB/rnpB descriptive analyses not run. H-A was pre-registered as a median over transcripts; the report gives the mean. | moderate | List all omissions; report the median (auditor: −0.021, 95 % CI [−0.026, −0.017]; decision unchanged). The ±1 index shift matters here because the RT-stop convention of the legacy files was not verified. |
| R7 | "Outputs: ... run_info.json" | `run_info.json` git_commit 4178d32 is the end-of-run HEAD; the code ran at 5fbaaf1 state; `eligibility.csv` is git-ignored. | minor | Correct the commit in the report (and the runner: capture HEAD at start); commit eligibility.csv. |
| R8 | "transcript-level bootstrap treats transcripts as independent" | Adequate; additionally, operon co-membership induces dependence between sampled genes, and decile pools of the same gene are not independent reads of one length. | minor | Add operon dependence. |
| R9 | Registry row "full-length/mature eq best" | "mature eq" here means equilibrium of the full-length sequence, not a mature-RNA measurement; H-D part 2 (the only analysis using mature data) was not run. | minor | Reword to "full-length equilibrium best on nascent data". |

### 6.3 What can be claimed from set B (auditor's wording)
"On a random sample of 300 E. coli transcripts ≤ 600 nt (SPET-seq in vivo, gene-decile pools, 3' end inferred as the
upper decile edge), footprint-truncated equilibrium (P1) and the kinetic model (K) did not improve on equilibrium
folding of the longer/full-length sequence: P1 − P0 = −0.032 (95 % CI −0.040 to −0.025), K − P1 = −0.085 (90 % CI
−0.092 to −0.077), P1 − full-length = −0.040. The pre-registered footprint (H-A), kinetic-equivalence (H-B) and
nascent-specific (H-D part 1) hypotheses were not supported. About 60 % of the P1 deficit lies in the 3'-proximal
positions made ambiguous by decile pooling; on positions unaffected by it the deficit persists but is small (≈ −0.01
to −0.02). Set B therefore provides no support for the kinetic or footprint components in vivo, but because 3' ends
are not resolved below decile width it is a weak test of footprint-scale effects."

### 6.4 Overall verdict
The confirmatory decisions in E-012 are reproduced and are robust in direction to intermediate length and to a
3'-safe window. The report's main weaknesses are (a) it does not identify the intermediates as decile pools, so the
3'-end caveat is understated in mechanism and overstated in irreducibility; (b) one pre-registered confirmatory
hypothesis (H-D part 2) and three pre-registered sensitivity/descriptive analyses were not executed; (c) minor
provenance errors. Required corrections R1, R2, R5 are major; review status: **accepted with required corrections**.

### Artefacts
- `agents/09_independent_scientific_audit/aud008_setB_recompute.py` / `_output.txt` (from scores.csv)
- `agents/09_independent_scientific_audit/aud008_setB_window_sensitivity.py` / `_output.txt` /
  `aud008_window_sensitivity.csv` (post-hoc, raw RC, equilibrium predictors only; ≈ 15 min on 12 workers)

### Unresolved questions
- U1. Why L sits ≈ 6 nt below ceil(k·len/10) (decile-edge convention vs read trimming); GEO GSE95567 page not
  retrievable (reCAPTCHA), so the depositors' exact decile definition was not confirmed from GEO.
- U2. Whether early-decile pools contain mature/full-length RNA (would explain Pmature's large advantage at k = 1-2).
- U3. Magnitude of K − P1 in the 3'-safe window (not recomputed; ≈ 6 h kinetic run).
