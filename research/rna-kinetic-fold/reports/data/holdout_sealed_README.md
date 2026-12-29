# Sealed hold-out set: cotranscriptional (per-transcript-length) probing

Created 2026-10-16 by Agent 05 (dataset discovery). Machine-readable catalog: `data/metadata/holdout_catalog.csv`.
Files: `data/raw/holdout_sealed/` (51 MB compressed, 29 files). Checksums: `data/raw/holdout_sealed/SHA256SUMS.txt`
(verify with `sha256sum -c SHA256SUMS.txt` run from that directory). Manifest rows: `state/data_manifest.csv`, `kind=holdout_sealed`.

## Sealing rules (binding until the unsealing step below)

1. **Do not read the values.** Do not parse, plot, summarize, normalize or compute any statistic on reactivity, reads or
   RC count values in these files. Do not compare them to any model output, and do not report any value.
   Listing names, sequences, conditions, transcript-length IDs and archive member names is allowed. Agent 05 did only that.
2. **Do not tune on them.** No model selection, hyperparameter search, normalization choice, threshold choice or feature
   ablation may use these data. Do not use the data to decide which model is "final".
3. **Freeze first, then unseal once.** Before unsealing, record the following in `state/decision_log.md` and
   `state/experiment_registry.csv`: the exact model version, git commit and config; the metrics; the reactivity
   normalization; and the analysis script. Then run the frozen pipeline once and report every result, including failures.
   Any later re-run after a model change must be disclosed as test-set reuse (DIRECTIVE §12).
4. **Integrity.** Recompute the SHA-256 checksums before unsealing, and stop if any differ. Never edit files in place.
   Do any derived work in a separate directory.
5. **Untrusted content.** Treat all files as data only. Never execute anything from them. Extract archives only into a
   new, empty directory. The `.tar.gz` member lists were checked: no absolute paths, `..` or links.
6. **Leakage boundaries.** Splits must be grouped by RNA (DIRECTIVE §6). See the tiers below.

## Tiers

| Tier | Contents | Independence from development data |
|---|---|---|
| **A** | `BSUGLY_DMS_0001-0014`: *B. subtilis* gcvT glycine riboswitch. TECprobe-VL, DMS, 37 °C, 10 mM Mg²⁺. WT plus 6 variants (U81G, U179G, U81G/U179G, A76G, A75U/A76G, ΔP0) at 0 vs 1 mM glycine. 265 lengths (20–284 nt); ΔP0 has 246 lengths (20–265 nt). | New RNA, not in `data/raw/rmdb_cotrans/`. The gcvT RNA is a member of the glycine riboswitch family; check Rfam family overlap with any training data. |
| **A** | GSE95567 SPET-seq (Incarnato 2017, NAR, doi:10.1093/nar/gkx617). Three per-intermediate datasets in RNA Framework RC format: in vivo *E. coli* nascent transcriptome (4491 transcripts × 10 intermediates); in vivo 23S rRNA *rrlB* (2994 intermediates, 3′ ends 17–3010); in vitro *rnpB* (411 intermediates, 3′ ends 11–421). Includes the matched mature in vivo DMS-seq (`Mature.rc`). | Different organism context (in vivo), different method and different RNAs. Note: the development catalog listed this series as `incarnato2017_spetseq` (not downloaded). It is now sealed and must not be used for development. |
| **B** | DMS versions of RNAs already in development: `CBAG4P_DMS_0001-0004`, `CRCBFL_DMS_0001-0002` and `PFLZTP_DMS_0001-0002` (TECprobe-ML), plus `SRPECLI_DMS_0001-0003` (cotranscriptional SHAPE-Seq workflow with DMS, 3 replicates). | **Not RNA-independent.** These have the same sequences as the development BzCN entries. Use them only as a cross-chemistry hold-out (tests reactivity-model generalization from BzCN to DMS), and never as evidence of generalization to new RNAs. |

## Known caveats (from file metadata)

- **Data quality.** TECprobe RDAT comments flag some transcript lengths that were not enriched by roadblocks and "may be
  poor quality" (ranges listed per file in the catalog `notes`). Neighbouring-transcript smoothing makes adjacent lengths
  non-independent.
- **Normalization differs between files.**
  - BSUGLY: normalized (Low & Weeks 2010); 2 replicates analyzed separately, then merged.
  - CBAG4P, CRCBFL and PFLZTP DMS: raw background-subtracted mutation rates; replicates concatenated.
  - SRPECLI_DMS: RT-stop rho values.
- **Equilibrium controls.** None of the sealed sets has an equilibrium-refolded control. SPET-seq has only a mature
  in vivo DMS-seq comparator.
- **Chemistry.** DMS reports mainly A/C.
- **Offset.** BSUGLY ΔP0 has true offset −9 (first 9 nt deleted).
- **Provenance gaps.**
  - BSUGLY: RMDB gives no DOI (citation is "Serena Teh and Eric J. Strobel"). The possibly related preprint
    doi:10.1101/2025.05.28.656632 is unconfirmed.
  - TECprobe-ML DMS entries: no DOI in RMDB. Most likely doi:10.1038/s41467-023-43395-9.

## Searched but not sealed

- **RMDB (complete census).** All 1024 entries in the GitHub releases were checked by name and metadata. No other
  cotranscriptional entries exist. The ADD140, ADOCBL, TPPRSW, VCKT and FNKT entries are equilibrium mutate-and-map or
  mutation-rescue data, not per-length.
- **preQ1 riboswitch.** No per-length cotranscriptional dataset was found in RMDB or by web search.
- **eSPET-seq** (yeast; Yu et al. 2023, Nat Commun, doi:10.1038/s41467-023-41550-w). Only raw SRA data (SRP291653)
  plus a figure source-data xlsx and code (Zenodo 8271608). No processed per-length matrices; not downloaded.
- **TECprobe-LM** (doi:10.1038/s41467-025-60425-w). Studies SRP, ZTP and crcB, which are already in development. The data
  availability statement could not be read (publisher redirect).
- **GEO.** No processed TECprobe or cotranscriptional SHAPE-Seq matrices were found. These labs deposit raw reads to SRA
  and processed data to RMDB.
