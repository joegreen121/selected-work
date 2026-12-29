# Systematic search protocol — kinetics-aware RNA structure prediction

- Author: Agent 01 (literature and novelty), independent of developer/modelling reports (reports/modeling not read).
- Search date: 2026-10-16 (single session). Re-run and append to `search_log.csv` at every milestone.
- Scope question: what methods and data already exist to predict RNA secondary structure ensembles while accounting for cotranscriptional folding, Pol II elongation and pausing, splicing and processing history, and kinetic folding? Is the proposed platform novel?

## Sources
| Source | Access | Use |
|---|---|---|
| Europe PMC REST API (`/webservices/rest/search`, `resultType=lite` and `core`) | Script `epmc.py` / `abs.py` (scratchpad); covers PubMed (MED), PMC and preprints (PPR, incl. bioRxiv/Research Square) | Main bibliographic search; DOI/PMID resolution; abstracts |
| Web search (general engine, standard/extended mode) | WebSearch tool | Recent preprints, conference material, gaps in indexing |
| Crossref REST API | curl | Records outside PubMed (e.g. J Phys A Treekin paper) |
| PyPI JSON API, GitHub REST API, developer web pages | curl / WebFetch | Software availability, licences, Windows wheels, documented options |

Not used in this pass (gaps): Google Scholar (no API; ToS), Web of Science/Scopus (no access), full-text supplements, forward-citation chasing via OpenCitations. Listed in `agents/01_literature_and_novelty/unresolved_questions.md`.

## Query families (exact strings are in `search_log.csv`)
1. Named methods: CoFold, Kinfold, Kinefold, DrTransformer, BarMap, Treekin, Kinwalker, RNAKinetics, "Pathfinder", RNAstructure, ShapeKnots, ViennaRNA, DREEM, DRACO, DANCE-MaP, SEISMIC-RNA, SPOT-RNA, UFold, EternaFold, MXfold2, RNAformer, LinearPartition, Ribonanza, BPfold.
2. Cotranscriptional probing: cotranscriptional SHAPE-seq (Watters/Strobel/Lucks), SPET-seq, eSPET-seq, TECprobe/TECdisplay, CoSTseq, R2D2.
3. Elongation/pausing coupled to folding: ("elongation rate" OR "transcription speed") AND "cotranscriptional folding" AND (model OR prediction OR simulation); "RNA polymerase II" AND "elongation rate" AND "RNA structure"; NET-seq AND "RNA structure".
4. Pre-mRNA structure and splicing: author queries (Saldi/Bentley, Neugebauer, Rouskin, Chang), intron AND structure AND splicing, pre-mRNA structurome, nascent/chromatin-associated RNA structure, splice-site accessibility prediction, structure + splicing deep learning, refolding after splicing/exon junction.
5. Kinetics data anchors (for downstream agents 02/03, not exhaustive): elongation-rate assays (GRO-seq/flavopiridol, BruDRB, 4sUDRB, TT-seq), NET-seq, splicing kinetics (TT-seq kinetics, nano-COP, long-read nascent, SKaTER-seq).
6. Ensembles/ML 2023-2026: "RNA structure ensembles", structural ensemble AND deep learning, cotranscriptional AND machine learning.
7. Adversarial (novelty-defeating) searches: computational model coupling elongation speed + folding + alternative splicing; structure prediction before vs after splicing; 2026 bioRxiv nascent structure prediction models.

## Inclusion criteria
- Primary methods papers (software or algorithm) predicting/simulating RNA secondary structure, ensembles or folding kinetics, especially cotranscriptional; or reconstructing ensembles from probing.
- Experimental studies measuring nascent/cotranscriptional or pre-mRNA structure, or linking structure to splicing/processing/elongation.
- Kinetic measurements of Pol II elongation, pausing, splicing that would be model inputs (representative, not exhaustive).
- Reviews only when they are recent and survey the method space.
- Preprints included and flagged as such (venue = bioRxiv/Research Square).

## Exclusion criteria
- Name collisions (e.g. "PathFinder" signalling tools, "DRACO" MRI/lizard/visualisation, "SEISMIC" trait-cell typing) — screened and excluded.
- Tertiary-only/3D methods unless they claim ensembles (kept 2 low-relevance examples for completeness).
- Group I/II self-splicing intron studies (not spliceosomal pre-mRNA), unless methodologically relevant.
- Protein-only, translation-only or unrelated transcriptomics.
- Items whose identifiers could not be resolved (none recorded without DOI/PMID/URL).

## Screening procedure
Title screen of top-N records per query (N = 2-10; sorted by Europe PMC relevance), abstract screen of candidates via `resultType=core`, and for software, verification of the repository/server/PyPI page. Full texts were NOT systematically read; key findings in `literature_database.csv` derive from abstracts unless noted. This is a rapid systematic review, not a PRISMA-complete review.

## Stopping rule
Stopped when the last adversarial queries (families 6-7) returned no new relevant method beyond those already included (two consecutive query rounds with 0-1 new inclusions). 94 references included.

## Known biases and limitations
- Relevance-sorted top-N screening can miss low-ranked relevant papers; Europe PMC field queries (TITLE/ABSTRACT) miss papers using different terminology (e.g. "co-transcriptional" vs "cotranscriptional").
- Web search results are summarised by an intermediary model; every included item was re-resolved to a DOI/PMID through Europe PMC or Crossref, but claims taken only from search snippets are marked as such.
- Capabilities of tools (flags, limits) were verified only where a README/page was fetched; others are labelled "not re-verified".
