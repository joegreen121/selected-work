# AUD-001 — Independent review of benchmark pre-registration v1 and `cotrans_probing_v1`

- Reviewer: Agent 08 (benchmarking & statistics), 2026-10-16
- Artifacts reviewed: `reports/validation/benchmark_preregistration_v1.md` (commit 2067188),
  `data/benchmarks/cotrans_probing_v1/{profiles_meta.csv, profiles.csv.gz}`, `scripts/data/build_cotrans_benchmark.py`,
  `scripts/benchmarks/run_cotrans_benchmark.py` (read for conformance only), the 96 RDAT files in `data/raw/rmdb_cotrans/`.
- Independence: I did not open any E-002 result file (`summary.json`, `summary.md`, `group_table.csv`, `loro_*.csv`,
  `scores_quick.csv`) or logs, so these findings are not shaped by results. I noticed the quick-run outputs exist and
  saw issue ISS-001 in `state/issue_ledger.csv`.
- Sources: `agents/08_benchmarking_and_statistics/sources.csv` (S01–S14). Scratch scripts used for the checks are in the
  session scratchpad (`aud/check1-4.py`). They were not added to the repo.
- I made no changes to the pre-registration, data, or scripts.

## 1. Checks performed

| # | Check | Method | Result |
|---|---|---|---|
| C1 | Name, annotation and comment of every RDAT compared with the meta labels (ligand / role / mutant / method / NTP) | grep of all 96 files; pandas groupby on meta | 4 labelling errors (F1, F4, F5) |
| C2 | Sequences: wild type vs mutant | pairwise diff of the longest sequence per construct | FLUORSW M18–M23 match the RDAT comments exactly (e.g. M18 = G13A/A14U; M23 = all six). SRPU21C = U21C; SRP21CR = U21C, C22U, G93A; ZTP PK4 = C91U/U94C/A114G/G119A; PK5 = PK4 + A26G/G29A (RDAT gives no definition for PK4/PK5) |
| C3 | Relation of sequences inside each group | substring search | CRCBFL LM constructs carry a non-native 3' tail (`…CACUAGGAAGACAUU`). PFLZTP = ZTPRSW without its first 2 nt. ECOSRP has a different 5' context from SRPECLI. All TECprobe constructs end in a template-encoded 3' tail |
| C4 | Number of values per row vs L | project RDAT parser on 9 representative files | SHAPE-Seq rho rows hold L−1 values (e.g. FLUORSW Length30 has 29). TECprobe and yxjA rows hold L |
| C5 | Position alignment across methods | Spearman of SHAPE-Seq vs TECprobe profiles of the same RNA at shifts −3..+3 | Agreement peaks at a +1 shift for both RNAs (F3) |
| C6 | yxjA 3' end | sequence plus values | The last 19 nt `CUGACUCGGGCACCAAGGA` are the ligated SHAPE-Seq RT linker, with near-zero values (F2) |
| C7 | Depositor quality flags | "not enriched … may be poor quality" comment parsed per file | The flag is applied only to CBAG4P. CRCBFL (85–112, >116), ECOSRP (163–190, >194) and PFLZTP (131–158, >162) are unflagged: 117 primary profiles (F6) |
| C8 | ZTPRSW junk lengths | comment "lines 59 and 81" = lengths 88 and 110 | Exclusion is correct |
| C9 | Provenance and freeze | `git status`, `git diff`, file mtimes | The benchmark, builder and kinetic engine were modified after the frozen commit and are uncommitted. Values are unchanged (md5 identical); the meta gained a `rdat_name` column. Scoring code was edited after a smoke run on the test data (ISS-001) (F10) |
| C10 | Experimental design facts | primary full texts via Europe PMC | See section 3 |

Primary-set composition (as labelled; F=14 and ≥15 scored positions): CBAG4P 116 distinct lengths; SRP 273; ZTP 256;
fluoride 170; yxjA **3**.

## 2. Findings (severity-ranked)

### Critical
- **F1. Ligand-bound profiles in the primary and control sets.** `classify()` only recognises `NaF`/`ZMP`.
  `CBAG4P_BZCN_0002` ("cotranscriptionally folded, 250 uM ppGpp"; `chemical:ppGpp:250uM`) is labelled
  `ligand=False`, which puts 125 ppGpp-bound profiles into the primary set. `CBAG4P_BZCN_0004` (refolded with ppGpp)
  likewise enters the control set. This violates the pre-registered exclusion rule. Szyjka & Strobel 2023 also report
  that all ppGpp reactions contained **500 nM NusA** (S04), a protein cofactor that no predictor models.
  Fix: treat any `chemical:<ligand>:<non-none>` as a ligand and record NusA as a covariate.
- **F2. yxjA profiles score the RT linker and use the wrong lengths.** Each YXJA sequence is the riboswitch (135/160/220
  nt) plus the 19-nt ligated linker (S07; RDAT comment "RT priming site introduced by RNA linker ligation"). The
  benchmark therefore sets L = 154/179/239. Models fold linker sequence that never existed in the elongation complex,
  and positions L−14 = 140 etc. include 5 linker nt with ~0 reactivity. Per S07, the true cotranscriptional transcript
  is riboswitch + 14 nt held inside RNAP. The equilibrium-refolded (EQR) control RNA has no footprint.
- **F3. Possible 1-nt misalignment of SHAPE-Seq (rho) vectors.** SHAPE-Seq rows carry L−1 values and the builder maps
  them to positions 1..L−1. In cross-method comparison with TECprobe on identical sequence, the best Spearman agreement
  is at a +1 shift (fluoride: mean ρ 0.257 vs 0.167 at 0, with 85 % of 61 lengths favouring +1; ZTP: 0.235 vs 0.144,
  71 % of 89 lengths). This is indirect evidence, and it is not yet determined which method is offset. Either way, about
  half the benchmark (all FLUORSW, ZTPRSW and SRP SHAPE-Seq files) may be shifted relative to the sequence. That would
  degrade every predictor and confound any comparison between methods. Resolve this against the Lucks-lab
  rho/RDAT convention before scoring.
- **F4. Decision rule is degenerate for yxjA, and the within-group CIs are not inferential.** yxjA has 3 profiles,
  so a block bootstrap with blocks of 10 lengths over 3 lengths is undefined. That group cannot meet "CI excludes 0",
  which makes the ≥4/5 rule effectively ≥4/4 with no margin. Where the bootstrap does work, it resamples lengths of one
  RNA, which are heavily overlapping prefixes. In smoothed TECprobe data (reads from n−1, n and n+1 are pooled, S04),
  the dependence extends well beyond 10 lengths, so the CIs will be too narrow. They also ignore replicate and
  experiment variance. A tiny Δρ (e.g. 0.005) could therefore "pass" in every group. The rule has no minimum effect
  size and is lenient in that respect. Q2 ("positive in ≥3/4", no CI) is lenient too.

### Major
- **F5. Role mislabels.** `SRPU21C_BZCN_0004/0005` (annotation `experiment:… equilibrium-refolded`) are labelled
  cotranscriptional, putting 2 equilibrium files into the secondary set. `FLUORSW_BZCN_0007/0008` ("then refolded … at
  equilibrium") are labelled cotranscriptional. They are currently excluded only because of the ligand flag, and 0007
  was refolded *without* fluoride. As a result, the fluoride group is wrongly declared to have no control data.
- **F6. Depositor low-quality flags are ignored for 3 of 4 TECprobe constructs (F6, C7).** 117 non-enriched primary
  profiles are included.
- **F7. The footprint is not a single constant, and F also sets the scored positions.** Verified values: 14–16 nt
  RNase-protected in intact elongation complexes (S06). With a Gln111 roadblock, 14–15 nt (ExoIII). With a
  biotin–SAv roadblock the polymerase backtracks: +3–4 nt (17–19) by ExoIII, and SHAPE protection extends a further
  ~4–7 nt (S02, S05). Biotin–SAv applies to Strobel 2017 FLUORSW 0021–0032, ZTPRSW (S03) and TECprobe-VL/ML. One
  F = 14 for everything mis-specifies more than half the data, in a way that differs by method within groups.
  Separately, scored positions are 1..L−F_model (run script `score(..., m=L−F)`). Under LORO tuning, the choice of F
  therefore changes which positions are evaluated, and Δ compares different position sets when the tuned F differs
  between predictors. Positions can be selected to make the score look better. Fix the evaluation window independently
  of the model F (e.g. F_eval = 14 for Gln111 and 20 for biotin–SAv) for all predictors.
- **F8. The dwell-time default is not supported (section 3).** Complexes are halted at roadblocks, not actively
  elongating. Probing happens 30 s (SHAPE-Seq) or 2 min (TECprobe) after start. A constant t_dwell = 5 s, and a grid
  of {0, 5, 30} s, under-covers TECprobe, where the dwell is roughly 100–120 s. TECprobe-LM pre-chase samples sit at
  the stall for more than 5 min.
- **F9. Method confounding within groups and in Q2.** The fluoride, ZTP and SRP groups each pool SHAPE-Seq (rho,
  RT-stop, 5 mM Mg for Watters/Strobel 2017, 30 s) with TECprobe (MaP mutation rate, 10 mM Mg, 2 min, smoothing). They
  also mix Gln111 with biotin–SAv roadblocks, include LM multi-point designs (pre-wash and pre-chase rows averaged as
  "replicates" at the same length), SSIII vs SSIV RT runs, and constructs with different 5'/3' context. The Q2
  controls exist only for some methods: the SRP and ZTP controls are SHAPE-Seq only, while the primary sets of those
  groups are mostly TECprobe. The Q2 interaction is therefore confounded with method. In addition, the controls are
  protein-free, all lengths refolded together for 20 min (S01, S03, S04), so the L−F truncation applied to both
  predictors is physically wrong for them.
- **F10. The freeze is compromised.** The data, builder and engine were changed after the frozen commit (uncommitted),
  and the scoring code was changed after a smoke run on the test set (ISS-001). The fix looks legitimate, but under the
  pre-registration's own rule it must be logged as an amendment, together with the smoke-run results. Commit and hash
  the engine and benchmark before the full run.

### Minor
- F11. NTP annotation conflict: the FLUORSW RDATs say 200 µM, but Watters 2016 and Strobel 2017 report 500 µM (S01, S02).
- F12. The only comparator is P1. Also require the kinetic model to beat max(P0, P1) and report P4, so the comparison
  is not against a weak baseline. The kinetic model has a 45-configuration LORO grid vs 5 for the equilibrium models;
  report the effective flexibility.
- F13. AUROC thresholds on reactivity distributions with many zeros (and the >75 %-zero → NaN rule) drop profiles
  non-randomly. Report n scored per group and predictor.
- F14. Mg²⁺ (5 vs 10 mM), DMSO 2 % (ZTP) and NusA are not modelled, and Turner 2004 corresponds to 1 M NaCl. All
  predictors are affected alike, but this limits absolute accuracy.
- F15. The pre-registration says k0 = 2e5 s⁻¹ is the "DrTransformer default". This was not verified: S10 uses
  2.5e4 in its examples (Agent 04 to check).

## 3. Fact verification (Task B)

| Quantity | Pre-reg | Verified evidence | Recommendation |
|---|---|---|---|
| F (footprint) | 14 | 14–16 nt RNase-protected (S06). Gln111-halted: 14–15 nt (S02); "14 nt RNAP footprint" (S01); "~14 nt" (S03, S05); modellers force 12–14 nt single-stranded (S04); DrTransformer "14–18" (S10). Biotin–SAv-halted: 17–19 nt protected (ExoIII) plus ~4–7 nt extra SHAPE protection (S02, S05) | Gln111 (Watters FLUORSW 0001–0020, SRPECLI, yxjA): **F = 14 (range 14–16)**. Biotin–SAv (Strobel 2017 FLUORSW 0021–0032, ZTPRSW, TECprobe-VL/ML, LM post-chase): **F ≈ 18 (range 14–21)**. TECprobe-LM pre-wash/pre-chase (NPOM stall): 14 (pre-chase has +1–2 nt read-through). Etheno-dA stall (SL): 14, unverified |
| v (rate, 37 °C) | 25 nt/s | Direct: E. coli RNAP, pause-inclusive apparent rate **15.1 ± 4.5 nt/s** at 37 °C, insensitive to NTP over 0.05–2.3 mM on that template (S08). Qualitatively slower at 100 than 500 µM NTP (S03). Secondary: 12–90 nt/s (S09). No primary value found for these exact templates and conditions | **v = 15 nt/s (plausible range 5–30)** at 50–100 µM; **15–25 (range 10–50)** at 200–500 µM. 25 nt/s is inside the range but at the high end for TECprobe. Because of the long roadblock dwell, v matters less than the dwell time |
| Halted or elongating at probing? | "halted/roadblocked or paused" | Halted at roadblocks in all designs: Gln111 (S01, S07), biotin–SAv (S02, S03, S04), NPOM-caged-dT/etheno-dA (S04, S05). The authors note that halting "could permit local equilibration" (S04) | Model as growth up to L+F, then relaxation at fixed length until probing |
| Dwell before BzCN | 5 s | SHAPE-Seq: probed after 30 s single-round transcription, BzCN ~2 s, t½ 250 ms (S01, S02, S03, S07). TECprobe-VL/ML/SL: 2 min, BzCN complete in ~1 s (S04). LM: pre-wash 2 min; pre-chase after wash + 3 min UV + 2 min (>5 min); post-chase 2 min after chase (S05). Controls: 20 min refold, no RNAP (S01, S03, S04) | **Length-dependent dwell = T − (L+F)/v**, with T = 30 s (SHAPE-Seq, about 15–29 s for v = 15–25) or 120 s (TECprobe, about 100–119 s). LM rows: separate condition with dwell >300 s, or exclude. Controls: F = 0, score with eq_full |

## 4. Recommended amendments (log them; keep reporting the original plan)
1. Fix F1, F2, F5 and F6 in the builder, rebuild, commit, and record checksums. Resolve F3 before any scoring.
2. Define the primary set per (construct, method, roadblock) series, use method-specific F_eval/F_model and dwell
   (section 3), and exclude LM rows from the primary set.
3. Statistics: use the RNA group as the unit, but first average Δ within each series. Use a block length ≥ 30 lengths
   plus a sensitivity analysis over {10, 20, 30, 50}. Add a replicate-split noise ceiling. Pre-specify a minimum
   effect (e.g. group-mean Δρ ≥ 0.03, and ≥ 25 % of the gap between the noise ceiling and P1). Drop yxjA from the CI
   rule (report it descriptively), giving a ≥3/4 rule plus a consistent sign in yxjA. Also apply a sign-flip
   (permutation) test across groups, with the caveat that with 4–5 groups the smallest attainable p is 1/16 or 1/32.
4. Q2: restrict to method-matched pairs (CBAG4P TECprobe, ZTPRSW/SRPECLI SHAPE-Seq, yxjA). Add a positive control
   that eq_full must beat eq_footprint on the controls, and require a CI for the interaction.
5. Commit and hash the engine and benchmark before the full run, and disclose the ISS-001 smoke run.

## 5. Unresolved
- The direction of the SHAPE-Seq vs TECprobe 1-nt offset (F3).
- Roadblock type, NTP concentration and timing for the SRP mutant files (S13 not open access).
- The DrTransformer default k0.
- The source paper for the ZTPRSW and YXJA RDATs is inferred, not stated in the RDAT comments.
