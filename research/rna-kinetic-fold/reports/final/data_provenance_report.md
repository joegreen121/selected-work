# Data provenance report (2026-10-16)

Machine-readable records: `state/data_manifest.csv` (source URL, retrieval date, licence note, local path, SHA256),
`data/metadata/dataset_catalog.csv` (31 verified datasets), `data/metadata/holdout_catalog.csv` (sealed hold-out),
`data/metadata/holdout_SHA256SUMS.txt` (committed copy of hold-out checksums; files read-only on disk).

| Dataset | Source / licence | Use | Built by |
|---|---|---|---|
| RMDB cotranscriptional SHAPE-Seq/TECprobe (100 RDAT files) | RMDB GitHub releases; CC0 | development benchmark v1/v2 | `scripts/data/build_cotrans_benchmark*.py` |
| Sealed hold-out: BSUGLY TECprobe-VL DMS; same-RNA DMS; GSE95567 SPET-seq | RMDB (CC0); GEO | confirmatory E-011/E-012 | `scripts/data/build_holdout.py`, `scripts/benchmarks/run_spetseq.py` |
| bpRNA TR0/VL0/TS0, PDB TS1/TS2 (SPOT-RNA distribution) | Dropbox links in Singh et al. 2019 data statement; no explicit licence | structure benchmark, calibration fit | `run_structure_benchmark.py`, `run_calibration.py` |
| bpRNA-new, ArchiveII | Hugging Face multimolecule mirrors (AGPL label on mirror; original sources Zenodo 4430150 / ArchiveII) | structure benchmark | same |
| Pol II elongation rates (GSE57116, GSE55534, GSE41323/4) | GEO | literature priors (Agent 02) | agent scripts |
| GSE149018 processed files | GEO (Saldi et al. 2021) | E-009 | `scripts/benchmarks/run_e009.py` |
| hg19, GENCODE v19 | UCSC, EBI | E-009 | — |

Curation decisions with consequences (all logged): ligand detection, RT-linker trimming, depositor quality flags,
role labels, per-method footprint/probe time (AUD-001); hold-out variant labels (pre-scoring fix); legacy RC layout
(GSE95567). Raw, derived and simulated data are separated (data/raw, data/benchmarks, experiments, figures with
`data_kind` metadata). Large raw files are git-ignored; checksums and retrieval scripts allow reconstruction.
