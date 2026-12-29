"""Build data/metadata/dataset_catalog.csv (agent 05, 2026-10-16).

Hand-curated catalog. Every row was checked on 2026-10-16 as stated in `verified_accessible`;
details and evidence are in agents/05_dataset_discovery/findings.md and sources.csv.
"""
import csv
import pathlib

COLS = (
    "dataset_id,name,category,accession,publication_doi,organism,cell_type_or_system,assay,"
    "measured_quantity,resolution,n_transcripts_or_rnas,file_formats,download_url,approx_size,license,"
    "in_vivo_or_in_vitro,nascent_or_mature,usable_for,limitations,value_score_1to5,verified_accessible"
).split(",")
R = []


def add(*v):
    assert len(v) == len(COLS), (v[0], len(v))
    R.append(dict(zip(COLS, v)))


# ---------- structure ground truth ----------
add("bprna_spot_ts0", "bpRNA-1m 80% CD-HIT split TR0/VL0/TS0 (SPOT-RNA)", "structure_ground_truth",
    "bpRNA-1m derived", "10.1038/s41467-019-13395-9", "many (Rfam/CRW/tmRNA/SRP/RNP/PDB)", "n/a",
    "comparative/curated annotations (bpRNA)", "base pairs (incl. pseudoknots, noncanonical)", "base pair",
    "TR0 10814; VL0 1300; TS0 1305 (verified by zip listing)", "bpRNA .st",
    "https://www.dropbox.com/s/w3kc4iro8ztbf3m/bpRNA_dataset.zip?dl=1", "11.1 MB",
    "no explicit license on host page; cite Singh 2019 + Danaee 2018", "n/a", "mature",
    "bp F1/MCC benchmark; within-family test",
    "comparative structures are inferred not measured; families shared between TR0/TS0 (sequence-identity split only)",
    5, "yes (downloaded: data/raw/spot_rna_bprna)")
add("bprna_new", "bpRNA-new (Sato 2021 cross-family test)", "structure_ground_truth", "zenodo:4430150",
    "10.1038/s41467-021-21194-4", "many (Rfam 14.2 families absent from bpRNA-1m)", "n/a",
    "Rfam seed structures annotated by bpRNA", "base pairs", "base pair", "5401 (HF datasets-server)",
    "bpseq (original tarball); dot-bracket parquet (mirror)",
    "https://zenodo.org/api/records/4430150/files/mxfold2-data.tar.gz/content (original); "
    "https://huggingface.co/datasets/multimolecule/bprna-new/resolve/main/test.parquet (mirror)",
    "20.4 MB tarball (all mxfold2 sets); 0.35 MB parquet", "CC-BY-4.0 (Zenodo); mirror relabels AGPL-3.0",
    "n/a", "mature", "cross-family generalization test",
    "Rfam-seed (comparative) structures; mirror dot-bracket may lose noncanonical detail",
    5, "yes (mirror parquet downloaded; Zenodo record verified via API)")
add("mxfold2_data", "mxfold2 dataset bundle (TrainSetA/TestSetA/TestSetB/bpRNA TR0/TS0/bpRNA-new)",
    "structure_ground_truth", "zenodo:4430150", "10.1038/s41467-021-21194-4", "many", "n/a", "curated",
    "base pairs", "base pair", "multiple sets (inspect README after download)", "bpseq",
    "https://zenodo.org/api/records/4430150/files/mxfold2-data.tar.gz/content", "20.4 MB (20360424 bytes)",
    "CC-BY-4.0", "n/a", "mature", "canonical benchmark splits used by mxfold2 and later tools",
    "not downloaded (exceeds 20 MB inspection cap by 0.36 MB); contents unverified", 5,
    "yes (Zenodo API metadata only)")
add("archiveii", "ArchiveII (Mathews lab; 10 families)", "structure_ground_truth", "none (lab archive)",
    "10.1261/rna.053694.115 (Sloma & Mathews 2016; to confirm)", "many", "n/a", "comparative sequence analysis",
    "base pairs", "base pair", "3975 (HF mirror); other papers report 2889-3864 after filtering",
    "dot-bracket parquet (mirror); ct (original/dl-rna)",
    "https://huggingface.co/datasets/multimolecule/archiveii/resolve/main/test.parquet ; family-split CT: "
    "https://github.com/marcellszi/dl-rna/releases/download/Data/ct-splits.tar.gz",
    "0.28 MB parquet; 33 MB ct-splits", "original: not stated; mirror AGPL-3.0", "n/a", "mature",
    "classic thermodynamic-model benchmark; family-wise CV",
    "original URL rna.urmc.rochester.edu/pub/archiveII.tar.gz returned 404 on 2026-10-16; redundant sequences; long rRNAs",
    4, "yes (mirror downloaded); original 404")
add("rnastralign", "RNAStralign", "structure_ground_truth", "none", "10.1093/bioinformatics/btx001 (Tan 2017; to confirm)",
    "many", "n/a", "comparative", "base pairs", "base pair", "37149 (HF mirror)", "parquet (mirror); ct (original)",
    "https://huggingface.co/datasets/multimolecule/rnastralign/resolve/main/train.parquet", "1.7 MB parquet",
    "mirror AGPL-3.0; original not stated", "n/a", "mature", "training set sharing ArchiveII families",
    "highly redundant; original URL rna.urmc.rochester.edu/pub/RNAStralign.tar.gz returned 404", 2,
    "mirror listed (not downloaded); original 404")
add("spot_pdb", "SPOT-RNA PDB sets TR1/VL1/TS1/TS2", "structure_ground_truth", "PDB-derived",
    "10.1038/s41467-019-13395-9", "many", "n/a", "3D structures annotated with DSSR",
    "base pairs incl. noncanonical", "base pair", "TR1 120; VL1 30; TS1 67; TS2 39 (verified listing)",
    "sequence + pair-label text files", "https://www.dropbox.com/s/vnq0k9dg7vynu3q/PDB_dataset.zip?dl=1",
    "0.16 MB", "no explicit license; PDB data CC0", "in vitro (crystal/NMR/cryo-EM)", "mature",
    "high-confidence test set; noncanonical pairs",
    "small; protein-bound / crystal context; TS3 and TS_hard only in SPOT-RNA2 package", 4,
    "yes (downloaded: data/raw/spot_rna_pdb)")
add("rivas_sets", "Rivas TrainSetA/TestSetA/B (mirror)", "structure_ground_truth", "HF multimolecule/rivas",
    "10.1261/rna.030049.111", "many", "n/a", "curated", "base pairs", "base pair",
    "train 3166 / validation 592 / test 430 (mirror)", "parquet", "https://huggingface.co/datasets/multimolecule/rivas",
    "~0.65 MB", "mirror AGPL-3.0", "n/a", "mature", "classic SCFG/thermodynamic benchmark",
    "mirror split names may not map 1:1 to TrainSetA/TestSetA/TestSetB", 3, "listed via HF API")
add("bprna_1m", "bpRNA-1m full", "structure_ground_truth", "bpRNA", "10.1093/nar/gky285", "many", "n/a", "curated",
    "base pairs", "base pair", "102318", "fasta/bpseq/dbn/ct/st + images",
    "https://bprna.cgrb.oregonstate.edu/bpRNA_1m_90.zip", "4.0 GB zip (HEAD); 5.4 MB parquet mirror multimolecule/bprna",
    "not stated on download page", "n/a", "mature", "pretraining / large-scale only", "redundant; huge zip incl. images",
    2, "HEAD only")
# ---------- cotranscriptional / probing ----------
add("rmdb_cotrans_shapeseq_lucks", "Cotranscriptional SHAPE-seq (Lucks lab): fluoride riboswitch, ZTP riboswitch, SRP RNA",
    "cotranscriptional_probing",
    "RMDB FLUORSW_BZCN_0001-0032; ZTPRSW_BZCN_0001-0016; SRPECLI_BZCN_0001-0004; SRPU21C_BZCN_0001-0005; "
    "SRP21CR_BZCN_0001-0003; SRA PRJNA342175, PRJNA510362, PRJNA667733",
    "10.1038/nsmb.3316; 10.1038/s41589-019-0382-7; 10.1016/j.molcel.2020.12.017",
    "B. cereus, C. beijerinckii, E. coli RNAs", "E. coli RNAP in vitro, halted elongation complexes",
    "cotranscriptional SHAPE-seq (BzCN, RT stop)", "per-length reactivity (rho) + reads per replicate",
    "nt x transcript length", "5 RNAs, 60 RDAT files; e.g. FLUORSW_BZCN_0001 has 213 data rows", "RDAT",
    "https://github.com/DasLab/rmdb.github.io/releases/download/data-riboswitches/<ID>.rdat ; "
    "https://github.com/DasLab/rmdb.github.io/releases/download/data-rna-structures/<ID>.rdat",
    "~5.6 MB total", "CC0 1.0", "in vitro", "nascent (halted TECs)",
    "direct test of cotranscriptional vs equilibrium prediction; +/- ligand",
    "bacterial RNAP; halted (not continuously elongating) complexes; RNAP footprint hides ~14-15 3' nt", 5,
    "yes (downloaded: data/raw/rmdb_cotrans)")
add("rmdb_tecprobe_strobel", "TECprobe-ML/VL (Strobel lab): crcB fluoride, pfl ZTP, ppGpp riboswitch, E. coli SRP",
    "cotranscriptional_probing",
    "RMDB CRCBFL_BZCN_0001-0006; PFLZTP_BZCN_0001-0008; PFLZTPS_BZCN_0001-0008; CBAG4P_BZCN_0001-0004; "
    "ECOSRP_BZCN_0001-0002; SRA PRJNA929456",
    "10.1038/s41467-023-43395-9; ECOSRP possibly 10.1038/s41467-025-60425-w (RMDB cites Szyjka, Kelly, Strobel; to confirm)",
    "bacterial riboswitches; E. coli SRP RNA", "E. coli RNAP in vitro", "TECprobe (SHAPE-MaP, BzCN, ShapeMapper2)",
    "per-length reactivity matrices", "nt x transcript length", "5 RNAs, 28 RDAT files; ECOSRP_BZCN_0001 186 lengths",
    "RDAT", "https://github.com/DasLab/rmdb.github.io/releases/download/data-general/CRCBFL_BZCN_0001.rdat (pattern per ID); "
    "https://github.com/DasLab/rmdb.github.io/releases/download/data-riboswitches/PFLZTP_BZCN_0001.rdat",
    "~1.6 MB", "CC0 1.0", "in vitro", "nascent (TECs)",
    "cotranscriptional benchmark with mutational-profiling chemistry; ligand titrations",
    "neighbouring-transcript smoothing applied (adjacent lengths not independent); bacterial in vitro", 5,
    "yes (downloaded: data/raw/rmdb_cotrans)")
add("rmdb_yxja_cotrans", "yxjA purine riboswitch cotranscriptional vs equilibrium-refolded SHAPE-seq",
    "cotranscriptional_probing", "RMDB YXJA135/160/220_COTR_0001-0002 and _EQR_0001-0002",
    "not verified (RMDB citation: Cheng, White, Brandt, Yu, Chen, Lucks)", "B. subtilis yxjA", "E. coli RNAP in vitro",
    "SHAPE-seq v2.1", "reactivity at fixed lengths", "nt", "3 lengths x 2 conditions x 2 entries", "RDAT",
    "https://github.com/DasLab/rmdb.github.io/releases/download/data-riboswitches/YXJA135_COTR_0001.rdat", "<0.1 MB",
    "CC0 1.0", "in vitro", "nascent vs refolded", "paired cotranscriptional vs equilibrium contrast (same sequence)",
    "few lengths; publication DOI not verified", 4, "yes (downloaded)")
add("saldi2021_tnet_dms", "Nascent RNA DMS (tNET-MaP-seq) and PIP-seq, WT vs slow R749H Pol II", "nascent_probing",
    "GSE149018", "10.1016/j.molcel.2021.01.040", "Homo sapiens",
    "HEK293 Flp-In T-REx, alpha-amanitin-resistant Rpb1 WT / R749H (slow)",
    "Pol II-IP nascent RNA DMS-MaPseq; RNase V1/One PIP-seq",
    "DMS reactivity (background-subtracted bedgraph), PIP structure score, protein footprints",
    "nt (genomic, hg19)", "genome-wide nascent (coverage-limited; count TBD)", "bedgraph/bed inside tar.gz",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE149nnn/GSE149018/suppl/GSE149018_processed_data_files.tar.gz",
    "5.6 GB", "GEO public; no explicit license", "in vivo (in cell)", "nascent (Pol II-associated, includes introns)",
    "KEY: elongation-rate perturbation of nascent structure (direction-of-change validation)",
    "hg19; DMS reports A/C only; Pol II-bound RNA includes protein effects; large single tarball", 5,
    "metadata verified; file map downloaded")
add("sun2019_icshape_compartments", "icSHAPE in chromatin / nucleoplasm / cytoplasm (HEK293, mES)",
    "probing_compartment", "GSE117840", "10.1038/s41594-019-0200-7", "H. sapiens; M. musculus", "HEK293; mouse ES cells",
    "icSHAPE (NAI-N3) in vivo and in vitro", "icSHAPE score per nt", "nt (ENST transcript coordinates)",
    "4686 transcripts in GSM3310469 (293 chromatin, in vivo)", "tab-delimited .out.txt.gz",
    "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM3310nnn/GSM3310469/suppl/GSM3310469_293_ch_vivo.out.txt.gz "
    "(+ GSM3310470/472/473/475/476 human; GSM3310478-485 mouse)", "1.6-5 MB per file", "GEO public; no explicit license",
    "both", "chromatin-associated (enriched nascent) vs nucleoplasm vs cytoplasm",
    "compartment contrast; nascent-vs-mature structure test",
    "processed scores are on mature transcript models (no intronic positions); RT-stop chemistry; hg38/mm10",
    4, "yes (one file downloaded)")
add("spitale2015_icshape", "icSHAPE mES cells in vivo / in vitro (polyA+)", "probing_transcriptome", "GSE64169",
    "10.1038/nature14263", "M. musculus", "mES v6.5; METTL3 KO", "icSHAPE", "RT stops (no processed files in GEO)",
    "nt", "transcriptome", "SRA raw only", "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE64169",
    "raw SRA (large)", "GEO public", "both", "mature (polyA+)", "in vivo vs in vitro contrast",
    "sample supplementary files NONE; processed tracks possibly in RASP (unverified)", 2, "metadata verified")
add("rouskin2014_dmsseq", "DMS-seq yeast and human (K562, fibroblast)", "probing_transcriptome", "GSE45803",
    "10.1038/nature12894", "S. cerevisiae; H. sapiens", "yeast; K562; fibroblasts", "DMS-seq (RT stop)",
    "DMS counts (wig / txt)", "nt", "transcriptome", "wig.gz, txt.gz",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE45nnn/GSE45803/suppl/ (yeast); human GSM1297493-GSM1297508",
    "5-7 MB per yeast wig; 58 MB K562 vivo", "GEO public", "both (vivo/vitro/denatured)", "mature (polyA+)",
    "in vivo vs in vitro vs denatured; yeast temperature series", "RT stop; A/C only; old assemblies", 3,
    "metadata verified")
add("zubradt2017_dmsmapseq", "DMS-MaPseq genome-wide and targeted (yeast, HEK293T, Drosophila)", "probing_transcriptome",
    "GSE84537", "10.1038/nmeth.4057", "S. cerevisiae; H. sapiens; D. melanogaster", "yeast; HEK293T",
    "DMS-MaPseq (TGIRT)", "mutation counts / normalized signal", "nt",
    "transcriptome + targeted (incl. yeast pre-mRNA vs mature RPL14A/RPL31B)", "txt.gz",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE84nnn/GSE84537/suppl/GSE84537_RAW.tar", "212 MB", "GEO public",
    "in vivo + denatured", "mature + targeted pre-mRNA", "pre-mRNA vs mature contrast (small); rRNA validation",
    "targeted pre-mRNA set is tiny", 3, "metadata verified")
add("incarnato2017_spetseq", "SPET-seq nascent RNA structure in E. coli", "nascent_probing", "GSE95567",
    "10.1093/nar/gkx617", "Escherichia coli", "E. coli in vivo; rnpB in vitro", "SPET-seq (DMS, coupled to RNA 3 prime end)",
    "per-length reactivity (RNA Framework .rc)", "nt x 3 prime end position", "rRNA, RNase P, transcriptome",
    "rc (RNA Framework binary) tar.gz; bedGraph",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE95nnn/GSE95567/suppl/GSE95567_SPET-seq.rc.tar.gz", "29 MB (+11 MB DMS-seq rc)",
    "GEO public", "in vivo + in vitro", "nascent", "in vivo cotranscriptional folding validation",
    "bacterial; .rc files need RNA Framework to parse", 4, "metadata verified")
add("rmdb_daslab_known_structure", "Das lab 2A3/DMS MaP on ArchiveII / PDB / Rfam libraries (OneMil2)",
    "probing_with_known_structure",
    "RMDB ARCHII_2A3_0000, ARCHII_DMS_0000, PDB130_2A3_0000, PDB130_DMS_0000, RFM130_*, PSEUDOB_*, POS240_*",
    "unpublished per RMDB (R. Huang, R. Das)", "synthetic/natural sequences", "in vitro, 24 C, 10 mM MgCl2",
    "2A3 SHAPE / DMS mutational profiling (RNA Framework)", "reactivity", "nt",
    "ARCHII 26518 constructs; PDB130 16320 constructs", "RDAT",
    "https://github.com/DasLab/rmdb.github.io/releases/download/data-general/ARCHII_2A3_0000.rdat ; "
    "https://github.com/DasLab/rmdb.github.io/releases/download/data-rna-structures/PDB130_2A3_0000.rdat",
    "81 MB (ARCHII) / 49 MB (PDB130) per file", "CC0 1.0", "in vitro", "n/a (synthetic constructs)",
    "reactivity-vs-known-structure calibration; probing-aware metrics",
    "constructs <=207 nt incl. flanks (likely windows of long RNAs); unpublished; mapping to source IDs unverified", 4,
    "metadata verified (detail pages)")
add("rasp", "RASP atlas of transcriptome-wide probing", "probing_database", "RASP", "10.1093/nar/gkaa880", "many", "many",
    "aggregated", "processed reactivity", "nt", "many datasets", "web download", "http://rasp.zhanglab.net/", "varies",
    "not checked", "both", "mostly mature", "convenient processed tracks (e.g. icSHAPE)",
    "HTTPS failed, HTTP 200; terms not checked", 3, "homepage reachable (HTTP)")
# ---------- elongation ----------
add("veloso2014_brudrb", "BruDRB-seq elongation rates (Ljungman lab)", "elongation_rate",
    "GSE55534 (GSM1338762, GSM1338766, GSM1338769, GSM1338771, GSM1338773)", "10.1101/gr.171405.113", "Homo sapiens",
    "fibroblasts, CSB, K562, MCF-7 and others", "BruDRB-seq", "gene-level elongation rate (last column; units to verify)",
    "gene", "2270 genes (K562 file)", "txt.gz (bed-like)",
    "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1338nnn/GSM1338771/suppl/GSM1338771_K562DRB10m1_elongation_rates.txt.gz",
    "65-91 KB per cell line", "GEO public", "in vivo", "nascent", "per-gene elongation prior; cell-type comparison",
    "hg19; one average per gene; DRB-release based", 4, "yes (downloaded by agent 02)")
add("fuchs2014_4sudrb", "4sUDRB-seq elongation velocities", "elongation_rate", "GSE57116", "10.1186/gb-2014-15-5-r69",
    "Homo sapiens", "HeLa", "4sUDRB-seq", "velocity + confidence interval per transcript", "gene",
    "~1577 rows (xlsx)", "xlsx.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE57nnn/GSE57116/suppl/GSE57116_velocity.xlsx.gz",
    "0.13 MB", "GEO public", "in vivo", "nascent", "elongation prior with uncertainty", "hg19 RefSeq IDs; HeLa only", 4,
    "yes (downloaded by agent 02)")
add("jonkers2014_groseq", "GRO-seq after flavopiridol/triptolide time course (mES)", "elongation_rate", "GSE48895",
    "10.7554/eLife.02407", "Mus musculus", "mouse ES cells", "GRO-seq time course",
    "wave-front elongation rates (eLife supplementary tables; not verified)", "gene", "to verify",
    "eLife supplementary (to verify)", "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE48895", "n/a",
    "eLife article CC-BY; GEO public", "in vivo", "nascent", "mouse elongation prior; exon/chromatin effects",
    "mouse; location of rate table unverified", 3, "GEO verified; rate table unverified")
add("danko2013_groseq", "GRO-seq elongation rates AC16 / MCF-7", "elongation_rate", "GSE41323; GSE41324",
    "10.1016/j.molcel.2013.02.015 (to confirm)", "Homo sapiens", "AC16; MCF-7", "GRO-seq wave tracking",
    "regression rate per gene", "gene", "small (hundreds)", "tsv.gz",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE41nnn/GSE41324/suppl/GSE41324_MCF7.10-40m.regressionRate.tsv.gz",
    "<3 KB", "GEO public", "in vivo", "nascent", "additional elongation prior", "few genes", 3,
    "yes (downloaded by agent 02)")
# ---------- splicing ----------
add("wachutka2019_ttseq", "TT-seq time series: donor/acceptor splice-site kinetics (K562)", "splicing_kinetics",
    "GSE129635", "10.7554/eLife.45056", "Homo sapiens", "K562", "TT-seq 4sU labelling time series",
    "T-to-C count table; per-site rates in paper supplement / rCube (to verify)", "splice site", "genome-wide", "tsv.gz",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE129nnn/GSE129635/suppl/GSE129635_TCount.tsv.gz", "25 MB",
    "GEO public; eLife CC-BY", "in vivo", "nascent", "per-intron splicing-rate prior or target",
    "rates must be derived (model-dependent) or taken from supplement", 4, "metadata verified")
add("drexler2020_nanocop", "nano-COP nascent long-read splicing kinetics (K562, S2)", "splicing_kinetics", "GSE123191",
    "10.1016/j.molcel.2019.11.017", "H. sapiens; D. melanogaster", "K562; Drosophila S2",
    "4sU chromatin RNA, ONT direct RNA + short read", "splicing intermediates; per-intron half-lives (supplement; to verify)",
    "intron / read", "genome-wide", "txt.gz (SI counts, end stats) in RAW.tar",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE123nnn/GSE123191/suppl/GSE123191_RAW.tar", "75 MB", "GEO public",
    "in vivo", "nascent", "splicing timing / distance-from-Pol II priors; coordination",
    "half-life table location unverified", 4, "metadata verified")
add("mukherjee2017_inspect", "RNA metabolism profiles: per-intron theta over 4sU time + INSPEcT rates (HEK293)",
    "splicing_kinetics", "GSE84722", "10.1038/nsmb.3325", "Homo sapiens", "HEK293",
    "4sU-seq time course (7.5-60 min) + fractionation",
    "per-intron theta/psi at 5 labelling times; gene-level synthesis/processing/degradation", "intron / gene",
    "genome-wide", "txt.gz (ST1-ST3) + readme",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE84nnn/GSE84722/suppl/GSE84722_ST2.txt.gz", "1-4 MB each", "GEO public",
    "in vivo", "nascent (labelled)", "directly usable per-intron splicing-progress table",
    "theta is excision fraction, not a rate; GENCODE v19 (hg19)", 5, "yes (readme downloaded; tables listed)")
add("pai2017_dm_splicing", "Drosophila S2 per-intron splicing half-lives", "splicing_kinetics", "GSE93763",
    "10.7554/eLife.32537", "D. melanogaster", "S2 cells", "4sU labelling time course",
    "per-intron splicing rates (supplementary; to verify)", "intron", "genome-wide",
    "RAW.tar; code github.com/athma/splicingrates",
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE93nnn/GSE93763/suppl/GSE93763_RAW.tar", "1.2 GB",
    "GEO public; eLife CC-BY", "in vivo", "nascent", "cross-species kinetics prior", "fly; rate table unverified", 3,
    "metadata verified")
# ---------- annotation ----------
add("gencode_v50", "GENCODE human release 50 (GRCh38)", "annotation", "GENCODE v50", "n/a", "Homo sapiens", "n/a",
    "annotation", "gene/transcript models", "nt", "all", "GTF/GFF3/FASTA",
    "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/latest_release/gencode.v50.annotation.gtf.gz ; "
    "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/latest_release/GRCh38.primary_assembly.genome.fa.gz",
    "GTF 125 MB; genome 846 MB; transcripts.fa 184 MB", "GENCODE open data (cite)", "n/a", "both",
    "sequence extraction incl. introns; transcript models", "must match assembly of each probing dataset", 5,
    "yes (HEAD 200)")
add("gencode_v19", "GENCODE human release 19 (GRCh37/hg19)", "annotation", "GENCODE v19", "n/a", "Homo sapiens", "n/a",
    "annotation", "gene/transcript models", "nt", "all", "GTF",
    "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_19/gencode.v19.annotation.gtf.gz", "38 MB",
    "GENCODE open data", "n/a", "both", "required for hg19 datasets (GSE149018, GSE55534, GSE57116, GSE84722)",
    "pair with https://hgdownload.soe.ucsc.edu/goldenPath/hg19/bigZips/hg19.fa.gz (949 MB) or liftOver chain "
    "https://hgdownload.soe.ucsc.edu/goldenPath/hg19/liftOver/hg19ToHg38.over.chain.gz (0.2 MB)", 4, "yes (HEAD 200)")
add("gencode_vM25", "GENCODE mouse M25 (GRCm38/mm10)", "annotation", "GENCODE vM25", "n/a", "Mus musculus", "n/a",
    "annotation", "gene/transcript models", "nt", "all", "GTF",
    "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_mouse/release_M25/gencode.vM25.annotation.gtf.gz", "29 MB",
    "GENCODE open data", "n/a", "both", "mm10 icSHAPE (GSE117840) mapping",
    "annotation version used by Sun 2019 not confirmed", 3, "yes (HEAD 200)")
add("ensembl_116", "Ensembl release 116 human GTF", "annotation", "Ensembl 116", "n/a", "Homo sapiens", "n/a",
    "annotation", "gene/transcript models", "nt", "all", "GTF", "https://ftp.ensembl.org/pub/release-116/gtf/homo_sapiens/",
    "not checked", "Ensembl open data", "n/a", "both", "alternative to GENCODE",
    "pub/current_gtf/ path returned 404; use versioned path", 3, "yes (directory 200)")

out = pathlib.Path(__file__).resolve().parents[2] / "data" / "metadata" / "dataset_catalog.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(R)
print(out, len(R))
