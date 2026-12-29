# E-002 cotranscriptional probing benchmark — results

Analysis exactly as pre-registered (reports/validation/benchmark_preregistration_v1.md).
Δ = kinetic − equilibrium(footprint); CIs: moving-block bootstrap over transcript lengths (block 10).

## Metric: spearman

| set | group | kinetic | eq_footprint | eq_full | mfe_footprint | n profiles |
|---|---|---|---|---|---|---|
| control | CBAG4P_Cba | 0.277 | 0.292 | 0.339 | 0.267 | 226 |
| control | SRP_Eco | 0.387 | 0.424 | 0.502 | 0.351 | 92 |
| control | ZTP_Cbe | 0.337 | 0.451 | 0.589 | 0.435 | 100 |
| control | yxjA_Bsu | -0.175 | 0.166 | nan | 0.093 | 3 |
| primary | CBAG4P_Cba | 0.308 | 0.295 | 0.285 | 0.308 | 226 |
| primary | SRP_Eco | 0.350 | 0.388 | 0.396 | 0.306 | 253 |
| primary | ZTP_Cbe | 0.286 | 0.354 | 0.364 | 0.336 | 263 |
| primary | fluoride_Bce | 0.334 | 0.374 | 0.383 | 0.282 | 376 |
| primary | yxjA_Bsu | -0.025 | 0.058 | nan | 0.074 | 3 |
| secondary | SRP_Eco | 0.392 | 0.403 | 0.415 | 0.333 | 196 |
| secondary | ZTP_Cbe | 0.318 | 0.454 | 0.494 | 0.442 | 200 |
| secondary | fluoride_Bce | 0.363 | 0.414 | 0.406 | 0.325 | 411 |

Primary Δ (kinetic − eq_footprint) per group:

- CBAG4P_Cba: +0.004 (95% CI -0.019 to +0.026; n=226)
- SRP_Eco: -0.043 (95% CI -0.058 to -0.027; n=253)
- ZTP_Cbe: -0.068 (95% CI -0.105 to -0.035; n=263)
- fluoride_Bce: -0.046 (95% CI -0.079 to -0.015; n=376)
- yxjA_Bsu: -0.083 (95% CI -0.184 to +0.008; n=3)

Control (equilibrium-refolded) Δ per group:

- CBAG4P_Cba: -0.021 (95% CI -0.044 to +0.004; n=226); interaction (cotrans − control) = +0.025
- SRP_Eco: -0.046 (95% CI -0.091 to -0.005; n=92); interaction (cotrans − control) = +0.004
- ZTP_Cbe: -0.115 (95% CI -0.205 to -0.037; n=100); interaction (cotrans − control) = +0.047
- yxjA_Bsu: -0.341 (95% CI -0.492 to -0.256; n=3); interaction (cotrans − control) = +0.258

Pre-registered decision (≥4/5 groups CI>0 AND ≥3/4 positive interactions): **no demonstrated improvement** (0/5 groups with CI>0; 4/4 positive interactions)

Leave-one-RNA-out tuned (secondary):

| held out | F | v | dwell | F_eq | kinetic | eq | Δ (95% CI) |
|---|---|---|---|---|---|---|---|
| CBAG4P_Cba | 18 | 100 | 30 | 18 | 0.208 | 0.289 | -0.090 (-0.142, -0.042) |
| SRP_Eco | 18 | 25 | 30 | 18 | 0.376 | 0.407 | -0.036 (-0.055, -0.015) |
| ZTP_Cbe | 18 | 25 | 30 | 18 | 0.301 | 0.376 | -0.075 (-0.119, -0.042) |
| fluoride_Bce | 18 | 25 | 30 | 18 | 0.374 | 0.393 | -0.033 (-0.060, -0.008) |
| yxjA_Bsu | 18 | 5 | 30 | 18 | -0.043 | 0.075 | -0.118 (-0.181, -0.066) |

## Metric: auroc

| set | group | kinetic | eq_footprint | eq_full | mfe_footprint | n profiles |
|---|---|---|---|---|---|---|
| control | CBAG4P_Cba | 0.695 | 0.716 | 0.752 | 0.669 | 232 |
| control | SRP_Eco | 0.722 | 0.751 | 0.795 | 0.681 | 96 |
| control | ZTP_Cbe | 0.724 | 0.805 | 0.873 | 0.765 | 101 |
| control | yxjA_Bsu | 0.411 | 0.638 | nan | 0.565 | 3 |
| primary | CBAG4P_Cba | 0.708 | 0.718 | 0.715 | 0.688 | 232 |
| primary | SRP_Eco | 0.724 | 0.751 | 0.757 | 0.671 | 256 |
| primary | ZTP_Cbe | 0.682 | 0.730 | 0.727 | 0.692 | 264 |
| primary | fluoride_Bce | 0.677 | 0.728 | 0.737 | 0.626 | 387 |
| primary | yxjA_Bsu | 0.521 | 0.573 | nan | 0.569 | 3 |
| secondary | SRP_Eco | 0.732 | 0.759 | 0.760 | 0.677 | 206 |
| secondary | ZTP_Cbe | 0.724 | 0.795 | 0.820 | 0.764 | 202 |
| secondary | fluoride_Bce | 0.685 | 0.751 | 0.751 | 0.649 | 425 |

Primary Δ (kinetic − eq_footprint) per group:

- CBAG4P_Cba: -0.010 (95% CI -0.021 to +0.002; n=232)
- SRP_Eco: -0.027 (95% CI -0.036 to -0.018; n=256)
- ZTP_Cbe: -0.047 (95% CI -0.077 to -0.024; n=264)
- fluoride_Bce: -0.051 (95% CI -0.074 to -0.031; n=387)
- yxjA_Bsu: -0.052 (95% CI -0.119 to +0.012; n=3)

Control (equilibrium-refolded) Δ per group:

- CBAG4P_Cba: -0.021 (95% CI -0.030 to -0.010; n=232); interaction (cotrans − control) = +0.011
- SRP_Eco: -0.029 (95% CI -0.059 to -0.001; n=96); interaction (cotrans − control) = +0.002
- ZTP_Cbe: -0.081 (95% CI -0.138 to -0.035; n=101); interaction (cotrans − control) = +0.034
- yxjA_Bsu: -0.227 (95% CI -0.326 to -0.163; n=3); interaction (cotrans − control) = +0.174

Pre-registered decision (≥4/5 groups CI>0 AND ≥3/4 positive interactions): **no demonstrated improvement** (0/5 groups with CI>0; 4/4 positive interactions)

Leave-one-RNA-out tuned (secondary):

| held out | F | v | dwell | F_eq | kinetic | eq | Δ (95% CI) |
|---|---|---|---|---|---|---|---|
| CBAG4P_Cba | 18 | 100 | 30 | 18 | 0.626 | 0.708 | -0.082 (-0.113, -0.055) |
| SRP_Eco | 18 | 25 | 30 | 18 | 0.737 | 0.762 | -0.025 (-0.035, -0.014) |
| ZTP_Cbe | 18 | 25 | 30 | 18 | 0.693 | 0.748 | -0.055 (-0.085, -0.030) |
| fluoride_Bce | 18 | 25 | 30 | 18 | 0.695 | 0.736 | -0.041 (-0.062, -0.023) |
| yxjA_Bsu | 18 | 5 | 30 | 18 | 0.475 | 0.584 | -0.109 (-0.138, -0.054) |
