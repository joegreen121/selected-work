# Agent 02 unresolved questions (2026-10-16)

1. **Method discrepancy.** Why do BruDRB-seq (Veloso, 1.25–1.75 kb/min) and 4sUDRB-seq (Fuchs, ~3.7 kb/min) differ
   about 2× in human cells? Candidates are wave-front calling (HMM vs fit), time windows and labelling efficiency. This
   determines whether a single default rate is meaningful. Proposed test: recompute both with one pipeline from raw
   data (GSE55534, GSE57116).
2. **Gene-level distribution shape.** Is the left skew and bounding (KS rejects lognormal and gamma) biological or a
   measurement-window artefact? A censoring-aware fit (treating window limits as censoring) has not been done.
3. **Veloso column semantics.** The 10th column of the GSM1338762–73 `*_elongation_rates.txt.gz` files is read as
   bp/min only because its medians match the paper. This needs confirmation from the GEO sample description or the
   authors.
4. **Danko file vs paper.** `GSE41324_MCF7.10-40m.regressionRate.tsv.gz` holds 81 genes, while the paper reports 140
   genes for MCF-7. Which filtering explains this?
5. **In-cell gene-body pause durations** are unmeasured. NET-seq and PRO-seq give occupancy only. Can pause dwell be
   bounded by combining NET-seq peak height with a TT-seq-derived initiation frequency (the Gressel framework)?
6. **Promoter-proximal pause dwell** ranges from 42 s (live-cell FRAP) to 6.9 min (GRO-seq Trp-chase half-life). How
   should premature termination and true dwell be separated for folding purposes, given that only released Pol II
   produces full-length RNA?
7. **Exon-associated slowing.** It is supported by regression (Jonkers) and NET-seq (Mayer), but not by qRT-PCR on
   long genes (Singh & Padgett) or by imaging (Coulon). Is it gene-class specific? This should be an ablation in
   agent 08's benchmark.
8. **Promoter ramp shape.** Is it a saturating exponential, a step, or a function of CTD phosphorylation and
   elongation-factor loading? No direct high-resolution measurement exists in the first ~5 kb.
9. **Exit offset in vivo for human Pol II with DSIF/PAF/SPT6 bound.** Does the DSIF "RNA clamp" or other factors
   sequester RNA beyond 15–18 nt? Is L different during backtracking (up to 27 nt protected)?
10. **Fold-back on kinetics.** Nascent structure suppresses backtracking in vitro (Zamft 2012). Should the model couple
    folding back to pause probability, or would that be over-parameterisation given the data available?
11. **Unretrieved data.** Jonkers 2014 gene rates (eLife Figure 3 source data 1), the Gressel 2017 gene-wise
    velocities (supplement), the Maslon 2019 Table EV1 and the Žumer 2021 GEO accession were not retrieved or verified.
12. **Secondary citations to verify in primary text.** Mason & Struhl 2005 (33 nt/s) and yeast E1103G at 2.3× in vivo.
