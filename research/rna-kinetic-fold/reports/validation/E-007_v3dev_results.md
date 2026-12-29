# E-007 results — development benchmark re-analysis with engine v0.2 (pre-registration v3-dev)

Date 2026-10-16. Not blind (disclosed). Engine rnakf 0.2.0 (5.9 displacement candidates; AUD-002 selection/pruning
fixes; findpath width 16; deterministic). Outputs: `experiments/E-007_v3dev/` (scores, summaries for baselines P1 and
D1, profile weighting; series_runtime.csv incl. removed mass). Wall time 277 s on 14 cores.

## Primary contrasts (Spearman, profile-weighted, block-bootstrap 95 % CI)
| Contrast | fluoride | ZTP | SRP | CBAG4P | yxjA (descr.) | decision |
|---|---|---|---|---|---|---|
| K − P1 | −0.021 (−0.031, −0.006) | −0.023 (−0.038, −0.006) | −0.022 (−0.041, −0.003) | +0.010 (−0.006, +0.023) | −0.082 | no improvement (0/4) |
| H1 − P1 | −0.007 (−0.015, +0.002) | −0.022 (−0.029, −0.012) | −0.007 (−0.024, +0.006) | +0.007 (−0.000, +0.012) | −0.116 | no improvement |
| K − D1 | +0.000 | −0.004 (−0.011, +0.001) | +0.001 | +0.000 | −0.065 | occupancies not informative |
| DrTransformer − P1 | −0.115 | −0.034 | −0.074 | n/a | n/a | — |

## Comparison with E-004 (engine v0.1, same data)
The engine fixes reduced the deficit of the kinetic predictor versus P1 roughly 2-4-fold (e.g. ZTP −0.077 → −0.023,
fluoride −0.053 → −0.021), confirming AUD-002's diagnosis that much of the v0.1 deficit was a pruning/selection
artefact. The kinetic predictor still does not outperform equilibrium, and its occupancies add nothing beyond
Boltzmann weighting of its own state set (K − D1 ≈ 0). H1 is now statistically indistinguishable from P1 in 3/4 groups.

## Interpretation
On these bacterial in vitro datasets with halted polymerases, the best description of nucleotide reactivity is
equilibrium folding of the emerged transcript (footprint-aware). Kinetic history adds no detectable predictive
information at this resolution. This is consistent with halted complexes equilibrating before probing; it is not a
test of active elongation in cells, eukaryotic Pol II, or splicing.

## Status of claims
- Supported: footprint-aware equilibrium is the appropriate nascent-RNA default; kinetic occupancies uninformative
  here; engine v0.1 deficits were partly artefactual.
- Not supported: any accuracy advantage of kinetic simulation on these data.
- Pending: loop-loop scoring ablation (E-008), sensitivity (E-005 v0.2), hold-out confirmation, eukaryotic test.
