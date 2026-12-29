# E-004 cotranscriptional probing benchmark v2 — results
Baseline: P1_eq_footprint; weighting: profile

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
- CBAG4P_Cba: Δ +0.010 (95% CI -0.006, +0.023); 110 profiles / 1 series
- SRP_Eco: Δ -0.022 (95% CI -0.041, -0.003); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.023 (95% CI -0.038, -0.006); 207 profiles / 5 series
- fluoride_Bce: Δ -0.021 (95% CI -0.031, -0.006); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.082 (95% CI -0.082, -0.082); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.025 (CI +0.004, +0.051)
- Q2 ZTP_Cbe: interaction +0.010 (CI -0.013, +0.032)
- Q2 SRP_Eco: interaction -0.021 (CI -0.062, +0.017)
- Q2 yxjA_Bsu (descriptive): interaction +0.063 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ +0.007 (95% CI -0.000, +0.012); 110 profiles / 1 series
- SRP_Eco: Δ -0.007 (95% CI -0.024, +0.006); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.022 (95% CI -0.029, -0.012); 207 profiles / 5 series
- fluoride_Bce: Δ -0.007 (95% CI -0.015, +0.002); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.116 (95% CI -0.116, -0.116); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.015 (CI -0.000, +0.031)
- Q2 ZTP_Cbe: interaction -0.001 (CI -0.024, +0.023)
- Q2 SRP_Eco: interaction -0.010 (CI -0.052, +0.029)
- Q2 yxjA_Bsu (descriptive): interaction -0.060 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.010 (95% CI -0.055, +0.019); 110 profiles / 1 series
- SRP_Eco: Δ -0.051 (95% CI -0.066, -0.033); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.061 (95% CI -0.089, -0.027); 206 profiles / 5 series
- fluoride_Bce: Δ -0.032 (95% CI -0.041, -0.015); 321 profiles / 5 series
- yxjA_Bsu: Δ -0.101 (95% CI -0.101, -0.101); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.032 (CI -0.035, +0.101)
- Q2 ZTP_Cbe: interaction +0.021 (CI -0.067, +0.096)
- Q2 SRP_Eco: interaction -0.037 (CI -0.074, -0.001)
- Q2 yxjA_Bsu (descriptive): interaction +0.083 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ +0.010 (95% CI -0.006, +0.023); 110 profiles / 1 series
- SRP_Eco: Δ -0.023 (95% CI -0.038, -0.004); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.019 (95% CI -0.032, -0.002); 207 profiles / 5 series
- fluoride_Bce: Δ -0.022 (95% CI -0.032, -0.006); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.017 (95% CI -0.017, -0.017); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.024 (CI +0.000, +0.050)
- Q2 ZTP_Cbe: interaction +0.014 (CI -0.004, +0.029)
- Q2 SRP_Eco: interaction -0.017 (CI -0.046, +0.009)
- Q2 yxjA_Bsu (descriptive): interaction +0.049 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.074 (95% CI -0.108, -0.041); 59 profiles / 1 series
- ZTP_Cbe: Δ -0.034 (95% CI -0.079, +0.001); 59 profiles / 2 series
- fluoride_Bce: Δ -0.115 (95% CI -0.134, -0.098); 322 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.005 (CI -0.082, +0.093)
- Q2 SRP_Eco: interaction -0.007 (CI -0.098, +0.085)

### P4_mfe_footprint
- CBAG4P_Cba: Δ +0.024 (95% CI -0.012, +0.072); 109 profiles / 1 series
- SRP_Eco: Δ -0.088 (95% CI -0.125, -0.048); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.038 (95% CI -0.063, -0.014); 207 profiles / 5 series
- fluoride_Bce: Δ -0.117 (95% CI -0.134, -0.101); 317 profiles / 5 series
- yxjA_Bsu: Δ -0.042 (95% CI -0.042, -0.042); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.067 (CI +0.016, +0.119)
- Q2 ZTP_Cbe: interaction +0.011 (CI -0.012, +0.031)
- Q2 SRP_Eco: interaction -0.009 (CI -0.031, +0.024)
- Q2 yxjA_Bsu (descriptive): interaction +0.010 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.046 (95% CI -0.083, -0.018); 110 profiles / 1 series
- SRP_Eco: Δ -0.005 (95% CI -0.045, +0.045); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.011 (95% CI -0.023, -0.001); 207 profiles / 5 series
- fluoride_Bce: Δ +0.021 (95% CI -0.007, +0.040); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.106 (95% CI -0.106, -0.106); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.099 (CI -0.163, -0.045)
- Q2 ZTP_Cbe: interaction -0.132 (CI -0.186, -0.063)
- Q2 SRP_Eco: interaction -0.057 (CI -0.170, +0.064)
- Q2 yxjA_Bsu (descriptive): interaction -0.129 (CI +nan, +nan)

## Metric spearman, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.047 (95% CI -0.085, -0.022); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.024 (95% CI -0.039, -0.006); 104 profiles / 2 series
- fluoride_Bce: Δ -0.051 (95% CI -0.055, -0.047); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.076 (95% CI -0.076, -0.076); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.010 (CI -0.016, +0.036)
- Q2 SRP_Eco: interaction +0.001 (CI -0.043, +0.036)
- Q2 yxjA_Bsu (descriptive): interaction +0.078 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ -0.021 (95% CI -0.037, -0.008); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.059 (95% CI -0.069, -0.042); 104 profiles / 2 series
- fluoride_Bce: Δ -0.028 (95% CI -0.043, -0.021); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.110 (95% CI -0.110, -0.110); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.005 (CI -0.033, +0.019)
- Q2 SRP_Eco: interaction +0.000 (CI -0.026, +0.019)
- Q2 yxjA_Bsu (descriptive): interaction -0.046 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.097 (95% CI -0.116, -0.089); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.087 (95% CI -0.146, -0.026); 104 profiles / 2 series
- fluoride_Bce: Δ -0.056 (95% CI -0.061, -0.050); 265 profiles / 4 series
- yxjA_Bsu: Δ -0.060 (95% CI -0.060, -0.060); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.024 (CI -0.071, +0.118)
- Q2 SRP_Eco: interaction -0.004 (CI -0.027, +0.008)
- Q2 yxjA_Bsu (descriptive): interaction +0.142 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ -0.045 (95% CI -0.086, -0.023); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.022 (95% CI -0.033, -0.009); 104 profiles / 2 series
- fluoride_Bce: Δ -0.051 (95% CI -0.055, -0.047); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.030 (95% CI -0.030, -0.030); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.013 (CI -0.011, +0.037)
- Q2 SRP_Eco: interaction +0.004 (CI -0.034, +0.033)
- Q2 yxjA_Bsu (descriptive): interaction +0.045 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.127 (95% CI -0.139, -0.116); 59 profiles / 1 series
- ZTP_Cbe: Δ -0.028 (95% CI -0.063, -0.002); 58 profiles / 2 series
- fluoride_Bce: Δ -0.118 (95% CI -0.135, -0.105); 265 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.023 (CI -0.089, +0.044)
- Q2 SRP_Eco: interaction +0.009 (CI -0.019, +0.036)

### P4_mfe_footprint
- SRP_Eco: Δ -0.123 (95% CI -0.143, -0.094); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.039 (95% CI -0.074, -0.007); 104 profiles / 2 series
- fluoride_Bce: Δ -0.118 (95% CI -0.135, -0.103); 264 profiles / 4 series
- yxjA_Bsu: Δ -0.028 (95% CI -0.028, -0.028); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.013 (CI -0.066, +0.035)
- Q2 SRP_Eco: interaction +0.005 (CI -0.032, +0.042)
- Q2 yxjA_Bsu (descriptive): interaction +0.027 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.024 (95% CI -0.064, +0.150); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.013 (95% CI +0.009, +0.015); 104 profiles / 2 series
- fluoride_Bce: Δ +0.039 (95% CI -0.009, +0.086); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.093 (95% CI -0.093, -0.093); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.110 (CI -0.164, -0.061)
- Q2 SRP_Eco: interaction -0.040 (CI -0.170, +0.101)
- Q2 yxjA_Bsu (descriptive): interaction -0.129 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 0 (secondary/sensitivity)

### K_kinetic
- CBAG4P_Cba: Δ +0.001 (95% CI -0.018, +0.015); 110 profiles / 1 series
- SRP_Eco: Δ -0.012 (95% CI -0.027, +0.003); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.017 (95% CI -0.025, -0.006); 207 profiles / 5 series
- fluoride_Bce: Δ -0.020 (95% CI -0.025, -0.013); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.050 (95% CI -0.050, -0.050); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.011 (CI -0.008, +0.027)
- Q2 ZTP_Cbe: interaction +0.000 (CI -0.015, +0.015)
- Q2 SRP_Eco: interaction -0.004 (CI -0.036, +0.026)
- Q2 yxjA_Bsu (descriptive): interaction +0.035 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.001 (95% CI -0.006, +0.005); 110 profiles / 1 series
- SRP_Eco: Δ -0.003 (95% CI -0.013, +0.007); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.015 (95% CI -0.019, -0.008); 207 profiles / 5 series
- fluoride_Bce: Δ -0.003 (95% CI -0.007, +0.001); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.063 (95% CI -0.063, -0.063); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.002 (CI -0.007, +0.014)
- Q2 ZTP_Cbe: interaction -0.002 (CI -0.017, +0.013)
- Q2 SRP_Eco: interaction -0.002 (CI -0.025, +0.021)
- Q2 yxjA_Bsu (descriptive): interaction -0.029 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.020 (95% CI -0.068, +0.014); 110 profiles / 1 series
- SRP_Eco: Δ -0.030 (95% CI -0.042, -0.018); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.044 (95% CI -0.069, -0.022); 207 profiles / 5 series
- fluoride_Bce: Δ -0.030 (95% CI -0.035, -0.021); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.065 (95% CI -0.065, -0.065); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.009 (CI -0.044, +0.060)
- Q2 ZTP_Cbe: interaction +0.003 (CI -0.061, +0.062)
- Q2 SRP_Eco: interaction -0.010 (CI -0.041, +0.021)
- Q2 yxjA_Bsu (descriptive): interaction +0.042 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ +0.001 (95% CI -0.018, +0.015); 110 profiles / 1 series
- SRP_Eco: Δ -0.013 (95% CI -0.024, +0.001); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.014 (95% CI -0.022, -0.004); 207 profiles / 5 series
- fluoride_Bce: Δ -0.020 (95% CI -0.024, -0.012); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.001 (95% CI -0.001, -0.001); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.011 (CI -0.010, +0.027)
- Q2 ZTP_Cbe: interaction +0.000 (CI -0.012, +0.013)
- Q2 SRP_Eco: interaction -0.001 (CI -0.022, +0.020)
- Q2 yxjA_Bsu (descriptive): interaction +0.038 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.057 (95% CI -0.076, -0.007); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.070 (95% CI -0.084, -0.059); 62 profiles / 2 series
- fluoride_Bce: Δ -0.115 (95% CI -0.127, -0.105); 323 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.012 (CI -0.053, +0.034)
- Q2 SRP_Eco: interaction -0.001 (CI -0.053, +0.052)

### P4_mfe_footprint
- CBAG4P_Cba: Δ -0.019 (95% CI -0.040, +0.006); 110 profiles / 1 series
- SRP_Eco: Δ -0.084 (95% CI -0.101, -0.065); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.055 (95% CI -0.066, -0.043); 207 profiles / 5 series
- fluoride_Bce: Δ -0.116 (95% CI -0.127, -0.107); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.031 (95% CI -0.031, -0.031); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.037 (CI +0.014, +0.063)
- Q2 ZTP_Cbe: interaction -0.007 (CI -0.028, +0.010)
- Q2 SRP_Eco: interaction -0.005 (CI -0.026, +0.016)
- Q2 yxjA_Bsu (descriptive): interaction +0.006 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.013 (95% CI -0.020, -0.004); 110 profiles / 1 series
- SRP_Eco: Δ -0.005 (95% CI -0.036, +0.032); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.019 (95% CI -0.032, -0.008); 207 profiles / 5 series
- fluoride_Bce: Δ +0.016 (95% CI -0.003, +0.029); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.064 (95% CI -0.064, -0.064); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.812 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.041 (CI -0.069, -0.018)
- Q2 ZTP_Cbe: interaction -0.070 (CI -0.108, -0.028)
- Q2 SRP_Eco: interaction -0.036 (CI -0.113, +0.056)
- Q2 yxjA_Bsu (descriptive): interaction -0.095 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.034 (95% CI -0.059, -0.014); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.017 (95% CI -0.033, -0.001); 104 profiles / 2 series
- fluoride_Bce: Δ -0.046 (95% CI -0.055, -0.036); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.051 (95% CI -0.051, -0.051); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.003 (CI -0.019, +0.023)
- Q2 SRP_Eco: interaction -0.001 (CI -0.032, +0.024)
- Q2 yxjA_Bsu (descriptive): interaction +0.039 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ -0.019 (95% CI -0.029, -0.012); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.036 (95% CI -0.047, -0.024); 104 profiles / 2 series
- fluoride_Bce: Δ -0.015 (95% CI -0.020, -0.014); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.062 (95% CI -0.062, -0.062); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.005 (CI -0.023, +0.011)
- Q2 SRP_Eco: interaction -0.004 (CI -0.014, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction -0.028 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.068 (95% CI -0.088, -0.056); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.066 (95% CI -0.114, -0.011); 104 profiles / 2 series
- fluoride_Bce: Δ -0.051 (95% CI -0.060, -0.040); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.042 (95% CI -0.042, -0.042); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.009 (CI -0.067, +0.084)
- Q2 SRP_Eco: interaction +0.000 (CI -0.017, +0.014)
- Q2 yxjA_Bsu (descriptive): interaction +0.075 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ -0.032 (95% CI -0.056, -0.015); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.014 (95% CI -0.028, -0.001); 104 profiles / 2 series
- fluoride_Bce: Δ -0.046 (95% CI -0.055, -0.036); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.011 (95% CI -0.011, -0.011); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.004 (CI -0.016, +0.023)
- Q2 SRP_Eco: interaction +0.002 (CI -0.021, +0.022)
- Q2 yxjA_Bsu (descriptive): interaction +0.027 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.103 (95% CI -0.108, -0.097); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.066 (95% CI -0.080, -0.057); 61 profiles / 2 series
- fluoride_Bce: Δ -0.107 (95% CI -0.116, -0.101); 266 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.023 (CI -0.051, +0.006)
- Q2 SRP_Eco: interaction -0.001 (CI -0.025, +0.024)

### P4_mfe_footprint
- SRP_Eco: Δ -0.100 (95% CI -0.123, -0.083); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.066 (95% CI -0.082, -0.047); 104 profiles / 2 series
- fluoride_Bce: Δ -0.108 (95% CI -0.116, -0.102); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.007 (95% CI -0.007, -0.007); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.014 (CI -0.041, +0.014)
- Q2 SRP_Eco: interaction -0.001 (CI -0.035, +0.035)
- Q2 yxjA_Bsu (descriptive): interaction +0.026 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.004 (95% CI -0.036, +0.071); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.006 (95% CI -0.002, +0.016); 104 profiles / 2 series
- fluoride_Bce: Δ +0.027 (95% CI -0.004, +0.059); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.052 (95% CI -0.052, -0.052); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.051 (CI -0.084, -0.023)
- Q2 SRP_Eco: interaction -0.037 (CI -0.113, +0.038)
- Q2 yxjA_Bsu (descriptive): interaction -0.087 (CI +nan, +nan)

Positive control (controls: eq_full − eq_footprint, Spearman): +0.087 (PASS)
