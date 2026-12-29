# Agent 03 — Splicing kinetics findings (2026-10-16)

Written independently, without reading developer conclusions. Saved by the orchestrator verbatim from the agent's
returned report (the subagent sandbox blocked .md writes). Full review: `reports/literature/splicing_kinetics_review.md`;
sources: `sources.csv` (42 DOI/PMID-verified via Europe PMC; GEO accessions via NCBI E-utilities).

1. **Intron half-lives are minutes, broadly distributed.** Medians: K562 7.2 min (Wachutka 2019), HEK293 6.7 min
   (Mukherjee 2017 via Wachutka), mouse DC 14 min (Rabani 2014), fly S2 2.0 min (Pai 2017); 5-10 min after
   3'SS synthesis in large human genes (Singh & Padgett 2009); live-cell reporters 20-50 s (Martin 2013) — discrepancy
   unresolved. Confidence: high for order of magnitude, low for any single unmeasured intron.
2. **Earliest splicing ~26 nt past 3'SS in yeast** (Oesterreich 2016); mammalian median Pol II distance among spliced
   molecules ~128-335 nt (Reimer 2021), but most human molecules still unspliced kb downstream (Drexler 2020);
   metrics not comparable.
3. **~75-88 % co-transcriptional, but not immediate**; detained introns >1 h (Boutz 2015) -> model needs a non-splicing branch.
4. **Sequence explains ~20 % of half-life variance; structure untested** (Wachutka 2019) -> testable prediction T1.
5. **Genome-wide structure-splicing is not simple sequestration**: efficiently spliced introns more structured with sharp
   splice-site transitions (Saldi 2021, correlative); locus-level causal cases (Dscam, SMN2 ISS-N1/ISTL1, MAPT exon 10,
   CAR-SPLASH). The structure term's sign must be learned.
6. **Pol II speed effects are exon-specific in direction** (Fong 2014, Dujardin 2014, de la Mata 2003); splicing feeds
   back on elongation (Caizzi 2021).
7. **Splicing -> structure evidence is thin**: only direct case is IFRD2 intron 9, in vitro DMS (Choquet 2023).

## Recommended default model
Delayed first-order hazard per intron: hazard 0 until Pol II is d nt past the 3'SS (default 26 nt, sensitivity 150,
300), then k = ln2 / t½ using measured *acceptor* t½ where available (not donor: it includes transcription time,
double-counting elongation). Unmeasured: log-normal prior, median 4-7 min (human) / ~2 min (fly), ~2 orders of
magnitude spread, flagged imputed. Introns independent by default; retained/detained introns get a non-splicing
outcome. Optional: fast-splicing mixture component; structure modifier on rate (sign learned; off until it beats a
no-structure null on held-out data).

## Best datasets
- GSE129635 (Wachutka 2019, K562 4sU 2-60 min): per-site donor/acceptor/junction t½ (~160k) in eLife Suppl. file 2.
- GSE93763 (Pai 2017, fly S2): 25,576 intron t½ with CIs, eLife Suppl. file 1 (columns unverified).
- GSE84722 (Mukherjee 2017, HEK293): per-intron spliced fractions over time (ST2) -> rates must be fitted.
- Timing validation: GSE144205 (mouse LRS co-transcriptional efficiency), GSE123191 (nano-COP human/fly).
- Structure + splicing: GSE149018 (HEK293 WT vs slow Pol II, nascent structure + splicing efficiency);
  GSE288523/4 (long-range pairs in chromatin RNA).

Search log: Europe PMC (search + full text), NCBI efetch/elink/esummary, GEO FTP listings, Crossref, one web search,
2026-10-16. Five GEO file headers streamed; nothing saved to data/raw. Excluded: single-cell RNA-velocity splicing-rate
methods (e.g., DeepKINET) — not intron-specific kinetic measurements.
