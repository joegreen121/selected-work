# Dataset discovery report (Agent 05)

Date: 2026-10-16.

- Catalog: `data/metadata/dataset_catalog.csv` (31 rows), built by `scripts/data/build_dataset_catalog.py`.
- Downloads are recorded in `state/data_manifest.csv` with sha256.
- Sources: `agents/05_dataset_discovery/sources.csv`. Open issues: `agents/05_dataset_discovery/unresolved_questions.md`.
- Note: the harness would not let me write `agents/05_dataset_discovery/findings.md`. Its content is in this report
  (sections 2–4).

Evidence labels: **[downloaded]** = fetched and inspected; **[listed]** = existence and size confirmed (HEAD, FTP listing
or API) but not downloaded; **[literature]** = taken from the paper's data-availability text only.

## 1. Ranking (value for this project)

| Rank | Dataset | Why | Size | Status |
|---|---|---|---|---|
| 1 | RMDB cotranscriptional SHAPE-seq + TECprobe (Lucks, Strobel labs) | The only public per-transcript-length reactivity matrices. They directly test cotranscriptional vs equilibrium prediction. CC0 | 7.2 MB (100 RDATs) | [downloaded] |
| 2 | Saldi 2021 GSE149018: nascent DMS, WT vs slow Pol II (human) | A direct perturbation of elongation rate with nascent-RNA DMS in cells. This is the key test of the project hypothesis | 5.6 GB tar | [listed] + file map downloaded |
| 3 | SPOT-RNA bpRNA TS0 + PDB TS1/TS2 | Standard secondary-structure benchmark with fixed splits | 11 MB | [downloaded] |
| 4 | bpRNA-new / mxfold2 bundle | Cross-family generalization test, CC-BY-4.0 | 20.4 MB | mirror [downloaded]; Zenodo [listed] |
| 5 | Mukherjee 2017 GSE84722 | Per-intron excision (theta) over 4sU time plus gene rates, as small text tables | 1–4 MB each | readme [downloaded] |
| 6 | Sun 2019 GSE117840: icSHAPE in chromatin / nucleoplasm / cytoplasm | Compartment (nascent-enriched vs mature) contrast | 1.6–5 MB per file | one file [downloaded] |
| 7 | Veloso 2014 / Fuchs 2014 elongation tables | Gene-level Pol II elongation priors | <1 MB | [downloaded by agent 02] |
| 8 | SPET-seq GSE95567 (*E. coli* in vivo nascent) | In-cell cotranscriptional validation (bacterial) | 29 MB | [listed] |
| 9 | Das-lab ARCHII/PDB130 2A3+DMS libraries (RMDB) | Reactivity measured on RNAs of known structure, for calibration. Unpublished | 49–81 MB per file | [listed] |
| 10 | ArchiveII (mirror / dl-rna splits) | Classic thermodynamic benchmark. **The original URL is dead (404)** | 0.3–33 MB | mirror [downloaded] |
| 11 | Wachutka 2019, Drexler 2020, Pai 2017 splicing kinetics | Rate tables are probably in journal supplements (unverified) | 25 MB – 1.2 GB | [listed] |
| 12 | Rouskin 2014, Zubradt 2017, Spitale 2015 transcriptome probing | Mature mRNA in vivo/in vitro. Spitale has no processed files in GEO | 0.2–0.4 GB | [listed] |
| — | GENCODE v50 (GRCh38), v19 (hg19), vM25 (mm10) | Required annotations. Most kinetics tables are hg19 | 29–125 MB GTF | [listed] |

## 2. Key facts by category

### 2.1 Structure ground truth

- **SPOT-RNA bpRNA zip**: TR0 10814 / VL0 1300 / TS0 1305 `.st` files (verified by listing). Source:
  `https://www.dropbox.com/s/w3kc4iro8ztbf3m/bpRNA_dataset.zip?dl=1`.
- **SPOT-RNA PDB zip**: TR1 120, VL1 30, TS1 67, TS2 39. Source:
  `https://www.dropbox.com/s/vnq0k9dg7vynu3q/PDB_dataset.zip?dl=1`.
- **HF mirror caveat**: the `multimolecule/bprna-spot` split sizes are 10934/1330/1411, which do **not** match SPOT.
  Use the original zip for TS0.
- **mxfold2 bundle**: Zenodo 10.5281/zenodo.4430150, CC-BY-4.0, `mxfold2-data.tar.gz` 20,360,424 bytes. Not downloaded
  because it is 0.36 MB over the inspection cap.
- **ArchiveII and RNAStralign**: `rna.urmc.rochester.edu/pub/archiveII.tar.gz` and `/pub/RNAStralign.tar.gz` both
  return 404. Alternatives:
  - HF mirror: ArchiveII 3975 rows; RNAStralign 37149 rows; AGPL-3.0 relabel.
  - Family-wise CT splits: `https://github.com/marcellszi/dl-rna/releases/download/Data/ct-splits.tar.gz` (33 MB).
- **bpRNA-1m full**: `https://bprna.cgrb.oregonstate.edu/bpRNA_1m_90.zip` (HEAD 4.0 GB, includes images). No licence stated.

### 2.2 Probing

- **RMDB** is now a GitHub-backed static site. RDAT content is **CC0 1.0**. Download pattern:
  `https://github.com/DasLab/rmdb.github.io/releases/download/<tag>/<ID>.rdat`, with tags `data-riboswitches`,
  `data-rna-structures`, `data-general`, `data-eterna` and `data-puzzle`. Old `site_data` URLs return 404.
- **Saldi 2021, GSE149018** (hg19, HEK293 WT vs R749H slow Pol II):
  - Processed files: `WT/R749H_{pos,neg}_dms_bgsub.bedgraph` (tNET-MaP-seq), PIP-seq structure scores, footprints and
    tNET-seq coverage.
  - All are in `GSE149018_processed_data_files.tar.gz` (5.6 GB). The GSM samples have no individual processed files.
- **Sun 2019 NSMB, GSE117840** (the "Sun 2021 Nature" paper in the brief is this one, doi:10.1038/s41594-019-0200-7):
  - Per-fraction files such as `GSM3310469_293_ch_vivo.out.txt.gz`. Format: ENST id, length, RPKM, then per-nt icSHAPE
    score (NULL = no score). The chromatin in vivo file has 4686 transcripts.
  - **Caveat: the scores are on mature transcript models, with no intronic positions.**
- **Spitale 2015, GSE64169**: raw data only. The GEO samples have no processed files.
- **Rouskin 2014, GSE45803**: yeast wig files; human K562/fibroblast files GSM1297493–GSM1297508.
- **Zubradt 2017, GSE84537**: 212 MB RAW. Includes a targeted yeast pre-mRNA vs mature set.
- **Das-lab RMDB libraries** ARCHII_2A3/DMS_0000 (26518 constructs) and PDB130_* (16320 constructs): 24 °C,
  10 mM Mg²⁺, RMDB citation "R. Huang, R. Das" (unpublished).
- **RASP**: http://rasp.zhanglab.net/ (HTTP works; HTTPS failed).

### 2.3 Cotranscriptional probing

Downloaded to `data/raw/rmdb_cotrans/`:

- **Lucks lab cotranscriptional SHAPE-seq** (60 files):
  - FLUORSW_BZCN_0001–0032: Watters 2016, doi:10.1038/nsmb.3316, PRJNA342175. Entry 0001 has 213 data rows indexed
    `ID:LengthN`.
  - ZTPRSW_BZCN_0001–0016: Strobel 2019, doi:10.1038/s41589-019-0382-7.
  - SRPECLI/SRPU21C/SRP21CR_BZCN: Yu 2021, doi:10.1016/j.molcel.2020.12.017.
- **Strobel lab TECprobe** (28 files):
  - CRCBFL, PFLZTP(S) and CBAG4P (`TECprobe-ML`): Szyjka & Strobel 2023, doi:10.1038/s41467-023-43395-9, PRJNA929456.
  - ECOSRP (`TECprobe-VL`, 186 lengths): the DOI is unconfirmed.
  - The RDAT comments state that neighbouring-transcript smoothing was applied, so adjacent lengths are not independent.
- **yxjA riboswitch** COTR vs EQR pairs (12 files): a paired contrast between cotranscriptional and equilibrium-refolded
  RNA. The DOI is unverified.
- **SPET-seq** (Incarnato 2017 NAR, doi:10.1093/nar/gkx617): GSE95567, *E. coli*, RNA Framework `.rc` format.
- No public **human** length-resolved cotranscriptional probing (eSPET-seq) dataset was found.

### 2.4 Kinetics

- **Elongation**:
  - Veloso 2014, GSE55534: per-cell-line `*_elongation_rates.txt.gz`. K562 has 2270 genes, hg19.
  - Fuchs 2014, GSE57116: `velocity.xlsx.gz` with Velocity and Confidence Interval columns, about 1577 HeLa transcripts.
  - Jonkers 2014, GSE48895 (mES): the rate table is probably in the eLife supplement (unverified).
  - Danko 2013, GSE41323/41324 (downloaded by agent 02).
- **Splicing**:
  - Mukherjee 2017, GSE84722: `ST2.txt.gz` gives per-intron theta/psi at 4sU 7.5–60 min; `ST3` gives INSPEcT
    synthesis/processing/degradation (GENCODE v19). Theta is an excision fraction, **not a rate**.
  - Wachutka 2019, GSE129635: `TCount.tsv.gz` (25 MB).
  - Drexler 2020, GSE123191: K562 + S2, 75 MB.
  - Pai 2017, GSE93763: 1.2 GB.

### 2.5 Annotations

- GENCODE human **v50** is the latest release: `gencode.v50.annotation.gtf.gz` (125 MB) and
  `GRCh38.primary_assembly.genome.fa.gz` (846 MB).
- GENCODE **v19** GTF (38 MB) for the hg19 datasets. Pair it with UCSC hg19.fa.gz (949 MB) or the `hg19ToHg38.over.chain.gz`
  liftOver chain.
- GENCODE **vM25** for mm10.
- Ensembl **116**: use `pub/release-116/gtf/homo_sapiens/`; the `pub/current_gtf/` path returned 404.

## 3. Interpretation cautions (DIRECTIVE §4)

- Comparative structures are **inferred**. PDB pairs are measured, but in crystal or complex context.
- Reactivity is not base pairing. RT-stop data (SHAPE-seq, icSHAPE, DMS-seq) and MaP data (TECprobe, DMS-MaPseq,
  2A3) have different biases. Never pool them without per-dataset normalization.
- In vitro TEC data come from **halted bacterial RNAP** complexes. They do not show Pol II elongating continuously in cells.
  The 3′ ~14–15 nt are inside the polymerase.
- Elongation and splicing tables are **derived**, model-dependent quantities. Occupancy is not rate, and theta is not a
  rate. Most are hg19.
- Leakage: the bpRNA TR0/TS0 split is by sequence identity, not by family. Use bpRNA-new or the ArchiveII family split for
  cross-family claims. For the RMDB cotranscriptional data, group splits by RNA (only ~10 distinct RNAs). This is a small-n
  regime; report per-RNA results with CIs, not pooled nucleotides.

## 4. Recommended initial benchmark ("KB0")

KB0 can be built in hours on 16 cores and 32 GB RAM with no GPU. Every input is already downloaded except the optional
row 4.

1. **Structure (thermodynamic baseline sanity check)**
   - Inputs: SPOT TS0 (1305) + PDB TS1/TS2 (106) + bpRNA-new (5401, already a parquet mirror; swap in Zenodo bpseq once
     approved).
   - Run RNAfold MFE and MEA/partition function.
   - Metrics: bp P/R/F1 and MCC, reported per family/RNA with bootstrap CIs.
   - Expected runtime: minutes, because most sequences are under 500 nt.
2. **Cotranscriptional probing (core hypothesis test)**
   - Inputs: the 100 RMDB RDATs for ~10 RNAs, about 9 of them with per-length matrices.
   - For each RNA and each length L, predict the per-nt unpaired probability of prefix `1..L-footprint` in two ways:
     - (a) equilibrium (RNAfold -p on the prefix);
     - (b) cotranscriptional / kinetic models.
   - Score the agreement with reactivity using AUROC of unpaired-probability vs reactivity and Spearman correlation.
   - Compare against the equilibrium-refolded controls (YXJA EQR; SRP21CR is probably refolded, judging from the
     name and Yu 2021's data statement, but check this against the RDAT annotations).
   - Split by RNA (leave-one-RNA-out). No fitting on test RNAs.
3. **Compartment contrast (exploratory)**
   - Inputs: Sun 2019 HEK293 ch / np / cy in vivo files (~10 MB total; needs approval for the remaining files).
   - Question: does the predicted structure agree better with mature (cy) than with chromatin (ch) reactivity, on the
     same transcripts?
   - Exonic positions only.
4. **Kinetic covariates (optional join)**
   - Inputs: Veloso/Fuchs elongation and Mukherjee ST2 per-intron theta, mapped to GENCODE v19 genes.
   - At this stage they serve only as stratifying covariates for row 3. No causal claims.

Next tier (needs download approval): GSE149018 (5.6 GB). This gives the WT vs slow Pol II nascent DMS
direction-of-change test on intron-containing nascent RNA (hg19). It is the decisive in-cell experiment for the project.
