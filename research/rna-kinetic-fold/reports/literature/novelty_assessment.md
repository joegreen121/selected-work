# Novelty assessment — kinetics- and processing-aware ensemble prediction for eukaryotic pre-mRNA/mRNA

Agent 01, 2026-10-16. Independent assessment, written before reading any developer or modelling conclusions. Reference IDs (Lxx) point to `literature_database.csv`; software IDs (Sxx) to `agents/01_literature_and_novelty/sources.csv`.

**Claim under review:** "a model integrating sequence, experimentally supported kinetic information (elongation rates, pauses, intron-specific splicing rates), transcript architecture and processing history to predict local structural ensembles and their evolution in eukaryotic pre-mRNA/mRNA."

**Bottom line:** No published or preprinted tool located in this search integrates all of: (i) measured, locus-specific Pol II elongation rates and pause sites, (ii) intron-specific splicing kinetics as a stochastic state change that removes sequence, (iii) cotranscriptional ensemble kinetics, and (iv) evaluation against eukaryotic nascent/pre-mRNA probing. Every component, though, already exists separately, and the biological mechanism (elongation-rate-dependent nascent folding that modulates splicing) has been demonstrated experimentally (L39, L41). Any novelty is therefore in the **integration, the quantitative evaluation and the honest test of the hypothesis**, not in the mechanism or in any single algorithmic component. The absence of a tool is a search result, not proof. See the coverage gaps in `systematic_search_protocol.md`.

## 1. What already exists (and defeats parts of the claim)

| Component of claim | Existing prior art | Consequence |
|---|---|---|
| Cotranscriptional structure prediction | CoFold (L01), Kinwalker (L08), Kinefold (L03), Kinfold growing chain (L02), RNAKinetics (L10), BarMap (L06), DrTransformer (L05), CoStochFold (L17), Chen-lab models (L12-L16) | "Cotranscriptional folding prediction" is not novel |
| Elongation rate as an input | Kinefold, Kinwalker, DrTransformer and Chen-lab models are all parameterised by a transcription speed (constant, user-set) | Using *a* rate is not novel. Using *measured, position-varying* rates is new only in application; it is a parameter substitution, and DrTransformer can already accept it |
| Pausing | DrTransformer `--pause-sites` (S02); riboswitch pausing models (L13) | Pause-site input is not novel. Deriving pauses from NET-seq is an input pipeline, with the caveat that occupancy is not dwell time (L60) |
| Time-resolved ensembles / kinetic trajectories | RNAKinetics (L10), BarMap/Treekin (L06/L07), DrTransformer (L05) | "Ensemble evolution during transcription" is not novel |
| Landscape change on a discrete event | BarMap explicitly covers refolding after degradation and other non-stationary scenarios (L06); ligand binding during transcription (L94) | Treating intron removal as a landscape switch is a modest extension of an existing formalism |
| Probing-guided cotranscriptional reconstruction | R2D2 (L27); cotranscriptional SHAPE-seq / TECprobe (L25-L30) | Bacterial and in vitro only, but the concept exists |
| Elongation rate changes nascent pre-mRNA folding and splicing (mechanism) | Saldi 2018/2021 (L40, L39); CAR-SPLASH "RNA kinetic switches" (L41); ATE1 competing structures (L48); Fong 2014 (L56) | **The biological hypothesis is not novel.** The project must not present it as a discovery |
| Pre- vs post-splicing structure differences | Rangan 2025 yeast intron atlas with ensemble prediction (L42); Kumar 2022 pre- and mature MAPT probing (L45); compartment icSHAPE (L49) | Comparing pre-mRNA to spliced-mRNA structure is not novel |
| Structure features predicting splicing outcome | Kumar 2022 β-regression with ensembles (L45); Schärfen 2025 MPRA + random forest on predicted pairing probabilities (L43, S21); Wang 2019 (L51) | Using predicted ensembles as splicing predictors is not novel |
| Eukaryotic nascent structure data | eSPET-seq (L32), CoSTseq (L33), Saldi tNET-type nascent probing (L39), chromatin icSHAPE (L49) | Data exist, mainly yeast plus limited human loci |
| Ensemble deconvolution from probing | DREEM/SEISMIC (L46/L73), DRACO (L71), DANCE-MaP (L72), sm-PORE-cupine (L79), MERGE-RNA (L80) | Probing-constrained ensembles are not novel |
| ML structure/ensemble prediction | SPOT-RNA, UFold, MXfold2, EternaFold, RNAformer, RibonanzaNet (L84-L89); KinPFN ML for kinetics (L22) | An "ML ensemble model" is not novel |

## 2. Evidence that may weaken the scientific premise (must be tested, not ignored)
- CoSTseq (L33) reports that nascent pre-mRNAs in yeast reach **local structures indistinguishable from mature mRNA**, with pairing within about 25 nt of synthesis. eSPET-seq (L32) likewise reports overall nascent-to-mature similarity. If this holds in human cells, elongation-rate features may add little for *local* structure. Gains would then come only from long-range, intronic and splice-site-proximal competition, which is exactly where L39 and L41 see effects.
- Structure influences elongation (L37, L38). Measured rates are therefore partly a *consequence* of structure, which creates a circularity and leakage risk when they are used as model inputs.
- Many human introns are spliced long after transcription (L63; L95). The post-transcriptional fraction weakens a purely cotranscriptional view, so the splicing state must stay probabilistic.

## 3. What is genuinely open
1. No locus-general tool **couples measured kinetics with splicing as a state change**. No tool was found that takes per-region measured elongation rates, NET-seq-derived pause candidates and per-intron splicing rates (e.g. L62, L63, L68), and that propagates a cotranscriptional ensemble through probabilistic intron excision and exon ligation to the mature-mRNA ensemble.
2. There is **no quantitative benchmark of cotranscriptional/kinetic predictors against eukaryotic nascent probing**. No study was found that benchmarks CoFold, DrTransformer or Kinwalker against RNAfold on eSPET-seq, CoSTseq, Saldi 2021 or chromatin icSHAPE data with leakage-resistant splits and calibration. Existing evaluations are mostly bacterial riboswitches, in vitro data or known ncRNA structures.
3. There is **no counterfactual test of the kinetic-coupling hypothesis**. No one has predicted the *direction* of slow- vs WT-Pol II structural change (L39, L41 datasets) and scored it against measurements, compared with sequence-only and CoFold-type baselines.
4. **Calibrated uncertainty for kinetic ensembles** is open: base-pair probabilities from kinetic simulations, with uncertainty propagated from rate measurement error, are not reported by any tool found.

## 4. Candidate contributions, ranked by defensibility
1. **Benchmark + negative-result-capable evaluation (most defensible).** A reproducible, leakage-resistant benchmark of thermodynamic, CoFold, DrTransformer and other kinetic baselines against eukaryotic nascent and pre-mRNA probing, with ablations of kinetic features. It is publishable even if kinetics adds little, and it directly fills open point 2.
2. **Perturbation-direction validation.** Predict structure changes under slow Pol II (or other measured rate perturbations) and test them against Saldi 2021 / CAR-SPLASH data. The claim is defensible only if it is pre-registered and compared with appropriate null models (e.g. shuffled rate profiles, constant-rate DrTransformer).
3. **Processing-state ensemble propagation.** A BarMap/DrTransformer-style ensemble is transferred across stochastic intron-excision events driven by measured per-intron kinetics, to yield the mature-mRNA ensemble and splice-site accessibility over time. It is novel as an integrated, usable tool. The algorithmic novelty is modest (an extension of L05/L06), so frame it as engineering plus evaluation.
4. **Probing-constrained kinetic mode.** Kinetic ensembles are reweighted or constrained by nascent probing (R2D2-like, L27) in eukaryotic pre-mRNA. Defensibility is moderate: the concept exists in bacteria, and the eukaryotic data are sparse.
5. **ML/hybrid model (least defensible a priori).** It would need to beat strong baselines on held-out genes and datasets, and data volume for nascent eukaryotic structure is small.

## 5. Explicit statements of what would NOT be novel
- Predicting cotranscriptional RNA structure, or including a transcription speed or pause sites in folding (L01-L17).
- Producing time-resolved or kinetic ensembles during transcription (L05, L06, L10).
- Showing that Pol II elongation rate alters nascent pre-mRNA structure and splicing (L39-L41, L48, L56).
- Showing that pre-mRNA intronic structures differ from spliced mRNA, or that intronic structures regulate splicing (L42, L43, L45, L47).
- Using predicted pairing probabilities or ensembles as features for splicing prediction (L43, L45, L51).
- Probing-constrained ensemble prediction or ensemble deconvolution (L46, L69-L73, L79, L80).
- Using a deep-learning structure predictor, or an ML surrogate for kinetics (L22, L84-L89).
- A web UI with 2D plots and mountain plots (forna, RNAstructure GUI, ViennaRNA tools already do this).

## 6. Recommended wording
"We present an integrated, open platform that propagates cotranscriptional ensembles under measured Pol II kinetics and probabilistic intron removal, and a leakage-resistant benchmark testing whether these features improve agreement with eukaryotic nascent and pre-mRNA probing over thermodynamic and existing cotranscriptional baselines." Avoid "first", "novel mechanism" and "predicts splicing" unless benchmarked.

## 7. Residual risk to the novelty claim
- Unscreened sources (Google Scholar, conference proceedings, full-text supplements) may hold a tool coupling DrTransformer- or Kinfold-type simulation with splicing. Check the Bentley-lab papers (L39, L41) and Rangan 2025 (L42) supplements for in-house simulations.
- Neugebauer/Schärfen 2026 preprint material (S21) and the Das lab's ensemble modelling may extend toward kinetics. Monitor bioRxiv monthly.
