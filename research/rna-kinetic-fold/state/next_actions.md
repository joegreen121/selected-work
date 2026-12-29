# Next actions — WAITING STATE (2026-10-17)

The core project's acceptance criteria are met or documented as blocked (see state/release_checklist.md and
reports/final/final_summary.md). `state/COMPLETE` has been created; the auto-resume task will not start new sessions.

Awaiting user decisions:
1. lncRNA structure-function phase: NOT started. Nothing was downloaded and no experiment was
   run. The planning document is withheld from the public copy of this repository.
2. Project licence choice before any public release.
3. Whether to keep, disable or remove the auto-resume scheduled task (`schtasks /Change /TN rnakf-autoresume /DISABLE`).

Optional future work if requested (reports/final/limitations_future_work.md): replicate-resolved GSE149018 re-analysis
from raw reads; K re-run on E-012 with safe windows; finer kinetic state spaces; probing-aware energy refinement.
