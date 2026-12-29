# E-004 cotranscriptional probing benchmark v2 — results
Baseline: D1_states_boltzmann; weighting: profile

Pre-registered analysis (benchmark_preregistration_v2.md). Δ = candidate − max(eq_full, eq_footprint).
Group estimate = mean of series means; 95% CI = block bootstrap within series (block 30 lengths).

## Mean Spearman by group (shift 0)

|                               |   D1_states_boltzmann |   H1_macrostate |   K0_kinetic_dwell0 |   K_kinetic |   P0_eq_full |   P1_eq_footprint |   P3_drtransformer |   P4_mfe_footprint |
|:------------------------------|----------------------:|----------------:|--------------------:|------------:|-------------:|------------------:|-------------------:|-------------------:|
| ('control', 'CBAG4P_Cba')     |                 0.311 |           0.317 |               0.283 |       0.31  |        0.378 |             0.325 |            nan     |              0.281 |
| ('control', 'SRP_Eco')        |                 0.4   |           0.432 |               0.369 |       0.402 |        0.492 |             0.424 |              0.367 |              0.351 |
| ('control', 'ZTP_Cbe')        |                 0.467 |           0.465 |               0.391 |       0.467 |        0.635 |             0.488 |              0.341 |              0.464 |
| ('control', 'yxjA_Bsu')       |                 0.103 |           0.114 |              -0.014 |       0.025 |        0.194 |             0.17  |            nan     |              0.117 |
| ('primary', 'CBAG4P_Cba')     |                 0.235 |           0.232 |               0.216 |       0.236 |        0.18  |             0.225 |            nan     |              0.248 |
| ('primary', 'SRP_Eco')        |                 0.394 |           0.41  |               0.367 |       0.395 |        0.413 |             0.417 |              0.364 |              0.335 |
| ('primary', 'ZTP_Cbe')        |                 0.423 |           0.419 |               0.381 |       0.418 |        0.43  |             0.441 |              0.314 |              0.403 |
| ('primary', 'fluoride_Bce')   |                 0.418 |           0.433 |               0.409 |       0.419 |        0.461 |             0.44  |              0.325 |              0.326 |
| ('primary', 'yxjA_Bsu')       |                 0.19  |           0.091 |               0.106 |       0.125 |        0.101 |             0.207 |            nan     |              0.165 |
| ('secondary', 'SRP_Eco')      |                 0.459 |           0.493 |               0.448 |       0.466 |        0.414 |             0.474 |              0.355 |              0.386 |
| ('secondary', 'ZTP_Cbe')      |                 0.501 |           0.492 |               0.438 |       0.496 |        0.558 |             0.527 |              0.361 |              0.499 |
| ('secondary', 'fluoride_Bce') |                 0.397 |           0.402 |               0.385 |       0.397 |        0.41  |             0.414 |              0.323 |              0.325 |

Replicate split-half noise ceiling (mean Spearman):

|                             |   split_half_spearman |
|:----------------------------|----------------------:|
| ('control', 'yxjA_Bsu')     |                 0.394 |
| ('primary', 'SRP_Eco')      |                 0.87  |
| ('primary', 'ZTP_Cbe')      |                 0.889 |
| ('primary', 'fluoride_Bce') |                 0.844 |
| ('primary', 'yxjA_Bsu')     |                 0.386 |
| ('secondary', 'SRP_Eco')    |                 0.773 |

## Metric spearman, SHAPE-Seq shift 0 (primary)

### K_kinetic
- CBAG4P_Cba: Δ +0.000 (95% CI +0.000, +0.001); 110 profiles / 1 series
- SRP_Eco: Δ +0.001 (95% CI -0.005, +0.007); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.004 (95% CI -0.011, +0.001); 207 profiles / 5 series
- fluoride_Bce: Δ +0.000 (95% CI -0.000, +0.001); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.065 (95% CI -0.065, -0.065); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.562 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.001 (CI +0.000, +0.003)
- Q2 ZTP_Cbe: interaction -0.004 (CI -0.016, +0.005)
- Q2 SRP_Eco: interaction -0.004 (CI -0.018, +0.009)
- Q2 yxjA_Bsu (descriptive): interaction +0.013 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.003 (95% CI -0.025, +0.018); 110 profiles / 1 series
- SRP_Eco: Δ +0.015 (95% CI +0.003, +0.024); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.004 (95% CI -0.017, +0.013); 207 profiles / 5 series
- fluoride_Bce: Δ +0.015 (95% CI +0.003, +0.020); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.098 (95% CI -0.098, -0.098); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.250 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.009 (CI -0.043, +0.021)
- Q2 ZTP_Cbe: interaction -0.015 (CI -0.030, +0.004)
- Q2 SRP_Eco: interaction +0.006 (CI -0.008, +0.022)
- Q2 yxjA_Bsu (descriptive): interaction -0.110 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.020 (95% CI -0.048, +0.000); 110 profiles / 1 series
- SRP_Eco: Δ -0.028 (95% CI -0.036, -0.019); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.043 (95% CI -0.073, -0.015); 206 profiles / 5 series
- fluoride_Bce: Δ -0.012 (95% CI -0.014, -0.008); 321 profiles / 5 series
- yxjA_Bsu: Δ -0.084 (95% CI -0.084, -0.084); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.008 (CI -0.035, +0.055)
- Q2 ZTP_Cbe: interaction +0.006 (CI -0.085, +0.090)
- Q2 SRP_Eco: interaction -0.020 (CI -0.040, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction +0.033 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ +0.000 (95% CI +0.000, +0.000); 110 profiles / 1 series
- SRP_Eco: Δ +0.000 (95% CI +0.000, +0.000); 228 profiles / 2 series
- ZTP_Cbe: Δ +0.000 (95% CI +0.000, +0.000); 207 profiles / 5 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.000 (CI +0.000, +0.000)
- Q2 ZTP_Cbe: interaction +0.000 (CI +0.000, +0.000)
- Q2 SRP_Eco: interaction +0.000 (CI +0.000, +0.000)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.032 (95% CI -0.043, -0.022); 59 profiles / 1 series
- ZTP_Cbe: Δ -0.023 (95% CI -0.075, +0.017); 59 profiles / 2 series
- fluoride_Bce: Δ -0.094 (95% CI -0.113, -0.083); 322 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.012 (CI -0.104, +0.079)
- Q2 SRP_Eco: interaction +0.013 (CI -0.030, +0.057)

### P4_mfe_footprint
- CBAG4P_Cba: Δ +0.010 (95% CI -0.033, +0.065); 109 profiles / 1 series
- SRP_Eco: Δ -0.065 (95% CI -0.089, -0.038); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.019 (95% CI -0.035, -0.003); 207 profiles / 5 series
- fluoride_Bce: Δ -0.098 (95% CI -0.112, -0.089); 317 profiles / 5 series
- yxjA_Bsu: Δ -0.025 (95% CI -0.025, -0.025); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.044 (CI -0.015, +0.105)
- Q2 ZTP_Cbe: interaction -0.004 (CI -0.034, +0.024)
- Q2 SRP_Eco: interaction +0.011 (CI -0.011, +0.031)
- Q2 yxjA_Bsu (descriptive): interaction -0.039 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.055 (95% CI -0.077, -0.037); 110 profiles / 1 series
- SRP_Eco: Δ +0.018 (95% CI -0.017, +0.061); 228 profiles / 2 series
- ZTP_Cbe: Δ +0.008 (95% CI -0.017, +0.027); 207 profiles / 5 series
- fluoride_Bce: Δ +0.042 (95% CI +0.000, +0.072); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.088 (95% CI -0.088, -0.088); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.438 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.123 (CI -0.190, -0.067)
- Q2 ZTP_Cbe: interaction -0.147 (CI -0.212, -0.059)
- Q2 SRP_Eco: interaction -0.040 (CI -0.131, +0.062)
- Q2 yxjA_Bsu (descriptive): interaction -0.179 (CI +nan, +nan)

## Metric spearman, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.002 (95% CI -0.010, +0.003); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.002 (95% CI -0.006, +0.000); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.045 (95% CI -0.045, -0.045); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.003 (CI -0.007, +0.000)
- Q2 SRP_Eco: interaction -0.003 (CI -0.012, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction +0.033 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ +0.024 (95% CI +0.014, +0.041); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.037 (95% CI -0.053, -0.028); 104 profiles / 2 series
- fluoride_Bce: Δ +0.023 (95% CI +0.010, +0.028); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.080 (95% CI -0.080, -0.080); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.500 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.017 (CI -0.043, +0.009)
- Q2 SRP_Eco: interaction -0.004 (CI -0.020, +0.017)
- Q2 yxjA_Bsu (descriptive): interaction -0.090 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.052 (95% CI -0.069, -0.032); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.066 (95% CI -0.132, -0.016); 104 profiles / 2 series
- fluoride_Bce: Δ -0.005 (95% CI -0.007, -0.001); 265 profiles / 4 series
- yxjA_Bsu: Δ -0.030 (95% CI -0.030, -0.030); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.012 (CI -0.086, +0.113)
- Q2 SRP_Eco: interaction -0.008 (CI -0.033, +0.022)
- Q2 yxjA_Bsu (descriptive): interaction +0.098 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ +0.000 (95% CI +0.000, +0.000); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.000 (95% CI +0.000, +0.000); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.000 (CI +0.000, +0.000)
- Q2 SRP_Eco: interaction +0.000 (CI +0.000, +0.000)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.079 (95% CI -0.083, -0.074); 59 profiles / 1 series
- ZTP_Cbe: Δ -0.010 (95% CI -0.039, +0.011); 58 profiles / 2 series
- fluoride_Bce: Δ -0.068 (95% CI -0.080, -0.058); 265 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.044 (CI -0.095, +0.008)
- Q2 SRP_Eco: interaction +0.006 (CI +0.000, +0.012)

### P4_mfe_footprint
- SRP_Eco: Δ -0.071 (95% CI -0.097, -0.027); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.017 (95% CI -0.060, +0.008); 104 profiles / 2 series
- fluoride_Bce: Δ -0.067 (95% CI -0.080, -0.058); 264 profiles / 4 series
- yxjA_Bsu: Δ +0.003 (95% CI +0.003, +0.003); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.026 (CI -0.081, +0.031)
- Q2 SRP_Eco: interaction +0.004 (CI -0.035, +0.048)
- Q2 yxjA_Bsu (descriptive): interaction -0.018 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.069 (95% CI -0.006, +0.185); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.035 (95% CI +0.017, +0.048); 104 profiles / 2 series
- fluoride_Bce: Δ +0.090 (95% CI +0.039, +0.141); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.062 (95% CI -0.062, -0.062); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.122 (CI -0.194, -0.052)
- Q2 SRP_Eco: interaction -0.044 (CI -0.152, +0.078)
- Q2 yxjA_Bsu (descriptive): interaction -0.173 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 0 (secondary/sensitivity)

### K_kinetic
- CBAG4P_Cba: Δ -0.000 (95% CI -0.000, +0.000); 110 profiles / 1 series
- SRP_Eco: Δ +0.001 (95% CI -0.004, +0.006); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.003 (95% CI -0.006, -0.000); 207 profiles / 5 series
- fluoride_Bce: Δ -0.000 (95% CI -0.000, -0.000); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.049 (95% CI -0.049, -0.049); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.000 (CI -0.000, +0.001)
- Q2 ZTP_Cbe: interaction -0.000 (CI -0.005, +0.006)
- Q2 SRP_Eco: interaction -0.003 (CI -0.015, +0.008)
- Q2 yxjA_Bsu (descriptive): interaction -0.002 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.002 (95% CI -0.014, +0.014); 110 profiles / 1 series
- SRP_Eco: Δ +0.010 (95% CI +0.001, +0.018); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.001 (95% CI -0.008, +0.008); 207 profiles / 5 series
- fluoride_Bce: Δ +0.016 (95% CI +0.012, +0.018); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.061 (95% CI -0.061, -0.061); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.250 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.009 (CI -0.026, +0.009)
- Q2 ZTP_Cbe: interaction -0.002 (CI -0.009, +0.007)
- Q2 SRP_Eco: interaction -0.001 (CI -0.006, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction -0.067 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.021 (95% CI -0.050, -0.002); 110 profiles / 1 series
- SRP_Eco: Δ -0.017 (95% CI -0.025, -0.010); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.030 (95% CI -0.058, -0.011); 207 profiles / 5 series
- fluoride_Bce: Δ -0.010 (95% CI -0.013, -0.006); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.064 (95% CI -0.064, -0.064); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.001 (CI -0.037, +0.035)
- Q2 ZTP_Cbe: interaction +0.003 (CI -0.068, +0.068)
- Q2 SRP_Eco: interaction -0.009 (CI -0.022, +0.007)
- Q2 yxjA_Bsu (descriptive): interaction +0.005 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ +0.000 (95% CI +0.000, +0.000); 110 profiles / 1 series
- SRP_Eco: Δ +0.000 (95% CI +0.000, +0.000); 228 profiles / 2 series
- ZTP_Cbe: Δ +0.000 (95% CI +0.000, +0.000); 207 profiles / 5 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.000 (CI +0.000, +0.000)
- Q2 ZTP_Cbe: interaction +0.000 (CI +0.000, +0.000)
- Q2 SRP_Eco: interaction +0.000 (CI +0.000, +0.000)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.040 (95% CI -0.045, +0.017); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.061 (95% CI -0.076, -0.049); 62 profiles / 2 series
- fluoride_Bce: Δ -0.095 (95% CI -0.108, -0.089); 323 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.014 (CI -0.057, +0.034)
- Q2 SRP_Eco: interaction -0.004 (CI -0.045, +0.036)

### P4_mfe_footprint
- CBAG4P_Cba: Δ -0.021 (95% CI -0.048, +0.022); 110 profiles / 1 series
- SRP_Eco: Δ -0.071 (95% CI -0.082, -0.060); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.041 (95% CI -0.050, -0.033); 207 profiles / 5 series
- fluoride_Bce: Δ -0.096 (95% CI -0.108, -0.090); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.030 (95% CI -0.030, -0.030); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.026 (CI -0.008, +0.069)
- Q2 ZTP_Cbe: interaction -0.007 (CI -0.033, +0.014)
- Q2 SRP_Eco: interaction -0.003 (CI -0.022, +0.018)
- Q2 yxjA_Bsu (descriptive): interaction -0.032 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.014 (95% CI -0.035, +0.014); 110 profiles / 1 series
- SRP_Eco: Δ +0.008 (95% CI -0.018, +0.036); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.005 (95% CI -0.023, +0.008); 207 profiles / 5 series
- fluoride_Bce: Δ +0.035 (95% CI +0.011, +0.053); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.063 (95% CI -0.063, -0.063); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.375 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.052 (CI -0.089, -0.014)
- Q2 ZTP_Cbe: interaction -0.071 (CI -0.113, -0.022)
- Q2 SRP_Eco: interaction -0.035 (CI -0.094, +0.037)
- Q2 yxjA_Bsu (descriptive): interaction -0.133 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.002 (95% CI -0.008, +0.002); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.002 (95% CI -0.004, -0.000); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.040 (95% CI -0.040, -0.040); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.001 (CI -0.003, +0.002)
- Q2 SRP_Eco: interaction -0.004 (CI -0.011, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction +0.011 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ +0.013 (95% CI +0.003, +0.030); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.022 (95% CI -0.031, -0.017); 104 profiles / 2 series
- fluoride_Bce: Δ +0.031 (95% CI +0.020, +0.039); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.051 (95% CI -0.051, -0.051); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.375 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.009 (CI -0.021, +0.002)
- Q2 SRP_Eco: interaction -0.006 (CI -0.018, +0.009)
- Q2 yxjA_Bsu (descriptive): interaction -0.055 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.036 (95% CI -0.052, -0.017); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.052 (95% CI -0.106, -0.011); 104 profiles / 2 series
- fluoride_Bce: Δ -0.005 (95% CI -0.006, -0.002); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.031 (95% CI -0.031, -0.031); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.005 (CI -0.071, +0.081)
- Q2 SRP_Eco: interaction -0.002 (CI -0.025, +0.023)
- Q2 yxjA_Bsu (descriptive): interaction +0.048 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ +0.000 (95% CI +0.000, +0.000); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.000 (95% CI +0.000, +0.000); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.000 (CI +0.000, +0.000)
- Q2 SRP_Eco: interaction +0.000 (CI +0.000, +0.000)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.072 (95% CI -0.096, +0.013); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.057 (95% CI -0.061, -0.054); 61 profiles / 2 series
- fluoride_Bce: Δ -0.062 (95% CI -0.074, -0.054); 266 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.035 (CI -0.049, -0.017)
- Q2 SRP_Eco: interaction -0.004 (CI -0.052, +0.080)

### P4_mfe_footprint
- SRP_Eco: Δ -0.068 (95% CI -0.087, -0.037); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.052 (95% CI -0.074, -0.035); 104 profiles / 2 series
- fluoride_Bce: Δ -0.062 (95% CI -0.073, -0.055); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.004 (95% CI +0.004, +0.004); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.017 (CI -0.050, +0.018)
- Q2 SRP_Eco: interaction -0.003 (CI -0.034, +0.032)
- Q2 yxjA_Bsu (descriptive): interaction -0.001 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.036 (95% CI +0.000, +0.094); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.021 (95% CI -0.001, +0.044); 104 profiles / 2 series
- fluoride_Bce: Δ +0.073 (95% CI +0.049, +0.095); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.041 (95% CI -0.041, -0.041); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.055 (CI -0.103, -0.013)
- Q2 SRP_Eco: interaction -0.040 (CI -0.105, +0.021)
- Q2 yxjA_Bsu (descriptive): interaction -0.114 (CI +nan, +nan)

Positive control (controls: eq_full − eq_footprint, Spearman): +0.087 (PASS)
