# Agent 01 — Literature and novelty findings (2026-10-16)

Saved by the orchestrator from the agent's returned summary (subagent sandbox blocked this .md write). Detail:
`reports/literature/{literature_database.csv (95 refs, DOI/PMID), existing_methods_matrix.csv, novelty_assessment.md,
rna_ensemble_review.md, systematic_search_protocol.md, search_log.csv}`; open items in `unresolved_questions.md`.

## Prior art
- Cotranscriptional/kinetic prediction is mature: CoFold (heuristic, no measured kinetics), Kinfold, Kinefold,
  Kinwalker, RNAKinetics, BarMap/Treekin, DrTransformer (documents `--pause-sites`), CoStochFold, Chen-lab models.
  Several accept a transcription-speed parameter. BarMap already handles discrete landscape changes.
- Biological hypothesis already strongly supported experimentally: Saldi 2021 Mol Cell (Pol II rate reshapes nascent
  human pre-mRNA structure and splicing); CAR-SPLASH PNAS 2025 ("RNA kinetic switches" near splice sites, speed-
  dependent AS); Kalinina 2021 (ATE1 competing structures).
- Pre- vs post-splicing structure and structure->splicing prediction exist: Rangan 2025 (yeast intron atlas incl.
  ensemble prediction), Kumar 2022 (MAPT ensembles predict exon 10 inclusion), Schärfen 2025 bioRxiv (reporter
  libraries + ML on predicted pairing probabilities).
- **Contrary evidence**: yeast CoSTseq (Schärfen 2025) and eSPET-seq (Yu 2023): nascent local structure largely
  resembles mature mRNA. Turowski 2020: structure modulates elongation -> measured speed as input risks circularity.
- Ensemble deconvolution from probing: DREEM/SEISMIC, DRACO, DANCE-MaP, sm-PORE-cupine, MERGE-RNA. ML predictors
  (SPOT-RNA, UFold, MXfold2, EternaFold, RNAformer, RibonanzaNet) mostly single-structure.

## Availability (2026-10-16)
- Windows/pip: ViennaRNA 2.7.2 wheels; DrTransformer 1.0 (pure Python, MIT, ViennaRNA >= 2.6.4); MXfold2 (MIT, C++
  build untested on Windows), RNAformer (Apache-2.0), arnie (MIT); RNAstructure Windows binaries.
- Not Windows-native: SEISMIC-RNA (py>=3.13, Linux/macOS), DRACO (GPL-3), EternaFold, LinearPartition, Treekin,
  BarMap, Kinwalker.
- CoFold: web server + CC BY-NC-ND download (no redistribution of adaptations). Kinefold http only.
- PyPI `draco` is an unrelated package — do not install.

## Most defensible novelty angle
No located tool combines (1) measured, position-varying elongation rates and pauses, (2) probabilistic intron
removal from measured per-intron splicing kinetics, (3) propagation of the predicted ensemble to the mature mRNA,
(4) benchmarking against eukaryotic nascent/pre-mRNA probing data. Defensible contribution = that integration +
a leakage-resistant benchmark (RNAfold, CoFold, DrTransformer at constant vs measured rates; direction-of-change tests
under slow Pol II with Saldi 2021 / CAR-SPLASH data), able to report "little gain". NOT novel: the mechanism,
cotranscriptional prediction, kinetic ensembles, structure-based splicing prediction.

## Limitations
Abstract-level screen; no full texts/supplements, Scholar or citation chasing; some tool options "not re-verified".
Top open check: whether Saldi / CAR-SPLASH / Rangan supplements contain simulations that weaken novelty.
No RNA tool named "Pathfinder" found (closest: RNAtabupath, Dotu 2010).
