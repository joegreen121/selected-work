# RNA structural ensembles: thermodynamic, kinetic and cellular — review for model design

Agent 01, 2026-10-16. Lxx refer to `literature_database.csv`. Unless noted, claims come from abstracts; full texts were not systematically read.

## 1. Three kinds of "ensemble" (the directive requires keeping them distinct)
| Ensemble | Definition | Typical computation | Representative tools/data |
|---|---|---|---|
| Thermodynamic (equilibrium) | Boltzmann distribution over secondary structures for a fixed sequence, temperature and ionic conditions | McCaskill partition function, stochastic sampling, suboptimals | ViennaRNA (L24), RNAstructure (L69), LinearPartition (L91), EternaFold (L86) |
| Kinetic (non-equilibrium) | Time-dependent distribution P(s,t) from a given starting condition, e.g. a growing chain | Stochastic simulation (Kinfold L02, Kinefold L03), master equation on macrostates (Treekin L07, BarMap L06), heuristic ensemble tracking (DrTransformer L05), RNAKinetics (L10) | Validated mostly against bacterial riboswitches and in vitro cotranscriptional SHAPE-seq (L25-L30) |
| Cellular / observed | Population of conformers in cells (protein binding, helicases, modifications, compartments, processing state mixed) | Deconvolution of single-molecule probing: DREEM/SEISMIC (L46/L73), DRACO (L71), DANCE-MaP (L72), sm-PORE-cupine (L79); duplex mapping PARIS/SPLASH/CAR-SPLASH (L77, L78, L41) | Each assay sees a mixture across nascent, pre-mRNA and mature isoforms unless fractionated (L49) |

Interpretation rules that follow:
- A probing-deconvolved cluster is *not* necessarily a thermodynamic macrostate.
- Cluster proportions carry assay-specific biases (read length windows, coverage, mutation-rate thresholds).
- A kinetic ensemble at time t is conditional on assumed rates. Present it as simulated.

## 2. Evidence on cotranscriptional and nascent ensembles
- **Bacteria, in vitro:** cotranscriptional SHAPE-seq resolves riboswitch folding as a function of nascent length (L25), and TECprobe/TECdisplay scale this to systematic variants (L28-L30). R2D2 combines such data with structure sampling to reconstruct pathways, revealing non-native intermediates that rearrange via strand displacement (L27).
- **Bacteria, in vivo:** SPET-seq shows cooperative local folding plus transient sequestration of the 5' halves of long-range helices until the 3' partner is made (L31). This is the key empirical support for non-equilibrium, transient pairing.
- **Yeast, in vivo:** eSPET-seq reports pervasive transitions but overall nascent-to-mature similarity (L32). CoSTseq reports pairing within about 25 nt of synthesis and pre-mRNA local structure indistinguishable from mature mRNA (L33). Rangan 2025 finds intron "zipper" and "downstream" stems, plus long stems that distinguish pre-mRNA from spliced mRNA (L42).
- **Human/mammalian:** Saldi 2021 probed nascent RNA and found elongation-rate-dependent remodelling: slow Pol II gives more folded conformations, 3'SS structure correlates with efficient cotranscriptional splicing, and Alu elements are involved (L39). CAR-SPLASH found more than 3,000 nascent duplexes, and ASO disruption of "kinetic switches" changes AS in a rate-dependent way (L41). Kumar 2022 used in-cell pre-mRNA ensembles for MAPT exon 10 (L45). Conserved long-range intronic pairings are linked to processing (L47), and competing structures act in ATE1 (L48). Compartment icSHAPE separates chromatin-associated from cytoplasmic structure (L49).
- **Polymerase coupling:** nascent folding modulates polymerase elongation and pausing (L37, L38). The structure-to-speed direction is real and must be modelled or controlled for.

**Synthesis.** Local (<~50-100 nt) pre-mRNA structure seems to form fast and largely resemble mature mRNA (yeast evidence). Kinetic effects are therefore most plausible for:
1. long-range helices whose partners are separated by transcription time;
2. splice-site-proximal competing helices ("kinetic switches");
3. intronic structures that disappear upon excision, and the refolding of exon-exon junction regions.

Model features and evaluation should focus there, and should report the local-structure null result if found.

## 3. Ensemble inference from probing — practical notes
- DRACO and DANCE-MaP/SEISMIC need single-molecule mutational profiling (DMS-MaPseq/SHAPE-MaP) with adequate depth. Processed reactivity profiles alone (e.g. many icSHAPE datasets) cannot be deconvolved.
- Reactivity is not base pairing (directive §4). Evaluate predicted ensembles against reactivity with probing-aware metrics, e.g. AUC of unpaired probability vs reactivity, as in EternaBench (L86). Do not convert reactivity to "ground-truth" pairs.
- Probing-constrained folding (RNAstructure/ShapeKnots L69/L70, ViennaRNA soft constraints, MERGE-RNA L80) is a separate "experimentally constrained" mode. Never evaluate it on the same probing data used as constraints (leakage).

## 4. ML methods and ensembles
- Most DL predictors output a single structure or contact map: SPOT-RNA (L84), UFold (L85), RNAformer (L88), UFold-X (L92). MXfold2 integrates thermodynamics (L87). EternaFold is a probabilistic thermodynamic-style model trained on probing that gives calibrated bp probabilities (L86). RibonanzaNet predicts reactivity directly (L89).
- UFold reports cross-family performance only similar to thermodynamic methods (L85 abstract). Expect similar generalisation limits for any ML component trained on scarce nascent data.
- 3D ensemble generators (RNAnneal L90, DynaRNA L93) target short structured RNAs and are out of scope for pre-mRNA secondary structure.
- ML for kinetics exists as a surrogate for folding-time distributions (KinPFN L22). It is not cotranscriptional and not splicing-aware.

## 5. Implications for model design (recommendations, not results)
1. Use the ViennaRNA engine (Windows wheels available) for thermodynamic ensembles. Use DrTransformer (MIT, pip) as the kinetic-ensemble baseline and possible engine. Use CoFold as the directive-named heuristic baseline (licence CC BY-NC-ND; web/download).
2. Represent processing as discrete landscape switches (BarMap concept, L06). Excise the intron, ligate the exons, and map populations of surviving helices onto the new sequence. Model splicing time as a distribution parameterised by measured per-intron rates (L62, L63, L68), with a post-transcriptional fraction (L95).
3. Evaluate on eukaryotic nascent/pre-mRNA probing with grouped splits by gene. Stratify local vs long-range vs splice-site-proximal regions. Include perturbation-direction tests (slow Pol II; L39, L41).
4. Report thermodynamic, kinetic and observed ensembles separately in outputs and the UI.
