# Agent 05 — Unresolved questions (2026-10-16)

1. **ArchiveII / RNAStralign canonical source.** `rna.urmc.rochester.edu/pub/archiveII.tar.gz` and `RNAStralign.tar.gz`
   return 404. Is there a new official Mathews-lab URL? Until one is found, use the HF mirror or the dl-rna CT splits, and
   record the version (sequence counts across papers range from 2889 to 3975).
2. **mxfold2-data.tar.gz** (20.36 MB, CC-BY-4.0) is just over the 20 MB inspection cap. Approval is needed to download it.
   It is the cleanest CC-BY source for bpRNA-new and TestSetA/B.
3. **HF bpRNA-spot split sizes** (10934/1330/1411) disagree with the original SPOT TR0/VL0/TS0 (10814/1300/1305). Why? Do not
   use the mirror for TS0.
4. **Licences.** The SPOT Dropbox zips and bpRNA state no licence. The multimolecule mirrors relabel the data as AGPL-3.0,
   which may not reflect the original terms. Legal review is needed before redistribution; internal benchmarking with
   citation is probably fine.
5. **ECOSRP_BZCN and YXJA* publications.** RMDB lists authors but no DOI. Confirm against Szyjka/Kelly/Strobel 2025
   (doi:10.1038/s41467-025-60425-w) and Cheng et al. (Lucks lab).
6. **Das-lab ARCHII/PDB130 libraries.** These are unpublished. How do the 207-nt constructs map to ArchiveII/PDB IDs
   (windows? flanks?), and are they cleared for use in publications?
7. **GSE149018** (Saldi 2021): the processed tarball is 5.6 GB. Approval is needed to download it. Also: how many introns
   have adequate DMS coverage, and is the reactivity strand-separated per nucleotide?
8. **Sun 2019 icSHAPE chromatin fraction**: the processed files are on mature transcript models. Is any intron-level
   processed track available (RASP?), or is reprocessing from SRA needed?
9. **Per-intron splicing rate tables** for Wachutka 2019, Drexler 2020 and Pai 2017 are probably journal supplementary
   files. Their exact file names and URLs are not verified. Jonkers 2014 elongation rates are likewise unverified (eLife
   supplement).
10. **Human cotranscriptional probing with length resolution** (eSPET-seq or similar): no public human dataset found.
    SPET-seq (GSE95567) is *E. coli* only. Is there a human nascent 3'-end-resolved probing dataset (Incarnato lab, 2023+)?
11. **Units** of the Veloso elongation-rate column (kb/min assumed) and of the Fuchs velocity column need confirming from
    the papers.
12. **Assembly harmonization**: most kinetics tables are hg19 and GENCODE v19, while the icSHAPE data are hg38/mm10.
    Decide between liftOver and keeping dataset-native coordinates.
