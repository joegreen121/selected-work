# E-009 pre-registration — human nascent RNA structure, WT vs slow (R749H) Pol II (GSE149018; Saldi et al. 2021)

Written 2026-10-16 BEFORE any GSE149018 value file was opened (only the GEO file-to-sample README was read).
Engine: rnakf 0.2.0 kinetic engine (commit recorded at run time). Genome hg19 (UCSC), GENCODE v19.

## Question
Does the kinetic model predict where nascent-RNA structure changes when Pol II is slowed? Equilibrium folding
predicts no sequence-intrinsic difference between WT and slow Pol II (Δ = 0), so any skill must come from kinetics.

## Data (processed GEO files; replicates already merged by depositors)
- DMS (tNET-MAP-seq, background-subtracted): WT_{pos,neg}_dms_bgsub.bedgraph, R749H_{pos,neg}_dms_bgsub.bedgraph.
- Independent assay for the gate: tNET PIP-seq structure scores without protein footprints:
  WT_{pos,neg}_structure_score_no_FP.bedgraph, R749H_{pos,neg}_structure_score_no_FP.bedgraph.
- Expression filter: WT_tNetSeq_rep{1,2,3}.bedgraph (mean).
Limitation stated in advance: replicate-level reproducibility cannot be assessed from merged processed files.

## Windows
Protein-coding GENCODE v19 genes (one strand-matched track per gene; overlapping antisense genes excluded).
Non-overlapping 100-nt windows tiling gene bodies (exons and introns). Keep windows with ≥ 20 A/C positions having
DMS values in both conditions and WT tNET-seq mean coverage ≥ 1 per nt. Per gene and condition, DMS values at A/C are
scaled by the gene's 95th percentile (clipped at 1). Observed ΔDMS_w = mean scaled DMS(R749H) − mean(WT) over the
window's shared A/C positions. ΔPIP_w = mean structure score (R749H − WT) over shared positions (higher = more paired).

## Gate (cross-assay consistency; must pass before any model is evaluated)
Spearman(ΔDMS_w, ΔPIP_w) < 0 with 95 % gene-block bootstrap CI < 0 (more reactive ⇔ less paired). If the gate fails,
E-009 is reported as uninformative for model testing and stops there.

## Model predictions (computed only after the gate passes)
Random sample of up to 2,000 gate-eligible windows (≤ 5 per gene, seed 20261016). For each window: segment = 150 nt
upstream context + window; kinetic engine K (v0.2 defaults) at v_WT = 2.5 kb/min and v_slow = 0.5 × v_WT
(sensitivity 0.3×, 0.73×; Agent 02), exit offset 15 nt; readout = unpaired probability of window A/C positions
averaged over Pol II positions 50, 200, 500 and 1,000 nt downstream of the window end (relaxation for d/v seconds;
downstream sequence not modelled — stated approximation). Predicted Δunpaired_w = slow − WT. H1 variant secondary.

## Primary test
Spearman(predicted Δunpaired_w, observed ΔDMS_w) > 0 with 95 % gene-block bootstrap CI > 0 → "kinetic model has
predictive skill for slow-Pol II structure changes". Otherwise: no demonstrated skill. Effect sizes reported in all
cases; the fraction of windows where the model predicts |Δ| > 0.05 is reported (if ≈ 0, the model cannot be tested).

## Secondary
Windows within ±50 nt of annotated splice sites; exon vs intron windows; sensitivity to the speed ratio.
