# E-011 results — sealed hold-out, set A (glycine riboswitch) and set C (same-RNA DMS cross-chemistry)

Date 2026-10-16. Pre-registration: `benchmark_preregistration_v3_holdout.md` (FINAL, commit fd664d6; model frozen at
018c0ca; execution notes appended). Data: `data/benchmarks/holdout_v1` (built after the pre-registration; checksums
verified 29/29). Scoring: DMS, A/C positions only. Outputs: `experiments/E-011_holdout_tecprobe/`
(scores.csv; holdout_A_summary.json from `scripts/benchmarks/analyze_holdout_a.py`). This is the first analysis of
data that played no role in model development.

## Primary: glycine riboswitch, wild type, no glycine (TECprobe-VL DMS; 192 profiles)
| Contrast (Spearman) | estimate | interval | pre-registered decision |
|---|---|---|---|
| H-A footprint: P1 − P0 | +0.016 | 95 % CI (−0.010, +0.043) | **not confirmed** on glycine |
| H-B kinetic: K − P1 | +0.037 | 90 % CI (+0.017, +0.057) | not equivalent within ±0.03; not entirely > +0.03 → **inconclusive, point estimate favours kinetic** |
| H1 macrostates − P1 (primary predictor, no named hypothesis) | +0.050 | 95 % CI (+0.030, +0.070) | positive |
| H-C loop-loop (secondary): P1pk − P1 | −0.025 | 95 % CI (−0.035, −0.016) | worse |
Mean Spearman: P0 0.531, P1 0.547, K 0.584, H1 0.597, MFE 0.477.

Descriptive (not pre-registered): per glycine variant (no ligand), K − P1 / H1 − P1:
wt +0.037/+0.050; A76G +0.038/+0.041; U179G +0.032/+0.045; ΔP0 +0.060/+0.081; U81G −0.046/−0.037;
U81G,U179G −0.057/−0.044; A75U,A76G −0.048/−0.034. Pooled over variants (secondary set, 1142 profiles) K − P1 = −0.004
(90 % CI −0.018, +0.010; equivalent). For wild type the gain concentrates at transcript lengths 120-180 nt
(K − P1 +0.075).

## Set C: same RNAs as development, DMS instead of BzCN (cross-chemistry; not new RNAs)
| Group | P1 − P0 (95 % CI) | K − P1 (90 % CI) | H1 − P1 |
|---|---|---|---|
| fluoride (37 profiles) | +0.077 (+0.017, +0.091) | −0.019 (−0.022, −0.006) equivalent | +0.006 |
| ZTP (81) | +0.101 (−0.003, +0.159) | −0.009 (−0.032, +0.020) | −0.008 |
| CBAG4P (92) | +0.017 (−0.038, +0.054) | +0.056 (+0.033, +0.079) | +0.001 |

## Interpretation
- On data never used in development, explicit cotranscriptional kinetics is **not** uniformly uninformative: for the
  wild-type glycine riboswitch and four of its seven variants, and for the ppGpp riboswitch (CBAG4P) with DMS, kinetic
  predictions exceed footprint equilibrium by 0.03-0.08 Spearman; for three glycine variants (U81G-containing,
  A75U/A76G) they are worse by ~0.05. The effect is sequence-specific, not a general advantage, and the pre-registered
  wild-type test is inconclusive by its own criterion. This partially contradicts the development conclusion
  ("kinetic history adds nothing") and must be reported as such.
- The footprint effect (development's most robust signal) replicated with DMS on fluoride (and approximately ZTP) but
  not on glycine.
- Loop-loop scoring again worsened predictions.

## Limitations
One new RNA (glycine) with variants; DMS reports only A/C; neighbour-smoothed TECprobe profiles are autocorrelated
(block bootstrap used); variant-level analysis is descriptive; no replicate-based noise ceiling (merged replicates).

## Corrections after independent audit AUD-007 (2026-10-16)
The audit confirmed execution as pre-registered (final pre-registration fd664d6 precedes all hold-out outputs; model code
unchanged; recomputed primary numbers match). Corrections to the interpretation above:
1. "The wild-type glycine riboswitch and four of its seven variants" is wrong: there are **six variants**; K − P1 is
   positive for wt and three variants (+0.032 to +0.060) and negative for the other three (−0.046 to −0.057). The
   "0.03-0.08" range mixed in H1 values.
2. **"Sequence-specific" is not established**: each construct is one unreplicated experiment, so sequence effects
   cannot be separated from experiment-to-experiment variation. With constructs as the unit, mean K − P1 across glycine
   constructs is −0.004 (90 % CI −0.046 to +0.039).
3. The pooled-variant "equivalence" (CI −0.018 to +0.010 over 1,142 profiles) is invalid (ignores between-construct
   variance) and is withdrawn.
4. The "gain concentrates at 120-180 nt" observation is a post hoc choice among ~80 possible windows; withdrawn as a
   finding.
5. Set C intervals rest on only 2-4 bootstrap blocks and are unreliable; the fluoride-DMS footprint "replication"
   includes 0 under proper resampling. P1 − P0 is nevertheless positive in all 7 glycine constructs (small, not absent).
6. CBAG4P is a development RNA, so its DMS result adds no new-RNA evidence; "partially contradicts the development
   conclusion" is too strong.
7. Undisclosed omission: SRPECLI_DMS (pre-registered in set C) was not scored, because its roadblock is unknown and the
   runner's primary-set rule excludes unknown roadblocks. Disclosed here.
8. K − P1 on glycine wt survives Holm correction over the 8 primary-series contrasts (p ≈ 0.007).
**Strongest defensible statement:** the hold-out neither confirms equivalence nor shows a consistent kinetic advantage;
construct-to-construct differences of about ±0.06 occur in both directions.
