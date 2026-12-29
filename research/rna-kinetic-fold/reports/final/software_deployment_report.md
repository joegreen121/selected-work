# Software and deployment report (2026-10-16)

- Package: `rnakf` 0.2.0 (Python 3.11; ViennaRNA 2.7.2 pinned). Layout: `src/rnakf/{prediction,folding,ensembles,
  kinetics,splicing,data_processing,export,api}`, `app/frontend` (static JS/SVG), `tests/{unit,scientific,integration,
  security}` (79 tests passing at last run).
- Install/run: README (Windows/Linux/macOS commands); exact environment: `docs/reproducibility/pip_freeze.txt`,
  `conda_explicit.txt`. Dockerfile provided (non-root, pinned) but **untested** (no Docker on the build machine).
- API: `/api/predict` (process pool, 900 s limit, work budget, 20,000 nt/request), `/api/export` (validated),
  `/api/kinetic` + `/api/jobs/{id}` (background jobs, pool recovery), `/api/modes`, `/api/version`, `/api/health`.
  Security headers (CSP, nosniff); NaN/inf rejected; non-echoing validation errors.
- Every prediction carries run id, timestamp, model/software versions, configuration, kinetic assumptions, constraints,
  seed and warnings; results bundle (zip) with README.
- Reproducibility: deterministic engine (cross-hash-seed test), RNG lock, seeded sampling, benchmark run_info with git
  commit, data SHA256 and pre-registration path.
- Auto-resume: Windows scheduled task (hourly) running a read-only copy of `scripts/autoresume.ps1` from outside the
  repository with guards and limits (`docs/reproducibility/autoresume.md`).
- Audits: AUD-004 (software), AUD-005 (security/reproducibility), AUD-006 (product) — findings fixed.
- Known gaps: no export bundle for kinetic results; job results held in memory (bounded); licence not chosen.
