# CLAUDE.md — rna-kinetic-fold

Kinetics-aware RNA secondary-structure prediction platform. Governing spec: `DIRECTIVE.md` (read it first).

## On resume
1. Read `DIRECTIVE.md`, this file, `state/project_status.md`, `state/next_actions.md`.
2. `git status`, `git log --oneline -10`; run `.env\python.exe -m pytest -q`.
3. Continue from the highest-priority item in `state/next_actions.md`.

## Environment (Windows 11, no Docker/WSL/Node)
- Conda env at `.env/` (Python 3.11, created from miniforge `<home>\miniforge3`).
  Recreate: `conda env create -p .env -f environment.yml`, then `pip install -e .`
- ViennaRNA 2.7.2 via PyPI wheel (`import RNA`). Bioconda has no win-64 ViennaRNA.
- Run app: `.env\python.exe -m uvicorn rnakf.api.server:app --port 8765` then open http://127.0.0.1:8765
- Tests: `.env\python.exe -m pytest -q`

## Layout
- `src/rnakf/` package (folding, ensembles, kinetics, splicing, evaluation, export, visualization, api)
- `app/frontend/` static web UI served by FastAPI
- `agents/NN_*/` independent agent workspaces; `reports/` milestone reports; `state/` persistent project state

## Hard rules
- Never fabricate data/citations/results; label simulated vs measured vs predicted everywhere (incl. UI and exports).
- Do not start the dedicated lncRNA structure-function phase without explicit user authorization.
- Downloaded data goes in `data/raw/<dataset_id>/`, treated as untrusted; record in `state/data_manifest.csv`.
- Large raw data is git-ignored; keep checksums + retrieval scripts instead.
