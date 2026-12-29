# Splicing kinetics and structure-splicing coupling: review for the kinetic folding model

Author: Agent 03 (splicing kinetics). Date: 2026-10-16. Status: first pass, written independently (no developer
conclusions read). Every value below was read from the cited paper's full text or abstract (Europe PMC / PMC) or
from GEO metadata on 2026-10-16. Identifiers were checked against Europe PMC and NCBI E-utilities. Where I could not
check something, it is marked **[unverified]**.

Interpretation rules used here (from DIRECTIVE section 4): a steady-state intron level is not a rate. A
"co-transcriptional splicing efficiency" (a fraction) is not a half-life. A half-life from a first-order fit depends on
the model; a "donor bond" half-life includes the time to transcribe the intron. Measurements from different cell types
are not interchangeable.

---

## 1. Key measured quantities

| # | Quantity | Value | Units | Organism / cell | Method | Citation |
|---|---|---|---|---|---|---|
| 1 | Median splicing half-life, mRNA junctions | 7.2 (mRNA) vs 11 (lincRNA) | min | Human K562 | TT-seq, 2-60 min 4sU time course, first-order fits | Wachutka et al. 2019 eLife, doi:10.7554/eLife.45056 |
| 2 | Acceptor-bond half-life, introns > 2 kb | plateau ~4 (median) | min | Human K562 | same | Wachutka 2019 |
| 3 | Donor-bond half-life, introns > 7.7 kb | ~8 (median); rises with intron length (it includes intron transcription time) | min | Human K562 | same | Wachutka 2019 |
| 4 | Donor vs acceptor half-life, first introns | donor 2.5-fold longer (median) | ratio | Human K562 | same | Wachutka 2019 |
| 5 | Number of sites with kinetic estimates | 162,134 donor; 177,543 acceptor; 156,825 junction bonds (>=100 reads) | count | Human K562 | same | Wachutka 2019 |
| 6 | Reliable estimation range | half-lives < 1 min unreliable (median error > 100%) | min | (simulation) | same | Wachutka 2019 |
| 7 | Variance in half-life explained by splice-site sequence | ~19% donor, ~20% acceptor (median relative error 150%) | fraction | Human K562 | regression on sequence | Wachutka 2019 |
| 8 | Median splicing time per event | 6.7 | min | Human HEK293 | 4sU 7.5-60 min, INSPEcT | Mukherjee et al. 2017 NSMB, doi:10.1038/nsmb.3325 (value as quoted by Wachutka 2019; HEK293 and time points from GEO GSE84722) |
| 9 | Median precursor-junction half-life | 14.0 (range: under 1 min to ~1 h) | min | Mouse dendritic cells, LPS response | 10 min 4sU pulses every 15 min, DRiLL model | Rabani et al. 2014 Cell, doi:10.1016/j.cell.2014.11.015 |
| 10 | Median intron half-life | 2.0 (25,576 constitutive introns); 1.7 for 60-70 nt introns; 2.7 for 40-50 nt introns | min | *Drosophila* S2 | 4sU 5/10/20 min, junction dynamics | Pai et al. 2017 eLife, doi:10.7554/eLife.32537 |
| 11 | U12 vs U2 intron half-life | 4.9 vs 1.9 (n=7 U12, not significant) | min | *Drosophila* S2 | same | Pai 2017 |
| 12 | Last intron slower than last-exon transcription | in 92% of genes | fraction | *Drosophila* S2 | same | Pai 2017 |
| 13 | Splicing within 5-10 min of 3'SS synthesis, for introns 1-240 kb; U12 introns within 10 min | 5-10 | min | Human cells, large genes | in situ, timed transcription waves, qRT-PCR | Singh & Padgett 2009 NSMB, doi:10.1038/nsmb.1666 |
| 14 | Pol II elongation rate in the same study | ~3.8 | kb/min | Human | same | Singh & Padgett 2009 |
| 15 | Intron lifetime (transcribed and excised) | 20-30 (beta-globin); 31±6 (strong Py) vs 43±14 (weak Py) for IgM reporter | s | Human cells, reporter genes | live-cell MS2/lambdaN imaging | Martin et al. 2013 Cell Rep, doi:10.1016/j.celrep.2013.08.013 |
| 16 | Splicing onset / completion (Pol II position past 3'SS) | onset ~26-27 nt; completion ~129 nt | nt | *S. cerevisiae*, 87 genes | SMIT + long-read nascent RNA | Oesterreich et al. 2016 Cell, doi:10.1016/j.cell.2016.02.045 |
| 17 | Effect of fast Pol II on SMIT kinetics | half-max and completion 2.5x and 2.7x farther downstream | ratio | *S. cerevisiae* | same | Oesterreich 2016 |
| 18 | Median distance from Pol II to the nearest spliced junction | 128-154 (MEL); re-analysis of nano-COP: 244 (BL1184), 310 (K562), 335 (S2) | nt | Mouse MEL; human; fly | PacBio LRS of nascent RNA (chromatin) | Reimer et al. 2021 Mol Cell, doi:10.1016/j.molcel.2020.12.018 |
| 19 | Time from 3'SS synthesis to splicing implied by #18 | 1.4-17 | s | Mouse MEL | derived using 0.5-6 kb/min elongation | Reimer 2021 (**derived, not measured**) |
| 20 | Fraction of introns spliced in nascent RNA | average 88% of introns spliced; 68-74% of long reads fully spliced | fraction | Mouse MEL | LRS | Reimer 2021 |
| 21 | Fraction co-transcriptional (literature range) | 75-87% | fraction | yeast, fly, mouse, human | review of multiple methods | Neugebauer 2019 CSH Perspect Biol, doi:10.1101/cshperspect.a032227 (as cited by Reimer 2021) |
| 22 | Splicing vs distance transcribed past the 3'SS | human: <20% of introns spliced by 2 kb; most not spliced until >4 kb. Fly: ~25% within 1 kb, >50% within 2 kb. ~5% of reads spliced within 100 nt of the 3'SS | fraction vs nt | Human K562, BL1184; fly S2 | nano-COP (direct RNA nanopore of nascent RNA) | Drexler et al. 2020 Mol Cell, doi:10.1016/j.molcel.2019.11.017 |
| 23 | Splicing order of neighbouring introns | downstream intron first 54% (K562); upstream first 65% (S2) | fraction | Human K562; fly S2 | nano-COP | Drexler 2020 |
| 24 | Co-transcriptional splicing index in chromatin RNA | median coSI 0.75 | fraction | Human (ENCODE cell lines) | subcellular fractionation RNA-seq | Tilgner et al. 2012 Genome Res, doi:10.1101/gr.134445.111 |
| 25 | Median splicing index in nascent RNA | 0.59 (*S. pombe*) vs 0.74 (*S. cerevisiae*) | fraction | yeasts | nascent RNA-seq / LRS | Herzel et al. 2018 Genome Res, doi:10.1101/gr.232025.117 |
| 26 | Pol II elongation rates for WT and mutant Pol II | WT ~1.7; slow R749H ~0.5; fast E1126G ~1.9 | kb/min | Human HEK293 (alpha-amanitin-resistant Pol II) | — | Fong et al. 2014 Genes Dev, doi:10.1101/gad.252106.114 |
| 27 | Detained intron half-life | can be > 1 h; transcripts stay nuclear and are not NMD targets | h | Mouse/human ES cells, mouse liver | RNA-seq + kinetic analysis | Boutz et al. 2015 Genes Dev, doi:10.1101/gad.247361.114 |
| 28 | Terminal intron splicing relative to release | stochastic; most pre-mRNAs spliced *after* release (beta-globin reporter); U2AF1 S34F moves all splicing post-release | qualitative | Human cells | dual-colour live single-molecule imaging | Coulon et al. 2014 eLife, doi:10.7554/eLife.03939 |
| 29 | Elongation rates and intron half-lives quoted as background | 1-6 kb/min; intron half-lives ~30 s to >10 min | — | Human | SKaTER-seq (preprint) | Casill et al. 2021 bioRxiv, doi:10.1101/2021.01.28.428713 (**preprint, not peer reviewed**) |

**How to read the disagreement (rows 16-23).** Reimer 2021 reports a median Pol II-to-junction distance of about 142 nt
among spliced molecules. Drexler 2020 reports how the *fraction of molecules spliced* grows with distance transcribed.
These measure different things: (i) the distance distribution conditional on being spliced, (ii) the cumulative spliced
fraction. Reads were also selected differently (PacBio vs direct RNA; read-length limits favour short introns). When
Reimer re-analysed nano-COP data with their own metric they got 244-335 nt, so part of the gap comes from the metric.
Both results fit a **mixture**: a small fast fraction spliced within about 100-300 nt, plus a large slow fraction that
takes minutes. This matches the minute-scale half-lives from metabolic labelling (rows 1-13). This is my interpretation,
and it is listed in `agents/03_splicing_kinetics/unresolved_questions.md`.

---

## 2. Public datasets with per-intron kinetic information

Grades: **A** = per-intron rate or half-life is published and usable directly; **B** = per-intron time course or efficiency
from which a rate can be fitted; **C** = raw reads only, or not kinetic but useful for validation.

| Accession | Organism / cell | Assay | What is per-intron | Format / where | Grade | Use |
|---|---|---|---|---|---|---|
| GSE129635 (Wachutka 2019) | Human K562, hg38, GENCODE v24 | TT-seq + RNA-seq at 2, 5, 10, 15, 20, 30, 60 min 4sU | Donor-, acceptor- and junction-bond synthesis rate and half-life; splicing yield | Per-site table in **eLife Supplementary file 2**. Per-gene medians in Suppl. file 3. Per-nucleotide effects in Suppl. file 4. GEO holds only `GSE129635_TCount.tsv.gz` plus raw reads | **A** | Main human rate prior and validation target. The acceptor-bond half-life maps directly onto a "hazard starts at 3'SS synthesis" model |
| GSE93763 (Pai 2017) | *D. melanogaster* S2, dm3 | 4sU-seq 5/10/20 min, 3 replicates | Intron half-life with CI and goodness of fit for 25,576 introns | eLife Supplementary file 1 ("Summary of introns analyzed"); GEO has BigWigs | **A** (exact columns **[unverified]**) | Fly prior; cross-species test |
| GSE84722 (Mukherjee 2017) | Human HEK293, GENCODE v19 | 4sU 0, 7.5, 15, 30, 45, 60 min, triplicates | `ST2`: per-intron psi/theta at each labelling time, plus 5'SS/3'SS/BP/PPT scores, lengths, ESE/ESS counts. `ST3`: gene-level synthesis/processing/degradation | GEO supplementary TXT (headers checked 2026-10-16) | **B** (rates can be fitted from theta(t)) | Second human cell line for replicating priors |
| GSE56977 (Rabani 2014) | Mouse bone-marrow DCs (+ zebrafish) | 4sU 10 min pulse every 15 min over 3 h of LPS | Junction-level processing rates (DRiLL) | GEO TXT (contents **[unverified]**) | **B** | Non-steady-state, so useful as a stress test |
| GSE83561 (Louloupi 2018) | Human HEK293T | BrU 15 min pulse-chase, m6A-IP | Splicing efficiency over time, with m6A | GEO BigWig | **B/C** | Modifier factor (m6A); not core |
| GSE31653 (Windhager 2012) | Human (cell line per paper **[unverified]**) | Progressive 4sU tagging (ultrashort) | Intron processing at nt resolution | GEO | **B/C** | Short-time-scale check |
| GSE148433 (Caizzi 2021) | Human K562 | TT-seq ± pladienolide B, 10 min 4sU | Perturbation (U2 inhibition) | GEO BigWig/GTF | **C** | Feedback of splicing on elongation |
| GSE123191 (Drexler 2020) | Human K562, BL1184; fly S2; GRCh38 / dm6 | nano-COP direct RNA nanopore of nascent RNA ± PlaB | Spliced/unspliced status vs Pol II 3'-end position, per read | GEO RAW tar + processed TXT | **B** (distance distributions need re-analysis) | Validation of "distance at splicing" and of splicing order |
| GSE144205 (Reimer 2021) | Mouse MEL, ± differentiation | PacBio LRS of nascent RNA + PRO-seq | `coSE_values_per_intron` (spliced vs unspliced counts per intron), `NIC_and_SSscore_per_intron` | GEO TXT (header checked) | **B** | Co-transcriptional efficiency per intron; distance validation |
| GSE70908 (Oesterreich 2016) | *S. cerevisiae*, *S. pombe* | SMIT, LRS | Splicing vs Pol II position at nt resolution, 87 genes | GEO BED/SAM | **B** | Minimum "exit distance" parameter |
| GSE104681 (Herzel 2018) | *S. pombe* | Nascent LRS + RNA-seq | Per-intron splicing index | GEO BED | **C** | — |
| GSE232455 (Choquet 2023) | Human K562 (+ other cells per paper) | Nanopore of chromatin RNA, ASO, DMS-MaPseq | Per-molecule splicing-order intermediates | GEO TSV/TXT | **B/C** | Splicing order; splicing changes structure (IFRD2) |
| GSE208225, GSE230029, GSE231290, GSE230018, GSE264556 (Ietswaart 2024) | Human, mouse | Subcellular TimeLapse-seq | Chromatin release, export, nuclear decay rates (gene level) | GEO | **C** | Post-transcriptional fate of retained introns |
| GSE57231 (Boutz 2015) | Mouse | RNA-seq ± Clk inhibitor | Detained intron calls | GEO | **C** | Defines the "not spliced quickly" class |
| GSE178182, GSE178181, GSE178180, GSE134394, GSE134393, GSE134392, GSE134377 (Wan 2021) | Human | Live imaging, U2AF footprinting, LRS, lariat-seq | Recursive / stochastic splice-site use | GEO | **C** | Alternative intron-removal pathways |

**Datasets that pair structure with splicing (for testing structure-splicing claims):**

| Accession | Cell | Content | Grade |
|---|---|---|---|
| GSE149018 (Saldi 2021) | HEK293, WT vs slow (R749H) Pol II | Pol II-associated nascent RNA: RNase I/V1 footprints (tNET-RNase-seq) and in vivo DMS. Co-transcriptional SE per intron (Suppl. Table S2). Uses tNET-seq GSE97827 (Fong et al. 2017, as cited by Saldi; not independently verified) and mRNA-seq GSE63375 | **A** for structure plus co-transcriptional SE in one cell system |
| GSE288523, GSE288524 (Shenasa 2025, CAR-SPLASH) | Human cells with WT and slow Pol II | Psoralen-crosslinked RNA duplexes in chromatin-associated RNA (>3,000 intramolecular, >400 near splice sites); ASO perturbations | **A** for long-range pairs |
| GSE117840 (Sun 2019) | HEK293, mouse ES | icSHAPE of chromatin, nucleoplasm and cytoplasm RNA, including introns | **B** (structure only; different cell line from the K562 rates) |
| SRP291653 (Yu 2023, eSPET-seq) | *S. cerevisiae* | Nascent RNA structure tied to Pol II position | **B** (yeast; only a few introns) |
| GSE153303 (Kalmykova 2021) | A549, alpha-amanitin/DRB Pol II slowdown | RNA-seq response, used with conserved long-range pairs (PCCRs) | **B** |
| GSE63375 (Fong 2014) | HEK293 slow/fast Pol II | mRNA-seq and AS changes | **B** |
| Kumar et al. 2022 eLife (no GEO linked via PubMed) | Endogenous MAPT pre-mRNA probing | 47 known + 6 new mutations with exon 10 inclusion | **A** for one locus (small n) |

---

## 3. Evidence that structure affects splicing, and that splicing changes structure

**Locus-level (causal, from mutation or ASO experiments):**
- *Dscam* exon 6 mutually exclusive splicing is directed by competing intronic RNA secondary structures (docking
  site and selector pairing). Graveley 2005 Cell, doi:10.1016/j.cell.2005.07.028.
- SMN2 exon 7: ISS-N1, immediately downstream of the intron 7 5'SS, represses inclusion; an ASO against it restores
  inclusion (Singh et al. 2006 MCB, doi:10.1128/MCB.26.4.1333-1346.2006). A long-distance intronic interaction (ISTL1)
  is another target (Singh et al. 2013 NAR, doi:10.1093/nar/gkt609).
- MAPT exon 10: a stem-loop at the exon 10 / intron 10 5'SS is destabilised by FTDP-17 mutations
  (Varani et al. 1999 PNAS, doi:10.1073/pnas.96.14.8229). Stabilising it alters splicing (Donahue et al. 2006 JBC,
  doi:10.1074/jbc.C600143200). Endogenous probing plus ensembles predicts 47+6 variant effects (90% accuracy with a
  beta-regression combining structure, splice-site strength and SREs; Kumar et al. 2022 eLife, doi:10.7554/eLife.73888).
- Artificial hairpins that sequester splice signals inhibit yeast splicing (Goguel, Wang & Rosbash 1993 MCB,
  doi:10.1128/MCB.13.11.6841-6848.1993). Exonic stem-loops just upstream of the 5'SS regulate mammalian splicing
  (Saha et al. 2020 NAR, doi:10.1093/nar/gkaa358). Bridging AC/GT repeat structures can replace U2AF2
  (Lin et al. 2016 Genome Res, doi:10.1101/gr.181008.114).
- Folding limited to a window behind Pol II affects splice-site choice (Eperon et al. 1988 Cell,
  doi:10.1016/0092-8674(88)90202-4). This is the classic statement of the co-transcriptional folding window.

**Genome-wide (mostly correlative):**
- **Saldi et al. 2021** (doi:10.1016/j.molcel.2021.01.040). Introns that are well spliced co-transcriptionally (SE >= 0.8)
  are *more* structured along their length than poorly spliced ones (SE <= 0.2), with similar GC content (42% vs 45%).
  They also show steeper structural transitions at the 5' and 3' splice sites. The size of the 3'SS structural step
  correlates with MaxEnt 3'SS strength, and more strongly for long introns. Slow Pol II remodels nascent structure,
  and introns that become more structured at the 3'SS are excised more efficiently. **Implication: a naive "pairing at
  the splice site slows splicing" rule is not supported genome-wide. The relevant feature may be contrast or
  accessibility at the site, set against a structured intron body.**
- **Shenasa et al. 2025 PNAS (CAR-SPLASH)** (doi:10.1073/pnas.2504034122). More than 400 nascent duplexes lie near
  splice sites. ASO disruption changed AS of NISCH exon 18, GAK exon 7 and MEGF8 exon 14 in an elongation-rate-
  dependent way ("RNA kinetic switches").
- **Kalmykova et al. 2021 Nat Commun** (doi:10.1038/s41467-021-22549-7). Conserved complementary regions (PCCRs)
  are mostly intronic. They suppress intervening exons, obstruct cryptic splice sites, show lower icSHAPE accessibility,
  and change splicing distinctively after Pol II slowdown. Earlier: Pervouchine et al. 2012 RNA, doi:10.1261/rna.029249.111.
- **Sun et al. 2019 NSMB** (doi:10.1038/s41594-019-0200-7). In chromatin-associated RNA, introns are more folded than
  exons (Gini 0.7 vs 0.5; HEK293 / mES).
- **Wachutka 2019.** Sequence near splice sites explains only ~20% of half-life variance, and **pre-mRNA secondary
  structure was not tested** there. This is a gap our model can address directly.

**Splicing (or splicing order) changes structure:**
- **Choquet et al. 2023 NSMB** (doi:10.1038/s41594-023-01035-2). Splicing order is largely predetermined. In IFRD2,
  removing an upstream region (as happens with exon-skipped or deleted contexts) changed DMS reactivity in intron 9 and
  reduced accessibility at a predicted branch-point adenosine. This links upstream processing to downstream
  splice-site structure (in vitro DMS on in vitro transcribed RNA).
- Indirect evidence: the structure of mature mRNA differs from nascent or chromatin RNA (Sun 2019; Yu 2023
  doi:10.1038/s41467-023-41550-w reports the similarities and differences in yeast).

**Kinetic coupling (Pol II speed):**
- Slow Pol II changes alternative splicing in vivo (de la Mata et al. 2003 Mol Cell, doi:10.1016/j.molcel.2003.08.001, PMID 14536091). Splicing efficiency is best at an optimal elongation rate;
  both slow and fast mutants alter AS (Fong 2014). Slow elongation can also favour *skipping* by recruiting a negative
  factor (CFTR exon 9, ETR-3; Dujardin et al. 2014 Mol Cell, doi:10.1016/j.molcel.2014.03.044). The direction of the
  effect is exon-specific.
- Feedback: U2 snRNP inhibition lengthens promoter-proximal pausing and slows early elongation
  (Caizzi et al. 2021 Mol Cell, doi:10.1016/j.molcel.2021.02.016). Splicing and elongation are not independent.

---

## 4. Recommended model representation

**Default (v1): per-intron delayed first-order hazard.**

For each annotated intron *i* with 5'SS at *a_i* and 3'SS at *b_i* on the nascent transcript:

1. **Eligibility.** The splicing hazard is 0 until the Pol II active site has passed *b_i* + *d_exit*. Default
   *d_exit* = 26 nt (SMIT onset in yeast, Oesterreich 2016; the 3'SS must leave the Pol II exit channel). Run sensitivity
   at 26 / 150 / 300 nt (the mammalian Reimer median ~142 nt, nano-COP re-analysis 244-335 nt).
2. **Hazard.** After eligibility, *k_i* = ln2 / *t½_i*. Splicing is a single irreversible state change U → S (intron
   removed, exons ligated, the sequence used for folding is updated).
   - If a measured acceptor-bond half-life exists for that intron (Wachutka Suppl. file 2; K562, hg38), use it and
     carry its uncertainty. The acceptor-bond half-life is measured from 3'SS synthesis, so it matches step 1.
     **Do not** use the donor-bond half-life as *t½_i*, because it already includes intron transcription time and would
     double-count elongation.
   - Otherwise draw from a prior: log-normal with median 4-7 min for human mRNA introns (Wachutka medians 4 min acceptor,
     long introns; 7.2 min junction) and log-scale SD covering about 2 orders of magnitude (the observed dynamic range).
     Use median ~2 min for fly (Pai 2017). Optional covariates (splice-site scores, intron length, U12 vs U2 class,
     first intron) can shift the median. Expect them to explain only ~20% of variance.
   - All imputed values are flagged `imputed` in outputs (DIRECTIVE section 4).
3. **Non-productive fate.** For annotated retained or detained introns, or introns with low Wachutka splicing yield,
   add a competing outcome: either "not spliced in the simulated window" or an extra hazard to nuclear decay. Do not
   force every intron to splice (DIRECTIVE section 5).
4. **Independence and order.** Treat introns as independent hazards by default (human order is close to random at the
   pair level: 54% downstream-first in K562). Allow an optional dependency matrix later (Choquet 2023), but only if a
   held-out test supports it.
5. **Optional fast fraction (sensitivity scenario, not default).** A two-component mixture: fraction *f* spliced
   within seconds of eligibility (Reimer 2021), and the rest with the slow *k_i*. Fit or bound *f* using GSE144205 and
   GSE123191. Report how predicted structure trajectories change with *f*.
6. **Elongation.** Take the Pol II position *x(t)* from Agent 02's transcription model (typical 0.5-4 kb/min). Fong 2014
   gives HEK293 WT ~1.7 vs slow ~0.5 kb/min, which is the natural "slow Pol II" scenario. The step 1 delay converts
   to time through *x(t)*, so slower Pol II delays eligibility of distant splice sites.
7. **Structure coupling (experimental module, off by default).** *k_i* is multiplied by g(A_i), where A_i is the
   predicted accessibility (unpaired probability) of the 5'SS, branch-point region and 3'SS in the co-transcriptional
   ensemble at eligibility time. g is fitted on training genes only and must win against g ≡ 1 in a held-out ablation.
   Given Saldi 2021, consider "structural contrast at the splice site" features as well as raw accessibility. Do not
   assume the sign.
8. **After splicing.** Replace the U-state sequence with the ligated sequence and let the folding engine (Agent 04)
   refold the local window around the new junction. The ensembles before and after are reported separately and
   labelled `simulated`.

Uncertainty: propagate *t½_i* intervals (Wachutka / Pai CIs or prior spread) and *d_exit* by Monte Carlo. Report
the fraction of trajectories in which each intron is spliced at each time, not a single deterministic time.

---

## 5. Testable predictions and the data to test them

| ID | Prediction | Data | Controls / caveats |
|---|---|---|---|
| T1 | Higher predicted nascent accessibility at the 5'SS/BP/3'SS (at the time of 3'SS emergence) goes with shorter acceptor-bond half-life | Wachutka Suppl. file 2 (K562) + sequence; external structure check from GSE117840 (HEK293, a different cell type) | Control for MaxEnt scores, intron length, GC, first-intron status, expression. Group splits by gene. Sequence alone gives ~20% R² (the baseline to beat) |
| T2 | Co-transcriptional (window-limited) structure features predict SE better than full-intron equilibrium MFE | Saldi GSE149018 SE (Suppl. S2) and DMS / RNase footprints; Reimer GSE144205 coSE per intron | Saldi already published the correlation of measured structure with SE, so our test must use *predicted* structure. Disclose that the dataset informed the hypothesis |
| T3 | Slow Pol II changes predicted splice-site structure most at introns whose SE or AS changes | GSE149018 (WT vs R749H DMS), GSE63375 (AS), GSE153303 (A549 slowdown), CAR-SPLASH GSE288523/4 | Direction is exon-specific (Dujardin 2014; Fong 2014). Score the sign of the change, not just its magnitude |
| T4 | Model with structure ranks MAPT exon 10 variant effects better than sequence alone | Kumar 2022 (47+6 variants); Varani 1999 / Donahue 2006 stem-loop | One locus, small n; this is a perturbation test, not a benchmark |
| T5 | ASO-disrupted kinetic switches (NISCH ex18, GAK ex7, MEGF8 ex14; SMN2 ISS-N1 / ISTL1; Dscam) move in the predicted direction when the duplex is computationally forbidden | Shenasa 2025, Singh 2006/2013, Graveley 2005 | Qualitative (direction only) |
| T6 | Removing upstream sequence (splicing or deletion) changes predicted branch-point accessibility in IFRD2 intron 9 in the direction seen by DMS | Choquet 2023 (GSE232455 + paper figures) | In vitro DMS on short constructs |
| T7 | A delayed-hazard model with *d_exit* tuned per organism reproduces the nascent-RNA distance-to-splicing distributions | GSE70908 (yeast), GSE123191 (human/fly), GSE144205 (mouse) | Read-length bias toward short introns; the metric definitions differ (see section 1) |

Negative-result rule: if T1-T3 show no gain over sequence-only covariates under gene-grouped CV, report that the
structure module adds nothing for kinetic prediction, and keep it off by default.

---

## 6. Limitations of this review
- Search window: one session on 2026-10-16. Literature from 2022-2026 is only sampled (Merens et al. 2024 Trends Cell
  Biol review, doi:10.1016/j.tcb.2024.03.007, was found but not read: no open full text).
- Supplementary-table columns for Pai 2017 and Rabani 2014 were not downloaded and checked. Wachutka Suppl. file 2 is
  described from its legend only.
- No numeric values were taken from paywalled full texts. Mukherjee 2017's median comes second-hand (as quoted by
  Wachutka 2019).
- The SKaTER-seq results are from a preprint only.
