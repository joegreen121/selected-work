# E-009 results — human nascent RNA, WT vs slow (R749H) Pol II (GSE149018): gate failed, test uninformative

Date 2026-10-16. Pre-registration: `E-009_preregistration_slow_polII.md` (committed before any value file was opened).
Code: `scripts/benchmarks/run_e009.py` (I/O reimplemented as streaming before the windows stage; analysis unchanged).
Outputs: `experiments/E-009_slow_polII/` (windows.csv.gz, gate.json, tar_members.txt).

## Data processing
GENCODE v19 protein-coding genes without antisense overlap; 100-nt windows; ≥ 20 A/C positions with DMS values in
both conditions; gene-level 95th-percentile scaling. 159,330 candidate windows; 159,157 passed the WT tNET-seq
coverage filter (mean ≥ 1/nt) in 8,250 genes. As anticipated before running, the filter was nearly non-binding
because tNET-seq replicate 3 is on a much larger scale than replicates 1-2 (the pre-registered rule averages them).
38,269 windows (5,426 genes) had ≥ 10 positions with PIP-seq structure scores in both conditions.

## Pre-registered gate (cross-assay consistency)
Spearman(ΔDMS, ΔPIP) = **+0.014** (gene-block 95 % CI +0.003 to +0.024). The gate required a negative correlation
(more DMS-reactive ⇔ less paired, assuming higher PIP-seq structure score = more double-stranded, the usual PIP-seq
convention). **Gate failed → E-009 is uninformative for model testing and stops, as pre-registered.** No kinetic
predictions were computed.

## Interpretation
With replicates merged in the processed files, the WT-vs-slow Pol II differences in nascent DMS reactivity and in
nuclease-based structure scores do not agree at 100-nt resolution (if anything, a very weak positive association).
The processed data therefore cannot serve as a reliable target for predicting where structure changes when Pol II
is slowed. This does not contradict Saldi et al.'s reported global/regional effects; it means our window-level test
design cannot extract a consistent signal from these files. A replicate-resolved re-analysis from raw reads (SRA) or
larger windows/aggregation might, but would require a new pre-registration.

## Limitations
Merged replicates (no replicate-level reproducibility); PIP-seq sign convention assumed; coverage filter nearly
non-binding; 100-nt windows may be too small for these data.
