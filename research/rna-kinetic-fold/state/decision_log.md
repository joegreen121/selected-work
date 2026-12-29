# Decision log

| date | id | decision | rationale | alternatives | evidence |
|---|---|---|---|---|---|
| 2026-10-16 | D-001 | Use ViennaRNA 2.7.2 PyPI wheel inside a conda env (Python 3.11) | Bioconda has no win-64 build; wheel installs and passes RNAfold equivalence test | WSL/Docker (unavailable) | tests/scientific/test_thermo_consistency.py::test_mfe_matches_rnafold |
| 2026-10-16 | D-002 | Pin OpenBLAS instead of MKL | MKL 2026.1 (conda-forge) crashed on every matmul with 0xC06D007F | pip numpy wheels | reproduced with numpy-only script |
| 2026-10-16 | D-003 | Alternatives = Sfold-style clustering of seeded equilibrium samples, k by Calinski-Harabasz, single cluster if centroids < 4 bp apart; fractions are Monte Carlo estimates with Wilson CIs | Gives statistically interpretable alternatives instead of arbitrary suboptimal lists; labeled as thermodynamic-model probability | RNAsubopt energy lists (no probability mass interpretation), RNAshapes | Ding et al. 2005 RNA 11:1157 (to be verified by Agent 01) |
| 2026-10-16 | D-004 | Web stack: FastAPI + static vanilla JS/SVG (no build step) | No Node on machine; minimal dependencies; easy to audit | React/Vite | — |
| 2026-10-16 | D-005 | Kinetic modes are not exposed in /api/modes until implemented and tested | Directive 8.2 | — | tests/integration::test_health_version_modes |
