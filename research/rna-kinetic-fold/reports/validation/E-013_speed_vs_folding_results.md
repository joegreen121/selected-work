# E-013 results — polymerase speed vs folding speed on known structures

Date 2026-10-25. Pre-registration: `E-013_preregistration_speed_vs_folding.md` (commit e594788, written before
running). Outputs: `experiments/E-013_speed_vs_folding/` (per_rna.csv, summary.json, run_info.json). 501 RNAs
(PDB 101, bpRNA TS0 200, ArchiveII 200; 30-200 nt). Wall time 26 min.

## Primary result (v = 40 nt/s; K_top − MFE base-pair F1, 95 % bootstrap CI)
| Set | MFE F1 | Kinetic F1 | K_top − MFE | K_pp − MFE | MEA − MFE |
|---|---|---|---|---|---|
| PDB (101) | 0.779 | 0.716 | −0.063 (−0.108, −0.025) | −0.052 (−0.098, −0.013) | −0.001 |
| bpRNA TS0 (200) | 0.497 | 0.425 | −0.072 (−0.107, −0.041) | −0.059 (−0.094, −0.025) | +0.014 |
| ArchiveII (200, family bootstrap) | 0.630 | 0.426 | −0.204 (−0.330, +0.002) | −0.192 (−0.335, −0.037) | +0.014 |

Pre-registered decision: **no demonstrated improvement**. Kinetic folding predicted known structures *worse* than MFE
in every set.

## Regime analysis
- 41 % of RNAs end in a kinetic structure different from the MFE; 123 (25 %) are classed "trapped". Their barrier to
  the MFE is 10–28 kcal/mol (median 13.4), so the crossing time is far longer than 60 s.
- Trapped subset: K_top − MFE = −0.259 (−0.334, −0.184). Per the pre-registered rule: **trapping predicted by the
  model is not supported by known structures**. The known structure resembles the MFE (F1 0.49) much more than the
  predicted trap (F1 0.23).
- Equilibrated subset: −0.079 (−0.101, −0.057). This is also negative, because K_top is sometimes a near-MFE neighbour.
- Per RNA at v = 40: kinetic better than MFE in 46, worse in 146, equal in 309.

## Speed dependence (descriptive)
K_top − MFE at 10 / 40 / 200 nt/s: PDB −0.055 / −0.063 / −0.065; bpRNA −0.085 / −0.072 / −0.088; ArchiveII
−0.195 / −0.204 / −0.218. Faster transcription is slightly worse in two of three sets. The effect is small compared with
the overall kinetic penalty.

## Interpretation
For these RNAs (mostly rRNA/tRNA/riboswitch/ribozyme domains whose structures were determined after refolding or
by comparative analysis), the speed race *as modelled* creates long-lived non-native intermediates that are not
seen in the known structures. Two explanations cannot be separated with these data:
(1) **Model limitation.** findpath gives direct-path saddle energies, which are upper bounds on the true barrier.
Missing routes (helix slippage, multi-step paths, ions, proteins and chaperones) make real refolding faster than
modelled, so the model over-predicts trapping.
(2) **Reference bias.** The references are biased toward equilibrium or functional folds (refolded crystals, comparative
covariation) and cannot show transient cotranscriptional states.
Either way, using the engine's end-of-relaxation state as a structure predictor is not justified. For final structures,
equilibrium (MEA/MFE) remains the recommended output. Kinetic output stays labelled as a scenario simulation.

## Limitations
Length ≤ 200 nt; one speed for all organisms; k0 not identifiable; barrier estimates from findpath width 16; no
measured cotranscriptional end states for these RNAs.
