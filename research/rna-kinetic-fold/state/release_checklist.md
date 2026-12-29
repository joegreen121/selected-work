# Release / acceptance checklist (DIRECTIVE §14) — status 2026-10-17
Legend: [x] verified · [~] partial (what is missing) · [ ] open

## Scientific
- [x] Literature review covers methods and competing claims (Agent 01; 95 refs; contrary evidence recorded)
- [x] Contribution defined and honestly assessed (novelty_assessment.md; manuscript framing as benchmark + tool)
- [x] Precise computational specification (docs/methods/methods.md; code)
- [~] Transcription/splicing variables represented — implemented; splicing not validated (E-009 uninformative) — BLOCKED by data
- [x] Alternative conformations and ensembles supported (clustering, loop-loop, kinetic ensembles)
- [x] Predictions distinguished from observations (evidence labels in API/UI/exports; AUD-006 fixes)
- [x] Appropriate baselines evaluated (RNAfold MFE/MEA/centroid; DrTransformer incl. per-length dwell; CoFold real
      binary not buildable — documented)
- [x] Leakage-resistant evaluation — grouped by RNA, pre-registered; sealed hold-out executed (E-011/E-012) and audited
- [x] Ablation and uncertainty — D1/H1/K0/k0/max_states/F, loop-loop (E-008), calibration (E-006)
- [x] Independent scientific (AUD-002) and adversarial (AUD-003) reviews completed
- [x] Limitations and negative results documented (docs/scientific_limitations; E-002/E-004/E-007 reports)

## Data
- [x] Machine-readable catalog (data/metadata/dataset_catalog.csv, holdout_catalog.csv)
- [x] Provenance and licensing recorded (state/data_manifest.csv); licence audit AUD-005 done (project licence: owner decision)
- [x] Reproducible harmonisation/QC (build_cotrans_benchmark_v2.py; checksums)
- [x] Raw/derived/simulated distinguishable (evidence fields; experiments vs data)
- [x] Limitations and missingness documented (benchmark README, AUD-001, reports)
- [x] Benchmark reconstructible from documented inputs and scripts

## Software
- [x] Launches per docs (README; verified locally)
- [x] Sequence input; [x] predictions use the actual model; [x] structure views; [x] mountain plots
- [x] Vienna-compatible outputs (incl. pf notation); [x] alternative/ensemble views; [x] exports
- [x] Automated tests pass (pytest: 79 passing at last run)
- [x] Independent software (AUD-004), security (AUD-005) and product (AUD-006) reviews done; fixes applied
- [x] Model versions/configs recorded per prediction
- [x] Invalid input and ordinary failures handled (integration + security tests; AUD-004 stress tests fixed)
- [~] Docker image — Dockerfile written, untested (no Docker on machine)

## Publication artifacts
- [x] Results traceable to code and data
- [x] Reproducible figures — Figs 1-7 with source data, scripts, captions
- [x] Figure source data and scripts preserved; [x] captions
- [x] Manuscript draft v0.2 reflects all results incl. negative ones (not submission-ready; stated)
- [x] Outstanding claims and limitations identified

## Project management
- [x] Persistent state current; [x] reviews and resolutions documented (review_ledger.csv, issue_ledger.csv)
- [x] Deliverables organised; [x] final report (reports/final/final_summary.md) identifies complete vs unresolved
- [x] lncRNA structure-function phase NOT started
