# AUD-007 — Independent audit of the sealed hold-out analysis E-011 (set A/C) and E-012 (set B)

Auditor: Agent 09 (independent scientific audit). Date 2026-10-16.
Independence protocol: Part 1 (sections 1-4) was written BEFORE opening `reports/validation/E-011_holdout_setA_results.md`.
Part 2 (section 5 onward) was written after reading it. No project source, data or report was modified.
Audit artefacts: `agents/09_independent_scientific_audit/aud007_holdout_recompute.py` (own script, own bootstrap, seed 7007),
`aud007_holdout_recompute_output.txt`, `aud007_per_series.csv`. Interpreter: `.env/python.exe` (ViennaRNA 2.7.2).

---------------------------------------------------------------------------------------------------------------------
## PART 1 — findings written before reading the developer's E-011 report

### 1. Was the pre-registration final before any hold-out output existed? (git + filesystem)

| Event | Evidence | Time (+0300) |
|---|---|---|
| DRAFT prereg | commit d5e56d3 | 17:52:48 |
| FINAL prereg (model frozen at 018c0ca) | commit fd664d6 | 18:20:29 |
| builder + `--ac-only` committed | 7a9bbe8 | 18:21:16 |
| `data/benchmarks/holdout_v1/` created / files written | dir mtime 18:21:21; profiles 18:21:39 | 18:21:21-39 |
| variant-label fix + first committed hold-out profiles | e163c8f | 18:21:50 |
| set-B feasibility amendment | ad2ccdd | 18:22:27 |
| runner shadowing fix | b34e266 | 18:23:00 |
| set-B runner committed | 4e0ba39 | 18:23:32 |
| E-011 run (wall 805 s) ends; scores.csv written | `logs/E-011_holdout.log`, scores.csv mtime, run_info timestamp 15:36:34Z | ~18:23:09 → 18:36:34 |
| `holdout_A_summary.json` | mtime | 18:37:36 |
| RC legacy-reader note + E-011 outputs committed | 5fbaaf1 | 18:40:01 |
| E-011 report committed | c36cea9 | 18:40:23 |

- The FINAL pre-registration commit precedes every hold-out derived file (first `holdout_v1` file 52 s later; first scores
  ~16 min later). The body of the pre-registration (above "Execution notes") is byte-identical from fd664d6 to HEAD;
  later commits only append notes (`git diff fd664d6 5fbaaf1`).
- `src/` is unchanged between the freeze commit 018c0ca and the run (`git diff --stat 018c0ca 4e0ba39 -- src` empty).
  The runner differs from the freeze only by (i) the `--ac-only` filter and (ii) the shadowing rename (whitespace-
  insensitive diff, 8+/4- lines). No parameter changed. `run_info.json` confirms max_states 30, k0 2e5, v 15 nt/s,
  pk_models [pkiss], prereg path, clean tree.
- Caveats (minor): (a) the raw sealed files were downloaded at 16:37, before the prereg; that their values were not
  read before 18:20 rests on the logged procedure, not on a technical seal (no access log exists). (b) Commit times are
  seconds apart, i.e. work was batched and committed afterwards; commit order proves order of recording, not of
  doing, but filesystem mtimes agree with the stated order. (c) `run_info.git_commit` is captured at the END of the run
  (4e0ba39) although the run started ~9 s after b34e266; the runner is identical in both, so harmless, but the stamp
  should be taken at start. (d) The execution-notes header says "no hold-out score had been computed at this point";
  this is false for the last bullet (RC legacy reader, committed 18:40 after set-A scores existed at 18:36). That
  change concerns set-B parsing only.

### 2. Could the deviations have been influenced by outcomes?

| Deviation | Before any score? | Outcome-dependent? | Assessment |
|---|---|---|---|
| Variant-label fix (builder regex for "U81G, U179G variant", "delta P0 variant", "C69A variant") | Yes (profiles built 18:21:39, runner not yet run) | No: restores the pre-registered primary set (BSUGLY_DMS_0001 only). I verified the resulting labels: 0001 wt; 0003 U81G,U179G; 0005 U81G; 0007 U179G; 0009 A76G; 0011 A75U,A76G; 0013 delta P0 — exactly the pre-registered secondary files. | Acceptable |
| Runner crash fix (`w` shadowed by loop variable in Kpk block, breaking D1) | Yes. Structurally verified: all scoring happens in the main process after `Pool.imap_unordered` has returned every series, so a worker crash cannot leave partial scores. | No: rename only; K, H1, P0, P1 code paths untouched. The crashed run's log was overwritten (no direct evidence), but the structural argument suffices. | Acceptable |
| Set-B feasibility amendment (≤600 nt, coverage-only eligibility, 300 sampled, seed, 3'-end contingency) | Committed 18:22:27, before the set-A run started and before any RC value per the note | Cannot have used set-A outcomes. Eligibility uses coverage only. | Acceptable; it is a real scope restriction and must be reported as such |
| RC legacy reader | After set-A scores existed | Parsing/format only; the 3'-end contingency it triggers was pre-registered | Acceptable, but header wording (1d) should be corrected |
| **Not logged**: SRPECLI_DMS (set C) not scored | — | The runner's v2 set rules drop cotranscriptional wt series with roadblock "unknown"; the builder sets SRPECLI roadblock "unknown". Prereg C lists SRPECLI explicitly. Rule-driven, not outcome-driven, but it is an unannounced omission of a pre-registered dataset | Must be disclosed |
| **Not logged**: no noise ceiling | `noise_ceiling.csv` is empty (single replicate per length) | — | Must be disclosed; Spearman values cannot be compared to a ceiling |

Block bootstrap: the hold-out prereg says only "block bootstrap"; v2 fixed block = 30 lengths (sensitivity 10/20/50).
`analyze_holdout_a.py` (committed in b34e266, before scores) uses non-overlapping blocks of 30 in length order, seed
20261016 — consistent with the development script. Its handling of the secondary set (pooling 6 series, blocks crossing
series boundaries, no series averaging) does not follow v2's "average within series first" rule; this only affects
descriptive secondary numbers.

### 3. Pre-registered processing applied? (`profiles_meta.csv`, `build_holdout.py`, runner)
- Ligand exclusion: `load()` drops `ligand==True`; all 1 mM glycine files (0002…0014) are ligand=True. Verified.
- Depositor quality flags: 49 of 265 WT lengths flagged and dropped (216 ok); applied via `quality=="ok"`.
- Footprint: biotin-SAv → F_model 18, F_eval 20 for all TECprobe files (`FOOTPRINT` in build_cotrans_benchmark_v2.py).
  Readout MaP → shift 0 only (correct; RT-stop shift does not apply).
- A/C-only: positions filtered on the RDAT sequence (leader excluded, positions 1..L-20). Independent re-derivation
  (own ViennaRNA partition functions, own A/C/window/leader indexing) reproduces `n_pos` at 192/192 lengths and the P0
  and P1 Spearman values to < 1e-16. Raw mean reactivity A 0.77, C 0.45, G 0.02, U 0.12 confirms DMS chemistry.
- ≥ 15 A/C positions: MIN_POS applied after A/C filtering → 192 primary lengths (44-263 nt).
- Not an issue: the 90th-percentile scaling includes G/U but Spearman is rank-invariant.
- Note: depositor processing includes "Neighboring transcript smoothing" (`smoothed_neighbors=True`), so adjacent
  lengths are not independent (see 4).

### 4. Independent recomputation (primary = glycine WT, 192 lengths, one series)

Mean Spearman: P0 0.531, P1 0.547, K 0.584, H1 0.597, P4 0.477, D1 0.564, K0 0.571, P1pk 0.522, Kpk 0.576.

| Contrast | mean (median) | lag-1 / lag-10 ACF | n_eff | 95 % CI (MBB30) | 90 % CI (MBB30) | Pre-registered decision |
|---|---|---|---|---|---|---|
| H-A: P1 − P0 | +0.016 (+0.014) | 0.79 / 0.02 | ~30 | [−0.009, +0.043] | [−0.006, +0.038] | **Not met** (CI includes 0) |
| H-B: K − P1 | +0.037 (+0.039) | 0.75 / 0.10 | ~26 | [+0.012, +0.061] | [+0.016, +0.057] | **Equivalence not shown** (upper > +0.03); **"kinetic gain" not shown** (lower < +0.03) → inconclusive |
| H1 − P1 (not a pre-registered hypothesis) | +0.050 (+0.043) | 0.81 / 0.15 | ~23 | [+0.030, +0.071] | [+0.033, +0.068] | exploratory; 90 % CI just above +0.03 |
| K0 − P1 (exploratory) | +0.024 | | | [+0.006, +0.042] | | |
| D1 − P1 (exploratory) | +0.017 | | | [+0.004, +0.027] | | |
| Kpk − P1 / P1pk − P1 (H-C secondary) | +0.029 / −0.025 | | | [+0.012, +0.046] / [−0.035, −0.015] | | H-C fails (negative) |
| H1 − K | +0.013 | | | [+0.006, +0.020] | | |

- Robust to block length (10/20/30/50) and to non-overlapping vs circular moving blocks (output file). Block 30 is
  adequate: autocorrelation has decayed to ≤ 0.17 at lag 10.
- Effective sample size is ~25-30 lengths, not 192, and, more importantly, **the experimental unit is one RNA**. The
  bootstrap CI measures within-series length-to-length variation only; it says nothing about RNA-to-RNA variability.
- Multiplicity: 8 predictor contrasts on the primary series; Holm-adjusted bootstrap p for K − P1 ≠ 0 is 0.007. So
  "K > P1 by a nonzero amount on this series" survives correction; "K > P1 by more than the 0.03 margin" is not shown.
- Length dependence (descriptive): K − P1 ≈ 0 for L ≤ 80 and 200-240, +0.04-0.07 for 80-200 nt; P1 − P0 is negative
  at 160-200 and positive at > 200.

Secondary and cross-chemistry (per series; MBB 95 % CI; no pre-registered decision rule for these):

| Series | K − P1 | P1 − P0 | H1 − P1 |
|---|---|---|---|
| glycine A76G | +0.038 [+0.007, +0.074] | +0.018 | +0.041 |
| glycine U179G | +0.032 [+0.008, +0.057] | +0.006 | +0.045 |
| glycine delta P0 | +0.060 [+0.025, +0.098] | +0.038 [+0.008, +0.067] | +0.081 |
| glycine U81G | −0.046 [−0.083, −0.009] | +0.007 | −0.037 |
| glycine U81G,U179G | −0.057 [−0.096, −0.017] | +0.005 | −0.044 |
| glycine A75U,A76G | −0.048 [−0.079, −0.012] | +0.025 | −0.034 |
| CBAG4P wt (DMS) | +0.056 [+0.033, +0.086] | +0.017 | +0.001 |
| CBAG4P C69A (DMS) | +0.047 [+0.025, +0.074] | +0.011 | −0.008 |
| ZTP wt (DMS) | −0.009 [−0.040, +0.014] | +0.101 [+0.002, +0.183] | −0.008 |
| fluoride wt (DMS) | −0.019 [−0.032, −0.005] | +0.077 [−0.012, +0.198] | +0.006 |

- Across the 7 ligand-free glycine series K − P1 averages +0.002 (SD 0.050); 3/6 variants are significantly negative.
  The between-construct SD (0.05) exceeds the WT effect (0.037) and its within-series CI half-width (0.025).
- P1 − P0 is positive in all 7 glycine series (mean +0.017, SD 0.012) and in all four DMS groups, but individually
  significant only in delta P0 and ZTP. Direction replicates; magnitude on glycine is small.
- The cross-chemistry pattern of K − P1 (CBAG4P positive; ZTP, fluoride ≤ 0) matches the development result's
  sign pattern (E-007: CBAG4P +0.010, ZTP −0.023, fluoride −0.021), i.e. it is a property of these RNAs rather than new
  information; these RNAs are not new, as the prereg states.

**Pre-reading conclusion.** The hold-out set A was executed as pre-registered, with outcome-independent pre-scoring
fixes, two undisclosed-at-this-point omissions (SRPECLI, noise ceiling) and minor provenance wording issues. On the
single pre-registered primary series, H-A is not met (+0.016, CI includes 0) and H-B is inconclusive (+0.037, 90 % CI
+0.016 to +0.057: neither equivalent nor a gain by the ±0.03 rule). The WT K − P1 advantage does not generalise across
six closely related ligand-free variants (mean −0.004; three significantly negative), so the strongest defensible
statement is: "no evidence of a general kinetic advantage; on one of seven glycine constructs and one of three same-RNA
DMS groups the kinetic predictor is modestly better, on three glycine constructs it is modestly worse".

E-012 (set B) status at time of writing: only `experiments/E-012_holdout_spetseq/eligibility.csv` (1148 eligible, 300
sampled per log) exists; no scores. Not auditable yet.

---------------------------------------------------------------------------------------------------------------------
## PART 2 — assessment of `reports/validation/E-011_holdout_setA_results.md` (read after Part 1 was written)

Additional checks: `agents/09_independent_scientific_audit/aud007_claims_check.py` (output `aud007_claims_check_output.txt`).

### 5. Numbers
The primary-table numbers reproduce (to bootstrap noise): P1 − P0 +0.016 (−0.010, +0.043); K − P1 +0.037
(+0.017, +0.057); H1 − P1 +0.050 (+0.030, +0.070); P1pk − P1 −0.025; per-variant K − P1 / H1 − P1 values; means.
The pre-registered decisions in the primary table (H-A not confirmed; H-B inconclusive) are correct.

### 6. Claim-by-claim

| # | Claim in E-011 report | Verdict | Correction |
|---|---|---|---|
| C1 | H-B "inconclusive, **point estimate favours kinetic**" | Correct but incomplete | Add: the 90 % CI excludes 0 (Holm-adjusted p ≈ 0.007 over 8 primary contrasts), so on this one series K is better than P1 by a small nonzero amount (+0.016 to +0.057). Whether it exceeds the ±0.03 margin is undetermined. The inference unit is one RNA (n_eff ≈ 26 lengths). The CI does not cover construct-to-construct variation, which is larger (SD 0.05). The commit subject of c36cea9 ("kinetic gain on glycine WT") overstates this and should not be quoted. |
| C2 | Kinetic predictions exceed equilibrium for "the wild-type glycine riboswitch **and four of its seven variants**" | **Factually wrong** | There are 6 variants: 3 of 6 (A76G, U179G, delta P0) are positive and 3 of 6 are negative. Correct wording: "4 of 7 glycine constructs (WT + 3 variants)". |
| C3 | "exceed footprint equilibrium by **0.03-0.08**" | Overstated | For K − P1 the positive range is +0.032 to +0.060 (glycine) and +0.047 to +0.056 (CBAG4P). 0.08 is H1 − P1 for delta P0, a different predictor. |
| C4 | "The effect is **sequence-specific**" | Not established | Each construct is a single, separately prepared, neighbour-smoothed experiment without replicates (no noise ceiling), so construct differences are confounded with library/batch. Series-level: K − P1 across the 6 variants has mean −0.004, 90 % t-CI (−0.046, +0.039), 3/6 positive. Across 7 constructs it is +0.002 (−0.035, +0.039). Defensible wording: "heterogeneous across constructs (−0.06 to +0.06) with no consistent direction. Sequence dependence cannot be separated from experiment-to-experiment variation without replicates." No mechanism (e.g. a U81G effect) should be inferred. |
| C5 | Pooled secondary K − P1 −0.004 "(90 % CI −0.018, +0.010; **equivalent**)" | **Invalid inference** | The CI pools 1142 profiles with blocks crossing series boundaries and ignores between-series heterogeneity. With construct as the unit, the 90 % CI is (−0.046, +0.039). That is not inside ±0.03, so equivalence is not shown. The analysis was also not pre-registered (the secondary set had no decision rule). |
| C6 | "For wild type the gain concentrates at 120-180 nt (K − P1 +0.075)" | Post hoc subgroup | 120-180 is (within 2 nt) the maximum of ~80 possible 60-nt windows (my search: 118-178, +0.074). Outside it K − P1 = +0.019. It must be labelled as an exploratory, selected window, not as a localisation finding. |
| C7 | Set C: footprint "replicated with DMS on fluoride (+0.077, 95 % CI +0.017, +0.091)" | **Not supported** | Fluoride has 37 lengths, which gives only 2 non-overlapping blocks of 30, so the bootstrap is degenerate. With moving blocks of 5/10/15 the 95 % CI is about (−0.015, +0.20) and includes 0. ZTP (81 lengths, 3 blocks) shows the reverse: the developer CI includes 0, but moving-block CIs (5-15) exclude 0 (+0.02 to +0.18). All set C CIs (2-4 blocks) are unreliable. Set C should be reported as point estimates only, since the prereg designated it descriptive (cross-chemistry robustness). |
| C8 | Footprint "not [replicated] on glycine" | Correct for the pre-registered test; incomplete | H-A is not met on WT. But P1 − P0 is positive in 7/7 glycine constructs (mean +0.017, construct-level 90 % CI +0.008 to +0.025; exploratory, and the constructs share most of their sequence). Accurate wording: "on glycine the footprint effect is small (~+0.016) and not significant on the pre-registered series; its sign is consistent across constructs". |
| C9 | "This **partially contradicts** the development conclusion ('kinetic history adds nothing')" | Overstated | The pre-registered test is inconclusive by its own rule, and the secondary constructs average ~0. CBAG4P is a development RNA (dev BzCN K − P1 +0.010, CI includes 0; DMS +0.056), so it is cross-chemistry evidence, not new-RNA evidence. Defensible: "the hold-out does not confirm equivalence of kinetic and footprint-equilibrium predictions; construct-level differences of ±0.05 occur in both directions". There is no evidence of a general kinetic advantage. The development conclusion should be weakened from "adds nothing" to "no consistent gain; construct-dependent differences of up to ±0.06 Spearman". |
| C10 | "First analysis of data that played no role in model development" | Partly inaccurate | True for glycine. The set C RNAs are development RNAs (the report says so in the set C heading). |
| C11 | Limitations section | Mostly adequate | Missing: (a) SRPECLI_DMS, listed in prereg set C, was not scored because the v2 set rules exclude roadblock "unknown"; this must be stated. (b) The set C block-count problem. (c) H1 had no pre-registered decision rule, so "positive" is exploratory (90 % CI lower bound +0.033, at the margin). (d) Multiplicity across 9 predictors x 4 groups x 7 constructs. |
| C12 | Loop-loop "again worsened predictions" (P1pk − P1 −0.025) | Correct | Kpk − P1 is +0.029 only because Kpk inherits the kinetic state set. It is not a loop-loop benefit (Kpk − K ≈ −0.008). |

### 7. Process findings (from Part 1, for the record)
- Executed as pre-registered: yes for set A (primary and secondary), and for set C except SRPECLI. All four logged
  deviations either precede the relevant scores or are format-only, and none depends on outcomes.
- Fix: the execution-notes header says no score existed for any note, but the RC legacy-reader note was written after
  set-A scores existed. Also fix: `run_info.git_commit` should be stamped at run start.
- Not disclosed: the SRPECLI omission. (The empty noise ceiling is mentioned in the report as "no replicate-based noise ceiling".)

### 8. Strongest defensible statement (set A/C)
"On the sealed glycine riboswitch hold-out (one new RNA, single-replicate neighbour-smoothed TECprobe-VL DMS, A/C only),
footprint-aware equilibrium did not significantly beat full-length equilibrium on the pre-registered wild-type series
(P1 − P0 +0.016, 95 % CI −0.010 to +0.043; same sign in all seven constructs). The kinetic predictor beat footprint
equilibrium on that series by +0.037 (90 % CI +0.016 to +0.057). By the pre-registered rule this is neither equivalent
within ±0.03 nor a gain beyond +0.03, so the result is inconclusive. Across the six ligand-free variants the difference
ranged from −0.057 to +0.060 (mean −0.004), so there is no evidence of a consistent kinetic advantage. Differences of
about ±0.05 between closely related constructs could reflect sequence or experiment-to-experiment variation, and the
two cannot be separated without replicates."

### 9. E-012 (set B, SPET-seq)
When this audit was finished, `experiments/E-012_holdout_spetseq/` contained only `eligibility.csv`
(log: eligible 1148, sampled 300; "intermediate 3' end taken from last covered position"). No scores or report exist,
so H-A/H-B/H-D on set B are not audited here. Points to check when it completes:
(i) eligibility and sampling match the amendment (≤ 600 nt, coverage-only, seed 20261016);
(ii) intermediates are aggregated within each transcript before the transcript bootstrap;
(iii) the 3'-end contingency is a substantive assumption. The "last covered position" of an RT-stop library is the
3' end only if coverage is not truncated. If coverage tails off before the true RNAP position, the footprint offset
(F 14) is misplaced, which bears directly on H-A. Its sensitivity should be reported.

### 10. Severity summary
- Major: C2 (factual error), C5 (invalid equivalence claim), C7 (degenerate bootstrap behind a replication claim),
  C9 (overstated contradiction).
- Moderate: C4 (sequence-specific), C6 (post hoc window), SRPECLI omission not disclosed.
- Minor: C3, C10, execution-note header, run_info commit stamp.
- No critical issue: the confirmatory analysis was executed as pre-registered, and its primary decisions are
  reported correctly.
