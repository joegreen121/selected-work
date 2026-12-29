# Independent audit report (consolidated; 2026-10-16)

Eight independent reviews were run as separate subagents that formed their own findings before reading the developer's
conclusions. Full reports: `reports/independent_audits/AUD-00*.md`; resolutions: `state/review_ledger.csv`.

| ID | Reviewer | Scope | Severity | Key findings | Resolution |
|---|---|---|---|---|---|
| AUD-001 | Agent 08 (benchmark/statistics) | v1 pre-registration + benchmark data | critical | ligand-bound data in primary set; RT linker scored; role/quality mislabels; one footprint/dwell for all methods; weak statistics | benchmark v2, pre-registration v2, re-analysis disclosed as non-blind |
| AUD-002 | Agent 09 (scientific) | E-004 + engine | high | negative result overstated (K ≈ D1 state-space coarseness); pruning artefact and refresh starvation; baseline inflation; footprint identifiable | claim narrowed; engine v0.2 fixes; E-007 re-analysis |
| AUD-003 | Agent 10 (adversarial) | whole project | major | nothing validated is novel; scope vs evidence; weak comparators; uncalibrated uncertainty; overclaiming wording | wording fixed; DrTransformer with dwell; calibration study; benchmark-study framing |
| AUD-004 | Agent 11 (software) | app/API/engine/install | critical | kinetic job hang; centroid tie crash; shared RNG; blocking/unbounded requests; NaN 500s; export issues | all fixed with regression tests |
| AUD-005 | Agent 12 (security/repro) | security, licences, provenance | high | pre-registration amendment contradicted by git record; unattended auto-resume risks; API overload; provenance gaps | correction recorded; auto-resume hardened; budgets; provenance in run_info; credits |
| AUD-006 | Agent 13 (product) | UI/visualisation | high | "measured" mislabel; loop-loop overlay errors; permissive probability presentation; accessibility | fixed; loop-loop opt-in, relative-score wording |
| AUD-008 | Agent 09 (scientific) | sealed hold-out E-012 (SPET-seq) | major | intermediates are decile pools (3' end overestimated ~18 nt); H-D part 2 omitted; median vs mean | report corrected; H-D part 2 run (supported) |
| AUD-007 | Agent 09 (scientific) | sealed hold-out E-011 | major | executed as pre-registered; interpretation over-claimed (variant count, sequence-specific, pooled equivalence, post hoc window) | corrections section; manuscript revised |

Disagreements were not forced to consensus; where reviewers were right, claims were narrowed or withdrawn. Remaining
open items: project licence (owner decision); residual risk of unattended auto-resume sessions (user informed); kinetic deficit size in E-012 uncertain (not re-run with safe windows).
