# rnakf — RNA secondary-structure ensembles with exploratory cotranscriptional/splicing scenarios

> **Note on this public copy.** The code, every experiment report and the full
> audit trail are here. Two things are not: the third-party probing datasets
> under `data/raw` and `data/processed`, which are redistributed by nobody and
> refetched from the catalogues and SHA-256 checksums in `data/metadata`; and
> the unpublished manuscript draft. A few large intermediate score tables were
> also left out for size. See the repository root README for the full list.

Research software under active development. See `DIRECTIVE.md` for scope and `state/project_status.md` for
what is currently implemented and validated.

## Install (Windows/Linux/macOS)
```
conda env create -p .env -f environment.yml
# Windows:      .env\python.exe -m pip install -e .
# Linux/macOS:  .env/bin/python -m pip install -e .
```
Exact versions used for all reported results: `docs/reproducibility/pip_freeze.txt` and `conda_explicit.txt`.
Install editable (`-e`) from the repository: the web UI (`app/frontend`) and calibration map (`models/release`) are
located relative to the source tree (override with the environment variable `RNAKF_HOME`).
## Run the web app
```
.env/python -m uvicorn rnakf.api.server:app --port 8765     # Windows: .env\python.exe; Linux/macOS: .env/bin/python
```
Open http://127.0.0.1:8765 (add `?demo=1` to auto-run an example).

## Test
```
.env/python -m pytest -q
```

## Currently implemented (verified by tests)
- Sequence / FASTA input with validation; T->U conversion; length limit 3000 nt.
- Thermodynamic baseline (ViennaRNA 2.7.2, Turner 2004): MFE, ensemble free energy, base-pair probabilities,
  MEA, centroid, per-nucleotide paired probability and positional entropy.
- Alternative conformations: Sfold-style clustering of seeded equilibrium samples with Monte Carlo fractions and
  Wilson 95% CIs; most frequent individual structures with exact Boltzmann probabilities.
- Experimentally constrained mode: SHAPE-like reactivities as Deigan pseudo-energies.
- Interactive 2D structure (zoom/pan, colouring, highlighting, splice-site markers), mountain plot (structure and
  ensemble-expected), dot plot, per-nucleotide plot.
- Exports: Vienna text, CT, FASTA, JSON, CSV tables, zipped results bundle with run metadata.

A kinetic scenario explorer (cotranscriptional folding with optional splicing) is exposed as an explicitly
exploratory, simulated mode. On the pre-registered nascent-RNA probing benchmark (E-004,
reports/validation/E-004_cotrans_benchmark_v2_results.md) it did NOT outperform equilibrium folding; it is offered
for scenario comparison, not as a more accurate predictor.

## Credits and licences
- **ViennaRNA Package 2.7.2** (Lorenz et al. 2011, Algorithms Mol Biol 6:26, doi:10.1186/1748-7188-6-26) provides all
  thermodynamic folding, partition functions, sampling and findpath barriers; its licence requires citation.
- **DrTransformer 1.0** (Badelt et al. 2023, Bioinformatics, doi:10.1093/bioinformatics/btad034; MIT) is used only as a
  benchmark comparator.
- Loop-loop penalty values are taken from pKiss/fold-grammars and HotKnots parameter files (cited in
  `src/rnakf/folding/pseudoknot.py`); Sfold-style clustering follows Ding et al. 2005 (RNA 11:1157).
- Data: RMDB (CC0), GEO (GSE149018, GSE95567 and others), bpRNA/SPOT-RNA splits, ArchiveII, PDB — see
  `state/data_manifest.csv` for sources and licence notes. The calibration map (models/release/calibration_v1.json)
  was fitted on the SPOT-RNA bpRNA TR0 split (Singh et al. 2019 distribution).
- **Project licence: not yet chosen** — to be decided by the project owner before any public release.
