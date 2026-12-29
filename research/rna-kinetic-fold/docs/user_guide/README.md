# rnakf user guide

rnakf predicts RNA secondary-structure **ensembles** (not just one structure) and lets you explore how folding may
change while an RNA is transcribed and spliced. Everything it shows is a **model prediction** unless explicitly marked
as your measured input.

## Start
```
.env\python.exe -m uvicorn rnakf.api.server:app --port 8765     # then open http://127.0.0.1:8765
```
`?demo=1` runs an example; `?kresult=/static/demo/kinetic_demo.json` opens an example kinetic simulation.

## Input
- **Sequence or FASTA** (required): A/C/G/U (T is converted to U). Up to 20 records, 3000 nt each (kinetic mode 400 nt).
- **Transcript architecture** (optional): exon/intron intervals, 1-based inclusive (e.g. `1-80, 151-240`). Used for
  display and splice-site accessibility summaries; in equilibrium mode they do not change the fold.
- **Probing reactivities** (optional, constrained mode): normalised SHAPE reactivities, one per nucleotide or
  `position value` lines; NA/-999 = missing. State the data source.
- **Advanced**: temperature, number of equilibrium samples, random seed, number of alternative clusters, and the
  **nascent-RNA footprint** (3'-most nucleotides inside RNA polymerase, forced unpaired; ~14-18 nt supported for
  E. coli RNAP by our benchmark; ~15 nt is a literature estimate for Pol II).

## Modes
| Mode | What it is | Validation status |
|---|---|---|
| Sequence-only baseline | Turner 2004 equilibrium ensemble (ViennaRNA 2.7.2) | E-003: MFE F1 0.52-0.89 by dataset; ensemble probabilities over-confident |
| Experimentally constrained | Deigan SHAPE pseudo-energies | not benchmarked in rnakf |
| Kinetic scenario explorer | simulated cotranscriptional folding + optional splicing | E-004/E-007: no accuracy gain over equilibrium on nascent SHAPE data; use for scenario comparison |

## Reading the results
- **Structure**: drawn structure (MFE, MEA, centroid or an alternative). Colours: pairing probability (model),
  bpRNA-calibrated probability (opt-in; worsens calibration for crystal-structure RNAs), pairing incl. loop-loop
  helices, exon/intron, your reactivities. Purple dashed lines = predicted loop-loop (kissing/pseudoknot) helices from
  an approximate model. Grey nucleotides = inside RNA polymerase (if a footprint was set).
- **Alternatives**: clusters of 1000 equilibrium samples. "Fraction of samples" estimates probability mass *under the
  energy model*; its interval covers sampling error only. "ORACLE" numbers in our reports are upper bounds, not
  something the app can know for your RNA.
- **Mountain plot**: height = number of base pairs enclosing each position; "ensemble expected" uses pair probabilities.
- **Pair probabilities**: dot plot (upper: ensemble, lower: selected structure).
- **Per-nucleotide**: predicted unpaired probability vs your reactivities; predicted splice-site accessibility.
- **Kinetic explorer**: heatmap of simulated paired probability over time (grey = not yet transcribed or spliced out);
  stage slider shows the most occupied simulated structures; final state compared with pre-mRNA and mature-mRNA
  equilibrium; "comparison scenario B" reruns with a different elongation-rate multiplier (e.g. slow Pol II).
  Absolute times depend on an attempt frequency that cannot be determined from available data.

## Run times
Equilibrium prediction: < 1 s up to ~400 nt, ~20 s at 1,600 nt, ~2 min at 3,000 nt. Kinetic explorer: ~2-160 s
per timing realisation for 50-400 nt (default 3 realisations). See Figure 7.

## Exports
Results bundle (zip): prediction.json (full metadata: run id, versions, configuration, warnings), Vienna text, CT
(MFE, MEA), per-nucleotide CSV, base-pair probability CSV, alternatives CSV, loop-loop helices CSV, input FASTA.
Structure and mountain plots export as SVG/PNG.

## Limitations (read before interpreting)
See `docs/scientific_limitations/` and the validation reports in `reports/validation/`.
