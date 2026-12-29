# E-004 results — cotranscriptional probing benchmark v2 (corrected re-analysis, pre-registered v2)

Date 2026-10-16. Pre-registration: `benchmark_preregistration_v2.md` (commit a6bd218, before scoring).
Data: `data/benchmarks/cotrans_probing_v2` (AUD-001 fixes; SHA256SUMS.txt). Code: `run_cotrans_benchmark_v2.py`,
`analyze_cotrans_benchmark_v2.py`. Outputs: `experiments/E-004_cotrans_benchmark_v2/` (scores.csv, summary.md/json,
noise_ceiling.csv). Not blind (v1 results were known); H1 is post hoc.

## Main result
**No kinetic predictor beats the better equilibrium baseline on any core RNA group.** Δ = candidate −
max(eq_full, eq_footprint), Spearman, block-bootstrap 95 % CI (block 30), SHAPE-Seq shift 0:

| Predictor | fluoride | ZTP | SRP | CBAG4P | yxjA (descr.) | decision |
|---|---|---|---|---|---|---|
| K kinetic (method dwell) | −0.094 (−0.139, −0.056) | −0.097 (−0.118, −0.073) | −0.065 (−0.086, −0.042) | −0.012 (−0.041, +0.019) | −0.212 | none (0/4) |
| H1 macrostate (post hoc) | −0.066 (−0.093, −0.043) | −0.098 (−0.110, −0.081) | −0.042 (−0.072, −0.013) | −0.022 (−0.031, −0.010) | −0.136 | none (0/4) |
| K0 kinetic, dwell 0 | −0.082 | −0.153 | −0.095 | −0.015 | −0.212 | none |
| DrTransformer (≤150 nt) | −0.154 | −0.053 | −0.128 | n/a | n/a | none |
| MFE (footprint) | −0.155 | −0.029 | −0.118 | +0.009 | −0.042 | none |

The same holds for AUROC and for the SHAPE-Seq +1 shift sensitivity analysis (see summary.md).
Adding dwell time (K vs K0) moves predictions toward equilibrium and improves them, consistent with halted complexes
equilibrating before modification. H1 is the best kinetic variant but remains below the equilibrium baselines.

## Specificity (Q2) — formally met, but not evidence for kinetics
Interaction (Δ on cotranscriptional − Δ on matched refolded control) for K: CBAG4P +0.088 (CI +0.036, +0.145), ZTP
+0.161 (+0.080, +0.234), SRP +0.012 (−0.028, +0.055) → 2/3 pairs positive with CI > 0 (pre-registered criterion met).
**However, the non-kinetic MFE predictor shows the same interaction (+0.120, +0.168, +0.021).** The interaction is
therefore driven by the baseline: full-length equilibrium (physically correct for protein-free refolded RNA) is much
better on controls (positive control passed: eq_full − eq_footprint on controls > 0). Q2 as designed cannot isolate a
kinetic effect; this is a design limitation we report rather than a positive finding.

## Ceiling
Replicate split-half Spearman: 0.84-0.89 (fluoride, ZTP, SRP), versus ≤ 0.46 for the best model. All energy-model
predictors explain well under half the reproducible signal; the main limitation is the thermodynamic model's fidelity
to SHAPE reactivity, not the treatment of kinetics.

## Interpretation
On five bacterial RNAs probed during in vitro transcription with halted polymerases, the equilibrium ensemble of the
emerged transcript is the best available predictor of nucleotide-level reactivity. Neither our kinetic engine (two
variants), nor DrTransformer, improves on it. This is a robust negative result for the hypothesis that explicit
cotranscriptional kinetic simulation improves nucleotide-resolution structure prediction *in this setting*. It does
not test eukaryotic Pol II kinetics, active elongation in cells, or splicing.

## Consequences for the product
- The kinetics-informed mode will be exposed only as an explicitly labelled *scenario/exploration* tool (simulated
  trajectories, alternative kinetic scenarios), with this benchmark cited, not as a more accurate predictor.
- The default prediction remains the equilibrium ensemble (with footprint-aware nascent option).

## Limitations
5 RNA groups (4 core); bacterial in vitro; SHAPE reactivity is indirect; noise ceiling indicates large unmodelled
signal (e.g., Mg2+, tertiary contacts, ligand-free conformational dynamics, probe chemistry); k0 not identifiable.

## Corrections after independent audit AUD-002 (2026-10-16)
The sign of the main result is confirmed, but its interpretation above was too broad. Corrected statements:
1. **Narrowed claim.** The kinetic predictor K is almost identical to Boltzmann weighting over K's own state set (D1):
   r = 0.95; K − D1 ≈ 0 in every group (CBAG4P −0.009, SRP +0.001, ZTP −0.017, fluoride 0.000). The deficit versus
   equilibrium reflects the engine's coarse state set, not evidence that kinetics are irrelevant. Correct wording:
   "this engine's kinetic occupancies add no detectable information beyond its state set; the state set is too
   coarse; the data respond only to 'closer to equilibrium is better'." The sentence "robust negative result for
   explicit cotranscriptional kinetic simulation" is withdrawn.
2. **Pruning artefact.** Pruning at p < 0.01 every nucleotide blocked transitions slower than ~0.15 s⁻¹ and a
   refresh bug starved full state sets of candidates; about half of the ZTP deficit was this artefact. Fixed in
   engine v0.2 (re-analysis E-007, pre-registration v3-dev).
3. **Baseline.** Against P1 alone (instead of per-profile max(P0, P1)): K − P1 = SRP −0.036 (−0.058, −0.011),
   ZTP −0.077 (−0.100, −0.054), fluoride −0.053 (−0.098, −0.026), CBAG4P +0.004 (−0.025, +0.034). Decision unchanged.
4. **Positive cotranscriptional finding.** On TECprobe data the polymerase footprint is identifiable: equilibrium
   predictions fit best with F ≈ 14-18 on cotranscriptional series and F = 0 on the refolded control. For Gln111
   SHAPE-Seq the pre-registered F = 14 is too large (optimum 8-11). This supports the footprint-aware nascent option.
5. **Q2.** With P1 as baseline the interactions are ≈ 0 (CBAG4P +0.034, ZTPRSW −0.002, SRPECLI −0.018); the reported
   ZTP +0.161 weighted a 9-profile series equally with a 96-profile series (main series alone +0.102).
6. **Identifiability.** v (5-30 nt/s) has no effect; k0 improves monotonically toward fast equilibration. DrTransformer
   was compared only at dwell 0 (per-length-dwell comparison in E-005).
