# AUD-003: Adversarial review of the project as it stands

- Reviewer: Agent 10 (adversarial reviewer), 2026-10-16. Role: a skeptical journal referee.
- Scope: README.md, `src/rnakf/` (engine, pipeline, API), `app/frontend/`, `reports/literature/{novelty_assessment.md,
  existing_methods_matrix.csv}`, `reports/validation/` (pre-registrations v1/v2, E-002/E-004 results),
  `reports/independent_audits/AUD-001`, `experiments/E-002`, `experiments/E-003` and `experiments/E-004`, `state/` ledgers,
  and the `data/raw/holdout_sealed/` listing. I listed the holdout files but did not open them.
- Method: I read the code and raw experiment outputs first and formed my own view. Only then did I read the developer's
  interpretation sections. I modified no project files except this report.
- Citations are given as file:line in this repository. Literature IDs (Lxx) refer to `reports/literature/literature_database.csv`.
  I verified no external paper independently. Where I rely on Agent 01's reading, I say so.

## 0. Verdict in one paragraph

As a methods paper claiming a "kinetics-aware" predictor, the submission would be **rejected**. The deployed product is
ViennaRNA's equilibrium partition function, plus Sfold-style sample clustering and Deigan SHAPE pseudo-energies
(`src/rnakf/prediction/pipeline.py:188-199`, `src/rnakf/api/server.py:84-90`). Every one of these already exists in
RNAfold/RNAsubopt and Sfold. The kinetic engine is not exposed in the product. On the only benchmark it was tested on, the
kinetic engine and DrTransformer both lose to equilibrium folding of the emerged transcript, in every core RNA group
(`reports/validation/E-004_cotrans_benchmark_v2_results.md:9-18`). The splicing component has never met data. The project
reports its negative results unusually honestly: pre-registration, a disclosed non-blind re-analysis, and Q2 described as
"formally met but not evidence". A manuscript **could be publishable** if reframed as a rigorous negative or benchmark
study with an open tool, and if four gaps are closed: the independent hold-out, a fairer and stronger kinetic comparator
set, metrics sensitive to the local transient structures the hypothesis concerns, and consistent product language.

## 1. Does the system do anything existing tools cannot?

| Capability in the shipped app | Existing equivalent | Assessment |
|---|---|---|
| MFE, ensemble ΔG, bpp, MEA, centroid, positional entropy (`folding/thermo.py`) | RNAfold `-p --MEA` | Identical engine (ViennaRNA 2.7.2). No new capability. |
| Alternatives by clustering 1000 stochastic samples, CH-selected k, centroids (`ensembles/clustering.py:77-137`) | Sfold (Ding et al. 2005), RNAstructure, RNAsubopt `-p` | Re-implementation. Not new. |
| SHAPE pseudo-energies (`folding/thermo.py:47`, slope 1.8 / intercept −0.6 at `:26-27`) | RNAfold `--shape`, RNAstructure | Not new. See the overclaim in §4 (DMS). |
| 2D view, mountain plot, dot plot, exports | forna, RNAstructure GUI, ViennaRNA utils | Not new. Agent 01 already says so (`novelty_assessment.md:52`). |
| Cotranscriptional master-equation engine with splicing as sequence deletion (`kinetics/cotrans.py:196-280`) | DrTransformer (L05), BarMap (L06, landscape switches), Kinfold/Kinefold | **Not exposed.** Splicing as a landscape switch is a modest extension of BarMap (`novelty_assessment.md:17`). It is the only potentially distinctive element, and it has **zero empirical validation**. The only tests are unit and consistency tests (`tests/scientific/test_kinetic_engine.py:33,44`). |
| Timing uncertainty, rate and splicing priors (`kinetics/timing.py`, `splicing/kinetics.py`) | DrTransformer accepts user-set speed and pauses | The uncertainty propagation is implemented but **was not used in any benchmark** (E-004 uses constant v = 15 nt/s, `run_info.json`). |

**Conclusion:** the deployed system currently has no capability that RNAfold + Sfold cannot provide. Any distinctive
capability lies in code that is hidden and unvalidated.

## 2. Novelty against the named prior art

Agent 01's assessment is sound and self-critical (`novelty_assessment.md:7,19-21,44-52`). Measured against what the
project actually *delivered*, rather than planned, the defensible novelty shrinks further:

- **Saldi 2021 / CAR-SPLASH 2025 (L39, L41):** the elongation-rate → nascent structure → splicing mechanism is prior art.
  The project has tested **no** slow- or fast-Pol II perturbation. Saldi data (GSE149018) are on disk as a metadata README
  only (`state/data_manifest.csv`). Open point 3 in `novelty_assessment.md:34` is still entirely open.
- **Rangan 2025 (L42), Kumar 2022 (L45):** pre- vs post-splicing structure comparison and ensemble → splicing-outcome
  modelling are prior art. The project has no splicing-state validation, so it cannot claim even the "integrated
  propagation" angle (`novelty_assessment.md:40`) beyond "implemented".
- **Benchmark novelty (`novelty_assessment.md:33,38`, the most defensible contribution):** that claim concerns
  *eukaryotic* nascent and pre-mRNA probing. The benchmark that was actually run is **bacterial, in vitro, E. coli RNAP,
  roadblocked** (`benchmark_preregistration_v1.md:16-17`). The dataset report states that no public human length-resolved
  cotranscriptional probing dataset was found (`reports/data/dataset_discovery_report.md:86`). The "sealed" hold-out is also
  entirely bacterial: the SPET-seq accession GSE95567 is *E. coli* (Incarnato 2017, `dataset_discovery_report.md:25,85`),
  and the rest are B. subtilis glycine, SRP and CBAG4P/CRCBFL/PFLZTP DMS (`data/raw/holdout_sealed/`). Cotranscriptional
  SHAPE-seq/TECprobe datasets were produced by labs that interpreted them with their own modelling (R2D2, L27), and
  DrTransformer was illustrated on such RNAs. A reviewer will therefore ask what a 5-RNA bacterial benchmark adds. I have not
  verified whether a systematic multi-tool comparison on these RMDB sets already exists. **This must be searched before
  any novelty claim.**
- **Code-level claim:** "Unlike DrTransformer, sequence deletion (splicing) is a first-class event"
  (`kinetics/cotrans.py:4-5`) is accurate for DrTransformer. It should cite BarMap as precedent for discrete landscape
  changes.

## 3. Is the test data independent?

1. **E-004 is not an independent test.** It re-analyses E-002's data after the E-002 results and the AUD-001 findings
   were known, and H1 was designed after seeing them. The project itself discloses this (`benchmark_preregistration_v2.md:3-12`;
   `E-004_cotrans_benchmark_v2_results.md:6`). This is good practice. Because the result is negative, the non-blindness
   mainly threatens H1's (post hoc) *relative* ranking, not the overall conclusion.
2. **The hold-out is not RNA-independent.** Three of the four hold-out sets share RNAs with the benchmark: SRP_Eco, CBAG4P
   and the CRCBFL/PFLZTP constructs of the fluoride and ZTP groups (folder name `rmdb_tecprobe_dms_samerna`). They differ only
   in chemistry (DMS vs BzCN). Only BSUGLY and the in vivo E. coli SPET-seq are new RNAs. Any H1 "confirmation" on same-RNA DMS
   data would be a cross-chemistry replication, not generalisation. The pre-registration should state this before unsealing.
3. **"Sealed" cannot be verified.** The hold-out files are not in `state/data_manifest.csv`: grep for BSUGLY, SRPECLI_DMS,
   CBAG4P_DMS and spetseq returns 0 rows. No checksums or access log were committed. A reviewer cannot confirm the files were
   never opened. Fix: commit SHA256s and a sealing note now, before any use.
4. **Effective n is 4 RNAs (plus yxjA with 3 profiles).** The sign-flip test cannot go below p = 1/16
   (`E-004 summary.md:42`). The block-bootstrap CIs resample overlapping prefixes of one RNA. AUD-001 F4 argued these CIs are
   too narrow. Neither a positive nor a negative claim generalises beyond these RNAs.
5. **E-003 (structure benchmark)** pools base pairs across RNAs for the reliability bins
   (`experiments/E-003_structure_benchmark/pair_reliability_max10.csv`). Pairs within an RNA are not independent. The
   experiment registry still lists E-003 as "running", and no report exists.

## 4. Overclaims (text, UI, metadata), ranked

| # | Location | Text | Problem | Fix |
|---|---|---|---|---|
| O1 | `app/frontend/index.html:11` | "RNA structure ensembles, kinetics-aware" (product header) | The app offers no kinetic mode (`api/server.py:84-90`), and the kinetic model did not beat equilibrium (E-004). The header contradicts the app's own mode hint, "No kinetic or experimental information is used" (`app/frontend/app.js:68`). | "RNA secondary-structure ensembles (equilibrium; probing-constrained)". |
| O2 | `README.md:1` | "kinetics-aware RNA secondary-structure ensembles" | Same as O1. | Retitle. Describe the kinetic engine as "experimental, benchmarked negative". |
| O3 | `pyproject.toml:8`; `src/rnakf/api/server.py:26` | "Kinetics-aware … ensemble prediction" | Package metadata and the OpenAPI description repeat the claim. | Same wording as O1. |
| O4 | `README.md:33` vs `E-004_cotrans_benchmark_v2_results.md:45-47` | README: kinetic modes "not exposed until validated". E-004: will be exposed as a "scenario/exploration" tool. | The two documents contradict each other. The kinetic model failed validation, so "until validated" means "never" under the current evidence. | Decide on one policy. If exposed, label each output "simulated scenario, not more accurate than equilibrium (E-004)" on every kinetic output and in the exports. |
| O5 | `src/rnakf/api/server.py:89` | "Experimentally constrained (SHAPE/DMS-like reactivities)" | Deigan slope/intercept (`thermo.py:26-27`) are SHAPE (1M7) calibrations. They are applied to raw, **unnormalised** input (`prediction/inputs.py:71-101`, `thermo.py:44-47`), so the result depends on the user's scale. DMS is base-selective and needs different handling. The constrained mode has never been benchmarked (E-003 has no probing arm). | Say "SHAPE". Normalise (2–8 % or 90th-percentile) or require normalised input, and warn. Benchmark it, or label it "unbenchmarked". |
| O6 | `E-004_cotrans_benchmark_v2_results.md:40` | "This is a robust negative result" | With n = 4 bacterial RNAs, halted complexes, a single energy model and an approximate state space, "consistent" is defensible. "Robust" is not. | "consistent across 4 RNAs, two metrics and two index conventions". |
| O7 | `E-004_cotrans_benchmark_v2_results.md:33-35` | "the main limitation is the thermodynamic model's fidelity … not the treatment of kinetics" | The data cannot separate these. All kinetic predictors use the same energy model and a ≤20-state space. D1 (Boltzmann over K's states) ≈ K (`E-004 summary.md:16-17,72-77`), so the deficit tracks state-space truncation. The noise ceiling is split-half without a Spearman–Brown correction, so the true ceiling is higher. | Rephrase as a hypothesis. Report the Spearman–Brown-corrected ceiling. |
| O8 | `E-004_cotrans_benchmark_v2_results.md:39-41` | "Neither our kinetic engine … nor DrTransformer improves on it" | DrTransformer was run only for constructs ≤150 nt, with `--t-ext = --t-end = 1/v` (no post-elongation dwell) and default k0 (`scripts/benchmarks/run_cotrans_benchmark_v2.py:133-136`). It was therefore compared under conditions that the project's own analysis shows are unfavourable (K0 < K). Its k0 default is unverified (AUD-001 F15). | Run DrTransformer with the method dwell (`--t-end = T − L/v`) and at least two k0 values, or restrict the claim to "DrTransformer with no dwell". |
| O9 | `README.md:26-27`; `app.js:251` | "Monte Carlo fractions and Wilson 95% CIs" | The labelling is accurate (app.js:250 explicitly says these are not measured populations). The CI, however, looks like predictive uncertainty and it is not. See §5. | Add: "CI = sampling error of the model estimate only; does not reflect model error". |
| O10 | UI colour scale "Equilibrium pairing probability (predicted)" (`app.js:157`) | — | E-003 shows the probabilities are overconfident at the high end. ArchiveII bins at mean p 0.75 / 0.85 / 0.98 had observed pair frequencies of 0.50 / 0.61 / 0.83 (`pair_reliability_max10.csv`). Users will read the numbers as calibrated. | Show a calibration note, or a reliability curve, in the dot-plot and per-nt tabs. |
| O11 | `kinetics/cotrans.py:263-264` | Comment: "brief equilibration among candidates" | `_propagate(..., dt=0.0)` returns immediately (`:153-154`), so the comment describes something that does not happen. | Correct the comment, or implement it. |

Wording that is **honest and should be kept**: the evidence_class and ensemble_type fields (`pipeline.py:243-266`); the
footer at `index.html:139`; the mode hint at `app.js:68`; the cluster caveat at `app.js:250`; the E-002 and E-004
"negative result" headings; and Q2 described as "formally met, but not evidence for kinetics" (`E-004…results.md:24-30`).

## 5. What do the Monte Carlo cluster fractions and Wilson CIs actually estimate?

- They estimate the probability mass that the **Turner-2004 Boltzmann model** assigns to a region of structure space.
  That region is defined post hoc by average-linkage clustering of the *same* samples (`clustering.py:99-108`). Samples
  from `pbacktrack` are i.i.d. given the model, so the Wilson interval (`clustering.py:34-41`) is a valid binomial
  interval for Monte Carlo error **conditional on fixed cluster boundaries**.
- The interval does **not** include:
  1. variability of the cluster definitions themselves (k, membership and centroids change with the seed, and the CH
     choice and the 4-bp separation rule at `:111-113` are data-dependent);
  2. energy-parameter uncertainty;
  3. the model's miscalibration against real structures (E-003, §4 O10);
  4. any kinetic or cellular non-equilibrium effect.
- With n = 1000 the intervals are about ±3 %. That looks precise, but it is precision about a model quantity. The project's
  own directive warns against "unjustified precise conformer populations" (DIRECTIVE.md §5). The labelling avoids calling
  them populations, but the CI invites that reading.
- Recommendations:
  - Report seed-to-seed stability of the clusters (e.g., the adjusted Rand index over 10 seeds) alongside or instead of
    the Wilson CI.
  - For representative structures, the exact model probability is already shown (`pipeline.py:206`). For clusters, consider
    exact mass via constrained partition functions on the cluster-defining helices.
  - Present calibration (E-003) as the relevant uncertainty statement. Report it per RNA with an RNA-level bootstrap.

## 6. Is the negative result itself sound? (A reviewer will attack it from both sides)

Arguments a reviewer could use to say the benchmark **is biased against kinetics**:
- **The design is near-equilibrium.** Complexes were roadblocked and probed 30–120 s after the start
  (`AUD-001:112-113`). The authors of the source data note that halting "could permit local equilibration". This is the
  regime where equilibrium is expected to win, so the experiment is a weak test of the kinetic hypothesis.
- **The metric dilutes the signal.** A whole-profile Spearman over all scored positions is dominated by bulk
  helix/loop contrast. The hypothesis concerns transient, local intermediates, for example the terminator/antiterminator
  windows where the original papers saw non-equilibrium behaviour. No predictor was scored on pre-specified switch regions
  or on length-resolved transitions (e.g., the length at which a helix forms).
- **There is an implementation confound.** The state space is capped at 20 states with 1 % pruning (`cotrans.py:43-44`,
  `run_cotrans_benchmark_v2.py:108`), rates use findpath saddles as an upper bound on barriers, and k0 is unidentifiable.
  D1 ≈ K suggests the state space, not the dynamics, limits accuracy.

Arguments that the negative result **is nonetheless credible**:
- DrTransformer, an independent and established kinetic method, also loses.
- Adding dwell moves every kinetic predictor toward equilibrium and improves it (`E-004 results:21`).
- The result holds for both metrics and both index shifts.

Overall the conclusion "on these data, explicit cotranscriptional simulation does not improve nucleotide-level
reactivity prediction over the equilibrium ensemble of the emerged transcript" is supported. The conclusions "kinetics
does not matter" and "the energy model, not kinetics, is limiting" are not.

## 7. Most likely rejection reasons (ranked)

1. **No validated advance.** The product equals RNAfold + Sfold, the kinetic model underperforms the baseline, and the
   eukaryotic, splicing and Pol II claims in the framing are untested (§1, §2). Fatal for a methods or tool venue.
2. **Mismatch between scope and title.** The framing says "kinetics-aware" and "eukaryotic pre-mRNA, splicing", but the
   evidence is 4–5 bacterial riboswitch/SRP RNAs in vitro (O1–O3, §2). Reviewers will treat this as an overclaim.
3. **No independent test, small n.** E-004 is a non-blind re-analysis. The hold-out is mostly the same RNAs, and its seal
   is unverifiable. n = 4 makes any generalisation impossible (§3).
4. **The design favours the null and the metric is insensitive** (§6). Reviewers sympathetic to kinetics will say the
   negative result is uninformative.
5. **Comparator configuration.** DrTransformer was run without dwell and only up to 150 nt. CoFold was not run: only an
   unvalidated re-implementation exists (`rna_structure_tools_assessment.md:53`). Kinfold and Kinefold were not run (§4 O8).
6. **The uncertainty presentation is not calibrated** (§5; E-003 shows overconfidence) and the constrained mode is
   unvalidated (O5).
7. **The audit trail is incomplete.** E-003 has no report and is still "running" in the registry. The review ledger has a
   single entry. Figures, manuscript, model specification and `reports/modeling/` are empty.

## 8. What would make it publishable

**Reframe the paper as a rigorous, pre-registered benchmark (a negative result plus an open tool).** For example: "Does
explicit cotranscriptional kinetic simulation improve prediction of nascent RNA structure probing? A pre-registered
benchmark." Venue type: NAR / Bioinformatics / RNA (benchmark or software note), or PLoS Comput Biol. Required:

1. **Independent confirmation.**
   - Commit checksums for the hold-out and freeze a v3 pre-registration *now*.
   - Classify each hold-out set as new-RNA (BSUGLY, in vivo E. coli SPET-seq) or same-RNA/cross-chemistry (SRP,
     CBAG4P, CRCBFL, PFLZTP DMS).
   - Run all predictors once. The in vivo SPET-seq arm, with actively elongating polymerase and no roadblock, is the
     strongest test of kinetics available and should be the primary confirmatory set.
2. **A sensitive secondary endpoint.**
   - Pre-specify switch-region and helix-formation-length endpoints taken from the original papers (e.g., the length at
     which a terminator helix forms vs is observed).
   - Score them alongside whole-profile Spearman, and report Spearman–Brown-corrected ceilings.
3. **Fair and stronger comparators.**
   - Run DrTransformer with the method dwell and a k0 sweep.
   - Run real CoFold (binary or web server), or drop it with a stated reason.
   - Run Kinfold on the shortest constructs as an elementary-step reference.
   - Run an equilibrium model with a probing-trained energy function (e.g., EternaFold) to test the "energy model is
     limiting" hypothesis directly.
4. **State-space ablation.** Repeat K and D1 with max_states ∈ {20, 50, 100} and findpath width ∈ {4, 8, 16}. This shows
   whether the deficit is due to truncation.
5. **Statistics.** Use the RNA as the unit, report effect sizes with honest across-RNA uncertainty, and make no
   generalisation beyond the RNAs tested.
6. **Product honesty.**
   - Fix O1–O5 and O9–O10 before any release or preprint.
   - If the kinetic engine is exposed, use a "simulated scenario" label on every output, cite E-004 in the UI, and do not
     use it as the default.
7. **Keep splicing and eukaryotic claims out of the paper** unless a test against Saldi 2021 (slow-Pol II direction of
   change) or Rangan 2025 / Kumar 2022 pre- vs mature data is pre-registered and run. Otherwise list them as future work.

## 9. Unresolved questions for the team

- Does a systematic multi-tool benchmark already exist on the RMDB cotranscriptional SHAPE-seq/TECprobe sets? This is
  unchecked and decisive for the novelty of the reframed paper.
- Were any hold-out files opened, even for format inspection? If yes, disclose it.
- The SHAPE-Seq 1-nt offset direction remains unresolved (AUD-001 F3). It is currently handled only by a sensitivity
  analysis.
- What is DrTransformer's actual default k0, and does the v2 call use it?
- Seed stability of the clusters has not been measured.
