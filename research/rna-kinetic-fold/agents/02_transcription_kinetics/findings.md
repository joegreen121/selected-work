# Agent 02 — Transcription kinetics findings (2026-10-16)

Saved by the orchestrator from the agent's returned summary (the subagent sandbox blocked .md writes; the agent's full
dated findings text was not returned). Authoritative detail: `reports/literature/kinetic_measurements_review.md`,
`sources.csv`, `rate_fit_results.txt`, `fit_rate_distributions.py`. Values checked against papers/GEO on 2026-10-16.

## Recommended defaults
- **Elongation rate**: truncated lognormal, median 2.5 kb/min, σ_ln 0.44, bounds [0.3, 6] kb/min. Geometric mean
  across 16 human/mouse studies 2.54 kb/min (range 1.25-4.3; between-study σ_ln 0.32). Refits of 8 public gene-level
  tables: low-skewed, capped; KS rejects lognormal and gamma (possibly window artefacts, untested) -> lognormal is a
  wide prior, not a fitted shape. Method effect: BruDRB-seq 1.25-1.75 vs 4sUDRB-seq 3.7 kb/min — carry as uncertainty.
- **5' ramp**: ~0.3 kb/min near promoter accelerating over 15-60 kb; ramp shape unmeasured.
- **Mutant scenarios**: R749H x0.3 (HEK293) to x0.73 (mESC); E1126G x1.1; TFIIS-DN x0.5.
- **Pauses (two tiers)**: short pauses absorbed in the mean rate (optional backtrack mode: ψ(t) ~ t^-3/2 tail,
  k0 = 1.3 s^-1, density 1e-4 to 1.6e-2 per nt, in vitro; rescaled to preserve the measured mean). Explicit long pauses:
  promoter-proximal (+20-100 nt) 42 s - 7 min by method; splice-site-proximal (±40 nt; 25 % of strong pause peaks)
  duration unmeasured in cells -> scenario only; 3'-end dwell 60-120 s. Per-exon delay (+23-37 s) disputed -> scenario.
- **Gap**: in-cell gene-body pause durations never measured; NET-seq/PRO-seq peaks are occupancy, not dwell time.
- **Exit-channel offset** L = 15 nt (range 12-20, upper bound 24): nucleotide i available when Pol II reaches i + L.
  Supported by in-cell yeast 15 nt (Carrillo Oesterreich 2016), splicing from 24 nt past 3'SS, RNase protection
  17-19 nt (up to 27 nt backtracked/arrested).

## Datasets (downloaded to data/raw/pol2_elongation_rates_geo/, checksums in state/data_manifest.csv)
- GSE57116 (HeLa) velocity.xlsx: 1,577 genes, kb/min with CIs.
- GSE55534 (5 human lines) headerless TXT: column 10 interpreted as bp/min by median agreement — needs confirmation.
- GSE41324/GSE41323 (MCF-7/AC16): wave-front positions per time point -> regional rates computable.
- Mutants: GSE63375, GSE127741 (raw tracks only; recompute).

## Caveats
- Yeast 33 nt/s and E1103G 2.3x values sourced from a citing paper, not primary.
- No GEO accession confirmed for Žumer 2021.
- Fit script requires openpyxl (not in .env).
