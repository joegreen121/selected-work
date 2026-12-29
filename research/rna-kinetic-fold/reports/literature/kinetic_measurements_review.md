# Pol II elongation kinetics: measured values and a recommended nucleotide-emergence model

Author: Agent 02 (transcription kinetics). Date: 2026-10-16. Status: first version. Not yet reviewed by agents 09 or 10.
Scope: quantitative inputs for modelling **when each nucleotide of a nascent eukaryotic pre-mRNA becomes
available for folding**. All citations below were retrieved and checked on 2026-10-16 through the Europe PMC REST API
(abstract plus open-access full text), NCBI E-utilities (PMC full text, GEO esummary) and the GEO FTP file listings.
Numbers are quoted from the source text unless they are marked **[derived here]**. Derived numbers come from
`agents/02_transcription_kinetics/fit_rate_distributions.py`, with output in `agents/02_transcription_kinetics/rate_fit_results.txt`.

## 0. Interpretation rules applied
- **Direct rate measurement**: tracking a synchronised wave front over time after a reversible block (DRB or
  flavopiridol release, or a signal induction), read out by GRO-seq, Bru-seq, 4sU-seq, TT-seq or qRT-PCR. Live-cell
  measurement of the delay between two reporter cassettes (MS2/PP7) also counts. Even these give an **average effective
  rate over kilobases**, which already includes pausing. They cannot resolve rates at single-nucleotide scale.
- **Proxies, not rates**: NET-seq, mNET-seq, PRO-seq and ChIP occupancy. At steady state, density is proportional to
  initiation frequency divided by local velocity. Gressel 2017 states that "the mNET-seq signal ... is the ratio of the
  initiation frequency I over the elongation velocity v". A peak is a residence-time maximum, not a measured dwell
  time. The intronic read-coverage slope in RNA-seq (Debès 2023) is a further proxy. It depends on splicing and
  degradation kinetics as well as on speed.
- **Wave methods truncate the distribution.** A wave front can only be measured inside the observation window (gene
  length, time points and confidence filters). The reported gene-level distributions are therefore bounded and skewed
  (section 3).
- In vitro single-molecule values (yeast Pol II, optical tweezers) give mechanism and pause statistics. They are not
  in-cell rates.

## 1. Summary table of measured values

Abbreviations: M = direct measurement; P = proxy or occupancy; I = inferred from a model or regression; S = secondary
(the value is quoted from a citing paper, not checked in the primary source).

### 1a. Average elongation rates (wild type)
| Value | Units | Organism / cell | Method | Uncertainty / spread reported | Class | Citation |
|---|---|---|---|---|---|---|
| ~3.5 typical; range 2–6; gene median **3.72** [derived here, n=1577] | kb/min | Human HeLa | 4sUDRB-seq (4 and 8 min after DRB release) | genes kept only if CI better than ±0.5 kb/min; [derived] SD 1.01, 5–95% 1.86–4.97 | M | Fuchs 2014 Genome Biol, DOI 10.1186/gb-2014-15-5-r69, PMID 24887486 |
| median ~1.5 overall; 1.25 (HF1, CS-B, K562) to 1.75 (TM, MCF-7) | kb/min | Human, 5 lines | BruDRB-seq (10 min after release, 3-state HMM) | violin/IQR in paper; [derived] per-line SD 0.30–0.42 | M | Veloso 2014 Genome Res, DOI 10.1101/gr.171405.113, PMID 24714810 |
| median 2.1; middle 90% of genes 0.37–3.57 (n=140) | kb/min | Human MCF-7, estradiol 10/25/40 min | GRO-seq wave front after induction, HMM plus regression | range as given | M | Danko 2013 Mol Cell, DOI 10.1016/j.molcel.2013.02.015, PMID 23523369 |
| median 2.80 (n=26) | kb/min | Human AC16, TNFα 10/30 min | GRO-seq wave front | ~50% faster than MCF-7, p=1e-4 | M | Danko 2013 (as above) |
| early (5–12.5 min) 0.5; mid (12.5–25) 1.8; late (25–50) 2.4; overall 0.5–4 at ~1000 genes | kb/min | Mouse ES (V6.5) | GRO-seq after flavopiridol (FP) or triptolide | SD 0.43, 0.69, 0.79 | M | Jonkers 2014 eLife, DOI 10.7554/eLife.02407, PMID 24843027 |
| mean 2.7, median 2.4 (gene-wise); robust average 2.3 | kbp/min | Human Raji B (CDK9as) | TT-seq after CDK9 inhibition (response window) | histogram in paper | M | Gressel 2017 eLife, DOI 10.7554/eLife.29736, PMID 28994650 |
| genome-wide average 2.45 (WT) | kb/min | Mouse ES | 4sU-DRB-seq (0/5/15/30 min) | per-gene table EV1 | M | Maslon 2019 EMBO J, DOI 10.15252/embj.2018101244, PMID 30988016 |
| median ~2–3 | kb/min | Human HEK293 | DRB release + Bru-seq / Pol II ChIP-seq | Fig 3C | M | Sheridan 2019 Mol Cell, DOI 10.1016/j.molcel.2018.10.031, PMID 30503775 |
| median 3.13 (WT, 25–40 min interval) | kb/min | Human HEK293 | DRB/GRO-seq | p-values given | M | Saponaro 2014 Cell, DOI 10.1016/j.cell.2014.03.048, PMID 24836610 |
| ~1.7 average (α-amanitin-resistant WT) | kb/min | Human HEK293 | DRB release + GRO-seq (10, 20 min) | Fig 1D | M | Fong 2014 Genes Dev, DOI 10.1101/gad.252106.114, PMID 25452276 |
| ~3.8 (similar over introns and exon-rich regions); Utrophin ~3.7 | kb/min | Human (long genes) | DRB release + qRT-PCR | n/a | M | Singh & Padgett 2009 NSMB, DOI 10.1038/nsmb.1666, PMID 19820712 |
| 2.60 ± 0.16 | kb/min | Human U2-OS β-globin reporter | Live-cell dual-colour MS2/PP7 cross-correlation | fit error | M | Coulon 2014 eLife, DOI 10.7554/eLife.03939, PMID 25271374 |
| 1.8 ± 0.5 and 2.1 ± 0.4 (two genes); ~3 (RAB7A intron) | kb/min | Human HBEC3-kt, endogenous MS2-tagged genes | Live-cell imaging | ± as given | M | Wan 2021 Cell, DOI 10.1016/j.cell.2021.04.012, PMID 33979654 |
| 4.1 (convoys of ~19 Pol II, spacing 4.1 s) | kb/min | Human HeLa, HIV-1 reporter | Live-cell single-molecule imaging + model | model fit | M/I | Tantale 2016 Nat Commun, DOI 10.1038/ncomms12248, PMID 27461529 |
| 4.3 | kb/min | Human cell line, locus-specific reporter (cell line not checked) | FRAP/photoactivation + kinetic model | model | M/I | Darzacq 2007 NSMB, DOI 10.1038/nsmb1280, PMID 17676063 |
| ~1.9 | kb/min | Human HIV-1 reporter | FRAP + model | model | M/I | Boireau 2007 JCB, DOI 10.1083/jcb.200706018, PMID 17954611 |
| >50 (outlier; excluded from defaults) | kb/min | Human HIV-1 vector | FRAP | — | I | Maiuri 2011 EMBO Rep, DOI 10.1038/embor.2011.196, PMID 22015688 |
| 2.4–3.0 | kb/min | Drosophila embryo | Live MS2/PP7 5′/3′ delay | range | M | Fukaya 2017 Curr Biol, DOI 10.1016/j.cub.2017.03.069, PMID 28457866 |
| 25 ± 2 (cell-to-cell range 14–61) | nt/s | S. cerevisiae MDN1 (14.7 kb) | Live two-colour MS2/PP7, 42 cells | ± as given | M | Hocine 2013 Nat Methods, DOI 10.1038/nmeth.2305, PMID 23263691 |
| varies threefold over the cell cycle | — | S. cerevisiae MDN1 | Live fluctuation analysis | — | M | Larson 2011 Science, DOI 10.1126/science.1202142, PMID 21512033 |
| 33 nt/s (~2 kb/min) | nt/s | S. cerevisiae | (ChIP time course) | — | S (quoted in Oesterreich 2016) | Mason & Struhl 2005 Mol Cell, DOI 10.1016/j.molcel.2005.02.017, PMID 15780939 |
| relative speed increases with age (5 species) | relative | worm, fly, mouse, rat, human | intronic RNA-seq slope | — | P | Debès 2023 Nature, DOI 10.1038/s41586-023-05922-y, PMID 37046086 |

**[derived here]** Taking one representative central value per in-cell study in table 1a (16 studies, Maiuri excluded),
the geometric mean is **2.54 kb/min** and the SD of ln(rate) between studies is **0.32**. The study values range from 1.5 to 4.3 kb/min.
The spread between methods and labs is as large as the spread between genes within a study (section 3).

### 1b. Intragenic (positional) variation
| Finding | Value | System | Class | Citation |
|---|---|---|---|---|
| Acceleration along the gene | model: starts at 5 bp/s (0.3 kb/min) and reaches 40 bp/s (2.4 kb/min) by ~60 kb | mESC, GRO-seq FP | M/I | Jonkers 2014 |
| Slowest near the promoter, rate rises over the first ~15 kb | qualitative + Fig | MCF-7, GRO-seq | M | Danko 2013 |
| Early versus late intervals | 25–40 min interval rate higher than early time points | HEK293 | M | Saponaro 2014 |
| Exon-associated delay | **+37, 31, 23 s per added exon** (early, mid, late regions; linear regression of rate on exon density) | mESC | I | Jonkers 2014 |
| Exon density, CpG content and methylation (−), H3K79me2 (+) | together explain ~30% of between-gene variance | mESC | I | Jonkers 2014 |
| Negative correlates: exon density, GC content, LTRs, gene-body DNA methylation. Positive: gene length, low-complexity sequence, H3K79me2, H4K20me1 | correlations | 5 human lines | I | Veloso 2014 |
| Velocity correlates + with nucleosome density and − with DNA–RNA hybrid stability, CpG density, topoisomerase occupancy | Spearman down to −0.45 | Raji | I | Gressel 2017 |
| Same rate over introns and exon-rich regions (long genes) | ~3.8 kb/min | human | M | Singh & Padgett 2009 |
| No 3′ splice-site pause needed to fit the imaging data | — | U2-OS reporter | M/I | Coulon 2014 |

Exon-associated slowing is supported by GRO-seq regression and by NET-seq peaks. Two measurements fail to show it:
direct qRT-PCR on long genes and live-cell imaging of one reporter. Section 4 therefore treats it as an optional
scenario rather than fixed truth.

### 1c. Pausing and backtracking
| Quantity | Value | System | Method | Class | Citation |
|---|---|---|---|---|---|
| Promoter-proximal pause location | +20 to 100 nt downstream of the TSS (review statement) | metazoa | — | S | Jonkers 2014 introduction |
| Paused Pol II half-life | mean 6.9 min (~3200 genes) | mESC | GRO-seq after triptolide chase | M (pause-region decay; includes release and termination) | Jonkers 2014 |
| Pause duration *d* (200-bp window) | "in the range of minutes", strongly gene-variable | Raji | TT-seq + mNET-seq model | I | Gressel 2017 |
| Promoter-paused Pol II residence | 42 s (23% of Pol II); initiating 2.4 s; elongating ~23 min on chromatin | human (GFP-RPB1 knock-in) | live-cell FRAP + model | M/I | Steurer 2018 PNAS, DOI 10.1073/pnas.1717920115, PMID 29632207 |
| High turnover at paused promoters (premature termination) | qualitative | Drosophila | single-molecule footprinting | M | Krebs 2017 Mol Cell, DOI 10.1016/j.molcel.2017.06.027, PMID 28735898 |
| Gene-body pauses (high-confidence, nested NET-seq) | most genes have one pause every 3,000–30,000 nt (extremes 146 and 131,994 nt); 31% exonic / 69% intronic; **25% of peaks within ±40 nt of splice sites** | HEK293T, HeLa S3 | nested NET-seq + pause-detection algorithm | P (detects strong pauses only) | Gajos 2021 NAR, DOI 10.1093/nar/gkab208, PMID 33788942 |
| Exon boundary pauses | sharp density increases at the 5′ and 3′ ends of constitutive exons; broad peak ~17 nt before the exon 3′ end | HeLa | NET-seq | P | Mayer 2015 Cell, DOI 10.1016/j.cell.2015.03.010, PMID 25910208 |
| Pol II accumulation at efficiently used intron–exon junctions and over 3′ poly(A) sites | qualitative | Drosophila | PRO-seq | P | Kwak 2013 Science, DOI 10.1126/science.1229386, PMID 23430654 |
| Terminal-exon pausing in yeast intron-containing genes | qualitative | S. cerevisiae | tiling arrays of nascent RNA | P | Carrillo Oesterreich 2010 Mol Cell, DOI 10.1016/j.molcel.2010.11.004, PMID 21095587 |
| Nucleosome-associated pause peaks (first four nucleosomes); pervasive pausing and backtracking | qualitative | S. cerevisiae | NET-seq | P | Churchman & Weissman 2011 Nature, DOI 10.1038/nature09652, PMID 21248844 |
| In vitro pause-free velocity | Vmax 25 ± 3 nt/s, K_M 39 ± 12 µM NTP; 24.7 ± 1.8 nt/s at 1 mM NTP | yeast Pol II, optical tweezers | single-molecule | M (in vitro) | Dangkulwanich 2013 eLife, DOI 10.7554/eLife.00971, PMID 24066225 |
| In vitro pause density (pauses of 1–120 s) | 0.0156 ± 0.0031 per bp at 1 mM NTP; 0.072 per bp at 35 µM | same | same | M (in vitro) | Dangkulwanich 2013 |
| Pause duration distribution | backtrack first-passage density ψ(t) with t^(−3/2) tail; k0 = 1.3 ± 0.3 s⁻¹ | same | fit | M/I | Dangkulwanich 2013; Galburt 2007 Nature, DOI 10.1038/nature05701, PMID 17361130; Depken 2009 Biophys J, DOI 10.1016/j.bpj.2008.12.3918, PMID 19289045 |
| Nucleosome effect | raises pause density, slows pause recovery, cuts pause-free velocity by 14% (WT) | yeast Pol II in vitro | optical tweezers | M (in vitro) | Hodges 2009 Science, DOI 10.1126/science.1172926, PMID 19644123; Dangkulwanich 2013 |
| Nascent RNA structure suppresses backtrack pauses | pauses shorter and rarer on GC-rich templates; the effect disappears with RNase | yeast Pol II in vitro | optical tweezers | M (in vitro) | Zamft 2012 PNAS, DOI 10.1073/pnas.1205063109, PMID 22615360 |
| Backtrack rescue (TFIIS) is needed for normal speed | TFIIS-DN cuts the median rate from ~2–3 to ~1–1.5 kb/min; backtracking is most frequent within 2 kb of the TSS | HEK293 | DRB/Bru-seq | M | Sheridan 2019 |
| 3′-end dwell before release | 116 ± 6 s (Coulon); 103 s 3′ processing/release (Tantale); 63 s 3′ processing/release (Boireau) | reporters | imaging | M/I | as cited |

### 1d. Slow and fast Pol II mutants and perturbations
| Variant | Effect on average rate | System | Citation |
|---|---|---|---|
| RPB1 R749H (C4) | ~1.7 → **~0.5 kb/min** | HEK293, α-amanitin-resistant, DRB/GRO-seq | Fong 2014 |
| RPB1 H1108Y | slower than R749H | HEK293 | Fong 2014 |
| RPB1 E1126G | ~1.7 → **~1.9 kb/min** (small, significant) | HEK293 | Fong 2014 |
| R749H knock-in (slow/slow) | genome-wide 2.45 → **1.78 kb/min**; Itpr1 3.3 → 1.5, Utrophin 5.6 → 1.0, Ern1 4.2 → 1.9 | mouse ESC, 4sU-DRB-seq | Maslon 2019 |
| C4 slow Pol II affects alternative splicing (rate not quantified in abstract) | — | human cells, Drosophila | de la Mata 2003 Mol Cell, DOI 10.1016/j.molcel.2003.08.001, PMID 14536091 |
| yeast rpb1 E1103G (trigger loop) | in vivo "2.3 times faster than wild-type" (S, quoted in Oesterreich 2016); in vitro Vmax 38 ± 5 vs 25 ± 3 nt/s | S. cerevisiae | Carrillo Oesterreich 2016 Cell, DOI 10.1016/j.cell.2016.02.045, PMID 27020755; Dangkulwanich 2013 |
| Yeast fast and slow trigger-loop/rpb1 panel | in vitro rates, inverse relation to splicing efficiency | S. cerevisiae (53 point mutants) | Braberg 2013 Cell, DOI 10.1016/j.cell.2013.07.033, PMID 23932120; Kaplan 2008 Mol Cell, DOI 10.1016/j.molcel.2008.04.023, PMID 18538653 |
| Camptothecin | 2.60 → 1.44 kb/min | U2-OS reporter | Coulon 2014 |
| RECQL5 knockdown | median 3.13 → 3.96 kb/min (+27%) | HEK293 | Saponaro 2014 |
| TFIIS-DN | about half | HEK293 | Sheridan 2019 |
| RTF1 depletion lowers velocity; SPT6 depletion impairs progression through nucleosomes | qualitative in abstract | human | Žumer 2021 Mol Cell, DOI 10.1016/j.molcel.2021.05.028, PMID 34146481 |

### 1e. Nascent-RNA exit and the hidden footprint
| Quantity | Value | System | Method | Citation |
|---|---|---|---|---|
| RNA–DNA hybrid | positions +1 to −8 (hybrid ~8–10 nt), 2 more ordered nt (−9, −10), then the exit-tunnel entrance | yeast Pol II structures (as summarised) | crystallography summary | Andrecka 2008 PNAS, DOI 10.1073/pnas.0703815105, PMID 18162559; Kettenberger 2004 Mol Cell, DOI 10.1016/j.molcel.2004.11.040, PMID 15610738 |
| 5′ end of a 17-nt RNA lies inside the exit tunnel; the 5′ end reaches the dock-domain surface at 26–29 nt and becomes flexible at 32–35 nt | — | yeast Pol II EC | smFRET triangulation | Andrecka 2008 |
| RNase-protected 3′ footprint | **17–19 nt** (18 nt typical of elongation-competent complexes); up to 27 nt in arrested (backtracked) complexes | mammalian/yeast Pol II in vitro | exhaustive RNase digestion | Gu, Wind & Reines 1996 PNAS, DOI 10.1073/pnas.93.14.6935, PMID 8692922 |
| Partial protection to ~24 nt at low RNase; cleavable as close as 3 nt under other conditions | — | mammalian Pol II | RNase footprinting | Rice, Kane & Chamberlin 1991 PNAS, DOI 10.1073/pnas.88.10.4245, PMID 1709738 |
| Bacterial reference: no cuts closer than 14–16 nt from the 3′ end | — | E. coli RNAP | RNase T1/A | Komissarova & Kashlev 1998 PNAS, DOI 10.1073/pnas.95.25.14699, PMID 9843952 |
| In-cell functional value: "15 nt of nascent RNA is protected by Pol II"; splicing becomes possible at ≥24 nt downstream of the 3′SS, onset 26–27 nt, 50% complete at 45 nt | S. cerevisiae, endogenous genes | SMIT + long-read nascent sequencing | Carrillo Oesterreich 2016 (cites structural work for the 15 nt) |
| DSIF forms an "RNA clamp" over exiting RNA; SPT6 opens it | pig Pol II + human factors | cryo-EM | Vos 2018 Nature, DOI 10.1038/s41586-018-0440-4, PMID 30135578 |

## 2. Consequences for nucleotide timing (arithmetic on the values above)
- At 2.5 kb/min (≈ 42 nt/s), one nucleotide is added about every 24 ms. Across the study range 1.5–4.3 kb/min this is
  14–40 ms per nt. A 100-nt hairpin window is therefore synthesised in about 1.4–4 s, much faster than many
  refolding barriers and slower than fast hairpin zippering. This is why the choice of rate and the pause model both
  matter.
- Mammalian in-cell averages (2–4 kb/min, i.e. 33–67 nt/s) **exceed** the in vitro pause-free speed of yeast Pol II
  (~25 nt/s). In vitro pause densities (~1 per 64 nt at 1 mM NTP) therefore cannot be carried over to cells unchanged.
- A splice site becomes accessible to the spliceosome only after about 15–27 nt more have been synthesised
  (yeast: functional threshold of 24 nt).

## 3. Gene-level rate distributions from public tables [derived here]
Script: `agents/02_transcription_kinetics/fit_rate_distributions.py`. Inputs: `data/raw/pol2_elongation_rates_geo/`,
with checksums in `state/data_manifest.csv`.

| Dataset | n | median | mean | SD | CV | 5–95% | lognormal μ, σ (ln kb/min) | KS p (lognormal) | gamma k |
|---|---|---|---|---|---|---|---|---|---|
| Fuchs 2014 HeLa | 1577 | 3.72 | 3.65 | 1.01 | 0.28 | 1.86–4.97 | 1.253, 0.305 | 2e-16 | 12.1 |
| Danko 2013 MCF-7 | 81 | 2.01 | 1.91 | 0.66 | 0.35 | 0.55–2.79 | 0.533, 0.599 | 1e-4 | 4.5 |
| Danko 2013 AC16 | 26 | 2.73 | 2.50 | 1.01 | 0.40 | 0.20–3.56 | 0.663, 1.039 | 0.004 | 2.1 |
| Veloso 2014 HF1 | 2702 | 1.35 | 1.31 | 0.31 | 0.23 | 0.78–1.73 | 0.235, 0.279 | 3e-34 | 15.1 |
| Veloso 2014 CS-B | 1932 | 1.30 | 1.28 | 0.39 | 0.31 | 0.62–1.89 | 0.182, 0.402 | 3e-22 | 8.2 |
| Veloso 2014 TM | 2469 | 1.70 | 1.66 | 0.30 | 0.18 | 1.12–2.05 | 0.487, 0.208 | 5e-32 | 26.3 |
| Veloso 2014 K562 | 2269 | 1.25 | 1.24 | 0.42 | 0.34 | 0.53–1.88 | 0.139, 0.461 | 2e-32 | 6.4 |
| Veloso 2014 MCF-7 | 2399 | 1.75 | 1.72 | 0.39 | 0.22 | 1.07–2.23 | 0.516, 0.241 | 3e-17 | 18.7 |

Findings:
1. Every gene-level distribution is **left-skewed** (median ≥ mean) and bounded above. One likely cause is the
   measurement window: Veloso measured at 10 min within a 40-kb HMM window, and Fuchs kept only genes with CI < ±0.5
   inside an 8-min window. Lognormal and gamma fits are both **rejected** by KS tests. Much of the KS rejection also
   comes from rate quantisation (Veloso: 25-bp/min steps; a KS test with large n flags any shape misfit).
   **A lognormal is not justified as the true shape. It is used below only as a convenient, deliberately wide prior.**
2. The variation between genes within a study is a ln-SD of 0.2–0.46 for the large tables (0.6–1.0 for the small
   GRO-seq sets). The variation between studies is similar (ln-SD 0.32). Cell type and method are confounded.
3. Veloso BruDRB-seq medians (1.25–1.75) are about 2× lower than Fuchs 4sUDRB-seq (3.7) in human lines, including one
   shared line type (MCF-7: Veloso 1.75 BruDRB versus Danko 2.0 GRO-seq). This method effect must be carried as
   uncertainty. It cannot be averaged away.

## 4. Recommended representation of nucleotide emergence time

Define the template position *x* (nt from the TSS). Nucleotide *i* is **available for folding** when the active site
reaches *i + L*, or when the transcript is released, whichever comes first:

```
t_avail(i) = T_release_pp + Σ_{x = x_pp}^{i+L} [ 1 / v(x) + D(x) ]      (for i + L ≤ gene end)
t_avail(i) = t_end + T_3'                                                 (for the last L nt, and for all nt once released)
```

**Components and defaults** (each tagged by evidence class):
1. **Exit-channel offset L**: default **L = 15 nt** (functional in-cell value from Carrillo Oesterreich 2016; this
   matches a hybrid of ~9 nt plus ordered/tunnel RNA). Sensitivity range **12–20 nt**, plus a 24-nt upper bound (RNase
   protection 17–19 nt per Gu 1996, ~24 nt at low RNase per Rice 1991, bacterial 14–16 nt). In backtracked or arrested
   complexes the protected RNA grows to ~27 nt (Gu 1996), so a backtrack pause should also **re-sequester** up to
   ~10 nt (optional, mechanistic). RNA just beyond the tunnel can still be contacted by the dock domain and the DSIF
   clamp (Andrecka 2008; Vos 2018). Treat this as "available but possibly constrained". It is not modelled by default.
2. **Effective gene rate v_gene** (hierarchical, Monte Carlo):
   - If a gene-specific measurement exists for the same cell type (tables in section 5), use it with its reported CI
     (for example Fuchs: ±0.5 kb/min). Also add the method uncertainty ln-SD 0.32 unless the method matches the
     scenario.
   - Otherwise: ln v_gene ~ Normal(ln 2.5 kb/min, σ²), where **σ = 0.44**. This combines between-study σ = 0.32 and
     within-study between-gene σ ≈ 0.30 in quadrature. Truncate to **[0.3, 6] kb/min**, the extremes of the measured
     wild-type values in the tables above (Maiuri's >50 kb/min excluded). This is a **prior encoding uncertainty**,
     not a fitted shape (see section 3).
   - Mutant or perturbation scenarios use multiplicative factors from section 1d: R749H ×0.3 (HEK293) to ×0.73 (mESC
     genome-wide); E1126G ×1.1; TFIIS-DN ×0.5; camptothecin ×0.55. Report these as scenarios, never as predictions for
     a specific gene.
3. **Positional profile v(x) = v_gene · a(x) · e(x)**:
   - *Acceleration a(x)* (optional, default ON for genes being folded from the TSS): ramp from ~0.3 kb/min near the
     promoter to the gene rate over roughly the first 15–60 kb (Danko: ~15 kb; Jonkers: up to 60 kb). The functional
     form is **not measured**. Use a saturating exponential, with the length scale as a sensitivity parameter (10–60 kb).
     For a typical folding window of a few hundred nt to a few kb, this means the 5′ region is transcribed several-fold
     more slowly than the gene average.
   - *Exon-associated dwell e(x)* (scenario parameter, default OFF in the baseline kinetic mode and ON in the
     "exon-pausing" scenario): an extra dwell at each exon with mean **25–35 s** (Jonkers regression, mESC, inferred),
     placed at NET-seq-supported positions (exon 5′ and 3′ boundaries; ~17 nt before the exon 3′ end; Mayer 2015).
     When v_gene comes from a wave measurement over an exon-containing region, the exon delay is already included in
     v_gene. In that case, rescale the inter-exon rate so the mean transit time is preserved and the delay is not
     counted twice.
4. **Pauses D(x)**: the default is a **two-tier stochastic pause model**.
   - *Tier 1, ubiquitous short pauses*: these are **absorbed into v_gene** and not drawn explicitly by default,
     because in-cell rates are effective rates. An optional mechanistic mode places Poisson pauses with density ρ and
     backtrack-diffusion durations (ψ(t) with k0 = 1.3 s⁻¹, t^(−3/2) tail, capped at 120 s). ρ is a sensitivity
     parameter from 1e-4 to 1.6e-2 per nt: the upper value is the in vitro value at 1 mM NTP, the lower is the order
     of the in-cell strong-pause frequency. Pause-free speed is then **rescaled** so that the mean transit time still
     matches v_gene. This preserves the measured average while adding realistic dwell-time variance (heavy tails).
   - *Tier 2, annotated long pauses* (explicit, default ON):
     (a) promoter-proximal pause at +20–100 nt, exponential dwell with mean in the range **42 s – 7 min**
         (live-cell 42 s per Steurer 2018 to GRO-seq half-life 6.9 min per Jonkers 2014; default median 2 min,
         log-uniform). This mainly matters for the first ~100 nt, which are stalled with L nt hidden.
     (b) splice-site-proximal pauses: probability that a strong pause occurs within ±40 nt of a splice site, with the
         genome-wide fraction from Gajos 2021 (25% of strong pause peaks). The duration is **unmeasured in vivo**
         (sensitivity 1–60 s).
     (c) 3′-end / poly(A) dwell before release, **T_3′ ≈ 60–120 s** (Boireau 63 s, Tantale 103 s, Coulon 116 s).
5. **Uncertainty propagation**: draw N ≥ 200 trajectories (v_gene, L, pause draws). For each nucleotide, report the
   median and the 5–95% interval of t_avail(i), and for each folding window report Δt between the emergence of
   paired partners. Label all trajectories **simulated**. Report results as ranges, never as a single precise
   timeline.

Default parameter block (machine-readable suggestion for agent 07):
```yaml
transcription_kinetics_defaults:   # evidence classes: M measured, I inferred, S scenario
  exit_channel_offset_nt: {default: 15, range: [12, 20], hard_upper: 24, evidence: M/I}
  gene_rate_kb_per_min: {dist: lognormal_truncated, median: 2.5, sigma_ln: 0.44, bounds: [0.3, 6.0], evidence: M (prior)}
  promoter_ramp: {start_kb_per_min: 0.3, length_scale_kb: {default: 15, range: [10, 60]}, evidence: I}
  promoter_pause: {window_nt: [20, 100], dwell: exponential, mean_s: {loguniform: [42, 420]}, evidence: M/I}
  exon_dwell_s: {scenario_only: true, mean: 30, range: [0, 40], evidence: I}
  splice_site_pause: {window_nt: 40, prob: 0.25, dwell_s: {range: [1, 60]}, evidence: P/S}
  stochastic_backtrack_pauses: {mode: optional, density_per_nt: {range: [1.0e-4, 1.6e-2]}, k0_per_s: 1.3, cap_s: 120,
                                preserve_mean_rate: true, evidence: M (in vitro)}
  three_prime_release_s: {range: [60, 120], evidence: M/I}
  n_trajectories: 200
```

## 5. Public datasets usable as model inputs (accessions verified in GEO, 2026-10-16)
| GEO | Paper | Organism / cells | Ready-made rate table? | Files / format |
|---|---|---|---|---|
| **GSE57116** | Fuchs 2014 | Human HeLa | **Yes**: `GSE57116_velocity.xlsx.gz`, 1577 RefSeq transcripts; columns transcript, name, chr, start, end, strand, Velocity (kb/min), Confidence Interval | XLSX (hg19 inferred from RefSeq coordinates; not stated in the file) |
| **GSE41324** | Danko 2013 | Human MCF-7 + E2 | **Yes**: `*_MCF7.10-40m.regressionRate.tsv.gz` (81 genes in this file vs 140 in the paper - filtering difference unresolved; per-time-point `*.25m`, `*.40m` too); columns chrom, chromStart, chromEnd, uniqueID, rate (kb/min), strand, medianDist10/25/40 (wave-front bp) | TSV, BED-like. The wave positions per time point allow **piecewise (region-level) rates** |
| **GSE41323** | Danko 2013 | Human AC16 + TNFα | **Yes**: `GSE41323_AC16.regressionRate.tsv.gz` (26 genes); medianDist10/30 | TSV |
| **GSE55534** | Veloso 2014 | Human HF1, CS-B, TM, K562, MCF-7 | **Yes**: per-sample `GSM13387xx_*DRB10m1_elongation_rates.txt.gz` (no header; 10th column (0-based index 9) = rate in bp/min, inferred because its medians reproduce the published 1.25–1.75 kb/min) | TXT; also `*_genes.txt.gz` Bru-seq gene counts |
| GSE48895 | Jonkers 2014 | Mouse ES V6.5 | No (gene rates are in the eLife Figure 3—source data 1, not retrieved) | GRO-seq strand bedGraphs per FP/Trp time point (12.5, 25, 50 min) – enough to recompute regional rates |
| GSE63375 | Fong 2014 | Human HEK293, WT / R749H / H1108Y / E1126G | No rate table; splicing tables for each mutant (`exons.WT_vs_C4.dj.txt.gz` etc.) | BW (GRO-seq DRB 0/10/20 min), TXT |
| GSE127741 | Maslon 2019 | Mouse ESC WT / R749H | Per-gene 4sU-DRB-seq ratio tables per time point (`*_R1vs0ave.txt.gz`); rates need recomputation (EV1 table in paper) | TXT |
| GSE120201 | Sheridan 2019 | Human HEK293 ± TFIIS-DN | No; GRO-seq/Bru-seq/mNET-seq/ChIP bigWigs | BW |
| GSE49134 | Saponaro 2014 | Human HEK293 ± RECQL5 KD | Per-time-point (t0, t10, t25, t40) TXT | TXT |
| GSE96056 | Gressel 2017 | Human Raji CDK9as | No (gene-wise velocity in paper supplement, not retrieved) | TT-seq/mNET-seq BW |
| GSE123980 | Gressel 2019 | Human K562 heat shock | No; TT-seq/mNET-seq + refined annotation GTF | BW, GTF |
| GSE162857 | Gajos 2021 | Human HEK293T, HeLa S3 | Pause positions need re-calling (PDA) | NET-seq / nested NET-seq BW |
| GSE61332 | Mayer 2015 | Human HeLa | Occupancy only (proxy) | bedGraph |
| GSE134377 | Wan 2021 | Human HBEC3-kt / HEK293 | imaging-associated nascent data | BED, CSV |
| GSE70908 | Carrillo Oesterreich 2016 | S. cerevisiae, S. pombe | splicing vs Pol II position (exit offset) | BED, bedGraph, SAM |
| GSE102537 (+GSE92486) | Debès 2023 | 5 species | proxy (intronic slope), relative | TXT |

**Best direct inputs**: GSE57116 (largest human table, with per-gene CI); GSE55534 (five cell lines, same method,
so cell-type variation can be separated from method variation); GSE41324/GSE41323 (wave positions give region-level
piecewise rates). For mutant scenarios: GSE63375 and GSE127741 (raw tracks, rates must be recomputed).
Licence: GEO data are public, with no explicit licence in the files. Cite the source paper.

## 6. Limitations
- No method resolves in-cell elongation rates at nucleotide scale. Every per-nucleotide timing is a **model**.
- In-cell pause durations at gene-body sites are not directly measured. NET-seq and PRO-seq peaks are occupancy.
- Most genome-wide rates come from long genes (>~20–75 kb) and from wave fronts kilobases downstream of the TSS. The
  first kilobases, where many folding windows sit, are the least well measured and are the slowest.
- Cell-type and method effects are confounded (table 3). Exon dwell estimates come from a single regression (mESC).
- DRB and flavopiridol release synchronises Pol II artificially. Rates after release may differ from steady state.
- Values marked S were not checked in the primary text (Mason & Struhl 2005 rate; E1103G 2.3× in vivo).
