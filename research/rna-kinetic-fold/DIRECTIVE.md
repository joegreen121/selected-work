# Master Project Directive (condensed record)

Source: user's "MASTER PROJECT DIRECTIVE: Build an RNAfold-Class, Kinetics-Aware RNA Structure Prediction Platform",
received 2026-10-16 in two parts (sections 0-12, then 13-15). This file is a faithful condensed record; where in doubt,
the stricter reading applies. If the user supplies the verbatim text, save it as `DIRECTIVE_verbatim.md`.

## 0. Mission and autonomy
- Build, validate, document and deliver a working, scientifically defensible RNA structure prediction platform that
  accounts for transcription kinetics, cotranscriptional folding, splicing kinetics/exon joining and other supported
  factors, and predicts alternative conformations/ensembles, not just MFE.
- Deliver: website/app, prediction engine, experimentally grounded evaluation, publication figures, reproducible
  software, full audit trail. Not just a proposal/notebook/mock-up.
- Work autonomously; research instead of asking routine questions; diagnose and retry on failure; record decisions.
- Use real subagents for independent work; keep persistent state in the repo; resume from last verified milestone.
- Bounded compute: budgets, timeouts, checkpoints. Never misrepresent incomplete work; never fabricate.
- **Authorization boundary:** do NOT begin the dedicated lncRNA structure-function phase without explicit user
  authorization. lncRNA data may be used only as labeled method-development or external validation, documented.
  On completion: final report, then wait.

## 1. Scientific vision
- Hypothesis (to test, not assume): integrating sequence, experimentally supported kinetics, transcript architecture
  and processing history improves prediction of local structural ensembles and their evolution vs appropriate
  existing methods. Must be able to report that features add little or help only for some classes.
- Scope: eukaryotic pre-mRNA/mRNA secondary structure; cotranscriptional folding; Pol II elongation, regional rates,
  pauses; nascent structure; intron/exon architecture; intron-specific splicing kinetics; co- vs post-transcriptional
  splicing; splice-site accessibility; alternative splicing/retained introns; refolding after exon joining; competing
  conformations; kinetic traps; mature ensembles; other supported factors.
- Model stages: initiation, nascent emergence, local structure competition, pausing/backtracking, splice-site
  emergence/recognition, spliceosome delay, intron removal/ligation, post-processing rearrangement, alternative
  pathways, mature ensemble. Architecture chosen by evidence and benchmark.

## 2. Independent agents
- `agents/00..14` each with AGENT.md, findings, sources, unresolved questions. Use actual subagents.
- Agents: literature/novelty, transcription kinetics, splicing kinetics, RNA structure/ensembles, dataset discovery,
  data integrity, model architecture, benchmarking/statistics, independent scientific audit, adversarial reviewer,
  software quality, security/reproducibility, visualization/product, publication/figures.
- Triple checks: novelty (01, 07, 10); data validity (05, 06, 09); performance (08, 09, 10); release (11, 12, 13).
  Reviewers write their findings before reading the developer's conclusions. Don't force consensus.
- Review ledger fields: review_id, artifact_or_claim, primary_author, independent_reviewers, review_status, findings,
  severity, supporting_evidence, resolution, remaining_uncertainty. Critical issues aren't resolved by disagreement.

## 3. Continuous literature discovery
- Sources: PubMed, Europe PMC, Crossref, Scholar, bioRxiv, GEO/SRA, ENCODE, structure DBs, PDB, GitHub, supplements,
  software docs, citation chasing. Log queries/dates/inclusion decisions. Respect ToS/licenses; no bypassing paywalls.
- Topics: cotranscriptional folding, trajectories/traps, Pol II rates/pauses, nascent sequencing/probing,
  transcription-splicing coupling, spliceosome kinetics, intron-specific rates, splice-site accessibility,
  structure-dependent AS, refolding after excision, nonequilibrium ensembles, RBPs, modifications, ions/temperature/
  crowding, degradation, methods combining kinetics+probing, ML for structure/ensembles, competing methods.
- Deliverables in `reports/literature/`: systematic_search_protocol.md, search_log.csv, literature_database.csv,
  existing_methods_matrix.csv, kinetic_measurements_review.md, splicing_kinetics_review.md, rna_ensemble_review.md,
  additional_folding_factors.md, novelty_assessment.md, unresolved_scientific_questions.md. Never invent citations.

## 4. Data
- Categories: A sequences/annotations; B transcription dynamics; C splicing kinetics; D structure probing (SHAPE,
  DMS, icSHAPE, SPET-seq/eSPET-seq, in-cell/in-vitro); E context (cell type, temp, ions, RBPs, mods, perturbations);
  F other factors (expandable catalog).
- Interpretation rules: occupancy != rate; steady-state intron abundance != splicing rate; reactivity != base pair;
  mature != nascent structure; in vitro != in cell; simulated != experimental; predicted != ground truth.
  Keep raw/normalized/derived/imputed/simulated distinguishable. Never silently merge incompatible datasets.
- Provenance per record: accession, DOI, file/sample IDs, URL, retrieval date, license, organism, assembly, cell type,
  conditions, assay, quantity, units, normalization, replicates, processing, QC flags, uncertainty, coordinates,
  measured/inferred/imputed/simulated.
- Harmonization checks: duplicates, assemblies, isoform ambiguity, strand/coordinates, mappings, sequence mismatch,
  units, batch, low-quality probing, condition mismatch, time units, unsupported inferences, leakage.
- Score datasets by value; build an initial benchmark before transcriptome scale.

## 5. Model
- Outputs: MFE baseline; alternatives; bp probabilities; per-nt paired probability; local ensembles; transitions
  during transcription; splicing-associated changes; effects of altered kinetics; justified uncertainty; distinction
  between constrained/inferred/predicted features. No unjustified precise conformer populations.
- Distinguish thermodynamic, kinetic and cellular ensembles.
- Transcription timing with propagated uncertainty; folding/refolding (nucleation, competition, traps, long range);
  splicing as a state change (not every intron removed immediately); modular additional factors with exclusion log.
- Architecture competition: thermodynamic, cotranscriptional algorithms, kinetic simulation, state-transition, ML,
  probing-constrained, hybrid. Simpler wins unless beaten on held-out data.

### 5.9 Reversible base-pair opening, refolding and time-dependent structural competition (added 2026-10-16, user: "important")
- Folding is dynamic and reversible: formed pairs can open and reform; the RNA can move between competing structures.
- Scenarios to model: local helix forms as soon as partners exist; later transcription adds a distant complement;
  transient (partial) opening lets the new sequence pair; the new interaction competes and may displace the old one
  (directly or via partially opened intermediates); outcome may be persistence, replacement, or a coexisting ensemble.
- Explicitly separate thermodynamic favourability from kinetic accessibility (barriers, intermediates, capture of
  transiently open regions before trapping).
- Consider where supported: pair opening/closing rates; helix stability and neighbour effects; timing of nucleotide
  availability; competition between old and new partners; partial opening, strand displacement, alternative pathways;
  pauses/elongation speed; equilibrium vs kinetically trapped states; splicing/exon joining changing interactions.
- Do NOT assume helix age determines stability, that every opening melts the whole helix, or that a more favourable
  long-range interaction automatically displaces a local one.
- Physically justified kinetic framework (stochastic state transitions / simulation); separate measured parameters
  from inferred values; if data cannot support quantitative rates, say so.
- Required validation scenarios: (1) local helix stays stable despite later transcription; (2) local helix replaced
  by a long-range interaction shortly after forming; (3) favourable alternative fails to form in the available time
  (kinetic barrier); (4) transient opening lets a competing structure nucleate and stabilise; (5) ≥2 conformations
  coexist with time-dependent probabilities; (6) splicing changes the landscape and permits new interactions.
- UI should show the time-dependent ensemble, pair probabilities, transitions and uncertainty, and distinguish
  equilibrium from cotranscriptional kinetic ensembles. Goal: which structures form, when, how they compete, and
  whether transitions are realistic under the biological conditions.
- (added 2026-10-16, user) Loop-loop interactions must be considered too: kissing loops (hairpin loop-hairpin loop
  pairing), H-type pseudoknots (loop pairing with sequence outside its own stem) and other loop-connecting tertiary
  pairings, including their cotranscriptional formation/competition and their effect on splicing-relevant
  structure. Nested (pseudoknot-free) secondary-structure models cannot represent these; evaluate pseudoknot-capable
  energy models/tools, state what each can and cannot represent, and report where the absence of loop-loop
  interactions limits predictions (e.g., riboswitch pseudoknots in the probing benchmark).

## 6. Validation
- Baselines: RNAfold, CoFold, other cotranscriptional/kinetic methods, properly configured.
- Metrics: bp P/R/F1, MCC, per-nt accuracy, calibration, Brier, local accuracy, agreement with probing (probing-aware),
  condition/perturbation changes, cross-dataset generalization. Document each metric's limits.
- Leakage-resistant grouped splits (gene, dataset, condition), designed early; external validation; no test-set tuning.
- Ablations of each feature; perturbation validation (direction of change); no causal claims from correlation.
- Statistics: CIs, sample sizes, gene-level dependence (nucleotides are not replicates), failed analyses, sensitivity.

## 7. Software
- Modular layout (src/, app/, tests/{unit,integration,regression,scientific,performance,security}, benchmarks/,
  experiments/, figures/, models/, docs/, reports/, scripts/, logs/, state/). Python default; documented API; web UI.
- Reuse ViennaRNA etc via supported interfaces; check licenses; lock environments; record versions.
- Must install per docs, launch, validate input, run actual model, display in browser, export, reproducible
  benchmarks, safe long jobs, version-stamped, failure-safe, tested, resource docs, no private services; Docker if feasible.

## 8. Application
- Input: sequence, FASTA, multiple sequences, transcript IDs, annotations, coordinates, intron/exon, measured kinetics,
  probing constraints, context. Required vs optional clearly marked; defaults disclosed; never imply measured kinetics.
- Modes (only if implemented and tested): sequence-only baseline, kinetics-informed, experimentally constrained,
  comparative kinetic scenarios.
- 2D structure view (labels, pairs, stems, highlight, intron/exon, splice sites, probability overlay, legend, SVG/PNG
  export, zoom/pan, region selection, sequence navigation). Genuine mountain plot (+ ensemble-aware variant).
- Outputs: dot-bracket, Vienna text, bp-probability tables, CT, JSON, per-nt CSV, FASTA. Validated.
- Mandatory alternative structures/ensembles: ranked, scored, differences, per-nt probabilities, competing helices,
  uncertain regions, summaries, kinetic comparisons; label sampling vs kinetic vs experimental vs model alternatives.
- Transcription/splicing trajectory views labeled as simulated. Comparisons across scenarios.
- Every prediction carries input, provenance, model/software version, config, kinetic assumptions, constraints, seed,
  run id, timestamp, warnings. Downloadable results bundle.

## 9. Figures and reports
- Figures only when supported by analyses; SVG/PDF + PNG, source data, script, metadata, caption; failure cases
  included; manifest in state/figure_manifest.csv; `figures/publication/figure_XX_name/`.
- Milestone reports (question, methods, data, results, interpretation, limitations, failures, decisions, next).
  Don't overwrite important reports without history (git).
- Final: methods report, validation report, data provenance report, independent audit report, software/deployment
  report, manuscript draft, limitations/future work, final summary.

## 10. State
- state/: project_status.md, current_milestone.md, next_actions.md, decision_log.md, issue_ledger.csv,
  review_ledger.csv, experiment_registry.csv, data_manifest.csv, figure_manifest.csv, release_checklist.md.
- Checkpoint: save, report, update state, test, record, commit (no secrets/large raw data).
- Resume: read DIRECTIVE.md + CLAUDE.md, git status, state files, failed jobs, tests, last milestone, continue.
- Progress = verified capabilities, not files or hours.

## 11. Failure handling
Diagnose, research, >=2 alternatives for major blockers, test, compare, record, continue. If model doesn't beat
baseline, find out why; deliver strongest validated model and document limits.

## 12. Integrity (mandatory)
No fabrication; simulated never labeled experimental; predicted never "validated"; no novelty claim without prior-art
assessment; no silent metric changes; keep failed experiments; disclose test-set reuse; no correlated-as-independent;
no causality from correlation; review licenses/risks of external code; no secrets; inspect/isolate downloaded scripts;
never overwrite only copy of data; verify completion; polish != publishable.

## 13. Phases
0 Repo/env assessment, structure, CLAUDE.md, state, agents, smoke test. 1 Literature/novelty -> model spec.
2 Dataset discovery/feasibility -> benchmark + provenance pipeline. 3 Baseline app (input, fold, dot-bracket, 2D view,
mountain plot, downloads). 4 Kinetics-aware model with alternatives/uncertainty; compare mechanistic/ML/hybrid.
5 Benchmarks, ablations, calibration, external & perturbation validation, reviews. 6 Ensemble & kinetic visualization
distinguishing predicted/measured/simulated. 7 Hardening + software/security/scientific audits. 8 Publication package.
9 Acceptance checklist, release artifacts, completion report, then WAIT for lncRNA authorization.

## 14. Definition of done (check only when verified, not because a file exists)
- Scientific: literature covers methods & competing claims; contribution defined/honestly assessed; precise spec;
  kinetics/splicing represented where supported; ensembles supported; predictions vs observations distinguished;
  baselines evaluated; leakage-resistant evaluation; ablation & uncertainty; independent & adversarial reviews;
  limitations & negative results documented.
- Data: machine-readable catalog; provenance & licensing; reproducible harmonization/QC; raw/derived/imputed/simulated
  distinguishable; limitations/missingness documented; benchmark reconstructible.
- Software: launches per docs; sequence input; actual model; structure views; mountain plots; Vienna outputs;
  alternative/ensemble views; exports; tests pass; software & security reviews; versions/configs recorded; safe failures.
- Publication: results traceable; reproducible figures in proper formats; source data & scripts; captions & methods;
  manuscript accurate; outstanding claims/limitations identified.
- Management: state current; reviews & resolutions documented; deliverables organized; final report of complete vs
  unresolved; lncRNA phase not entered without authorization.

## 15. First actions
Inspect env; create structure & agents; read subagent docs; launch literature, kinetics, structure, dataset
investigations; review cotranscriptional/ensemble methods; inspect datasets; set initial question, benchmark, criteria;
build first sequence-to-structure app on a verified engine; start the model-development/review cycle; keep state updated.
Priority: most defensible, useful, well-validated system the evidence permits, not apparent sophistication.

## 16. Automatic resumption (added 2026-10-16, user)
If a session stops because time or token/usage limits run out, work must restart automatically once the limit
recharges. Implemented as the Windows scheduled task `rnakf-autoresume` (hourly) running `scripts/autoresume.ps1`,
which launches Claude Code headless with the resume protocol (section 10.3) unless: `state/COMPLETE` exists (project
finished / waiting for lncRNA authorisation), a previous auto-resume is still running, or project files changed in
the last 30 minutes (an interactive session or compute job is active). Remove with `schtasks /Delete /TN rnakf-autoresume /F`.
