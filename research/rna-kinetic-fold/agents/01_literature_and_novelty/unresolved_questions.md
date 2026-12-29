# Agent 01 unresolved questions (2026-10-16)

1. Do any supplements of Saldi 2021 (L39), CAR-SPLASH (L41) or Rangan 2025 (L42) contain in-house kinetic or cotranscriptional simulations? This is unchecked and would affect the novelty claim.
2. Does the CoSTseq/eSPET-seq finding (nascent local structure ≈ mature, yeast) hold in human cells? No human Pol-position-resolved probing dataset was located.
3. DrTransformer: what is the exact CLI flag for elongation time per nucleotide, and does it accept position-varying rates? The README only documents `--pause-sites` and `--t-fast`. Inspect the source or `--help`.
4. Kinefold and Kinwalker: verify the transcription-rate parameter options and current server/build status.
5. CoFold: what does the download link provide (source or binary), what is its licence for redistribution in an open platform (the CC BY-NC-ND notice suggests no adapted redistribution), and does a partition-function mode exist?
6. RNAstructure, EternaFold and LinearPartition: what are the exact licence terms (GitHub reports NOASSERTION)? Is there any commercial/redistribution restriction?
7. RibonanzaNet, Ribonanza and RNAformer: are there peer-reviewed versions (only bioRxiv 2024 located)?
8. Is there a published 2026 Schärfen/Neugebauer follow-up (S21 cites PMID 41278789, the 2025 bioRxiv)? Monitor bioRxiv.
9. How should NET-seq occupancy be converted into pause dwell times without conflating occupancy with rate (L60)? Defer to Agent 02.
10. Which public datasets provide single-molecule mutational profiles (needed for DRACO/DANCE/SEISMIC deconvolution) of human nascent or pre-mRNA? Defer to Agent 05.
11. Search gaps: Google Scholar, Scopus, conference proceedings (RECOMB, ISMB, WABI), and forward-citation chasing of CoFold, DrTransformer and Saldi 2021 were not done.
12. "Pathfinder": no RNA tool by that exact name was located. RNAtabupath (L09) is listed as the nearest match. Confirm what the directive author intended.
