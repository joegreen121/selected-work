# Agent 04 — unresolved questions (2026-10-16)

1. CoFold-like re-implementation (`scripts/cofold_like.py`) is internally consistent but NOT validated against a compiled
   CoFold binary (no C compiler on this machine). Needs a Linux/WSL/CI build of `CoFold.tar.gz` and a structure-by-structure
   comparison on >=20 sequences; differences in ViennaRNA 2.0.4 vs 2.7.2 parameters/dangles must be separated from bugs.
2. CoFold paper (arXiv Eq. 12: multiply energies by gamma) vs code (positive energies multiplied by 2 - gamma): which was
   used for the published benchmarks? Code is what users ran; NAR equations are images and not machine-verified.
3. CoFold licence conflict: README permits research/commercial derivative works (no fee); e-rna.org page says CC BY-NC-ND.
   Our re-implementation contains no CoFold code, only the published formula, but this should be confirmed by Agent 12.
4. Does the ViennaRNA 2.7.2 Windows installer (`Install-ViennaRNA-2.7.2_64bit.exe`) include Kinfold and RNAup? Installing
   it is a system-level action requiring user approval.
5. DrTransformer runtime scaling on natural pre-mRNA segments (not random sequences) and sensitivity of final occupancies
   to `--k0`, `--t-ext`, `--o-prune`; k0 = 1e5 is a single global calibration, not measured per RNA.
6. Format/meaning of the built-in DMS priors (`RNA.probing_data_prior_probing_DMS_unpaired/paired`, 3948/4352 values) and
   which normalization the Eddy-style method expects — check ViennaRNA 2.7 docs before using in benchmarks.
7. NaN reactivities are not treated as missing by `sc_add_SHAPE_deigan` (verified); exact behaviour unknown — always
   convert NaN to a negative value. Check whether `probing_data_*` behave the same.
8. Parameter-cache behaviour after `RNA.params_load_*` without explicit `RNA.md()` (verified stale result once) — report
   upstream? Until then always pass a fresh `RNA.md()`.
9. EternaFold parameters are CONTRAfold-format; no verified ViennaRNA-format conversion exists in hand. Is there an
   upstream-maintained ViennaRNA `.par` for EternaFold? (Not found; do not hand-convert without validation.)
10. Probing-score thresholds for binarizing reactivity (e.g. top 25% vs bottom 50%) must be pre-registered with Agent 08.
11. (2026-10-16, loop-loop) Exact `vrna_pk_plex` dG_int definition (dangles? init?) - C source not inspected; inferred
    from RNAPKplex verbose output only. Fraction of PK initiation penalty that acts as a kinetic barrier (f) is
    unmeasured; seek measured PK / kissing-loop formation rates. Use of unsigned TBI Windows binaries (RNAPKplex,
    RNAlocmin) needs project-owner approval before adoption. See reports/modeling/loop_loop_interactions_assessment.md.
