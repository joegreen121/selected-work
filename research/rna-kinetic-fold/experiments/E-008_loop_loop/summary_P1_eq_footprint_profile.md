# E-004 cotranscriptional probing benchmark v2 — results
Baseline: P1_eq_footprint; weighting: profile

Pre-registered analysis (benchmark_preregistration_v2.md). Δ = candidate − max(eq_full, eq_footprint).
Group estimate = mean of series means; 95% CI = block bootstrap within series (block 30 lengths).

## Mean Spearman by group (shift 0)

|                               |   Kpk_pkiss |   P0_eq_full |   P1_eq_footprint |   P1pk_dp03 |   P1pk_dp09 |   P1pk_pkiss |   P4_mfe_footprint |
|:------------------------------|------------:|-------------:|------------------:|------------:|------------:|-------------:|-------------------:|
| ('control', 'CBAG4P_Cba')     |       0.29  |        0.378 |             0.325 |       0.308 |       0.248 |        0.295 |              0.281 |
| ('control', 'SRP_Eco')        |       0.402 |        0.492 |             0.424 |       0.414 |       0.348 |        0.415 |              0.351 |
| ('control', 'ZTP_Cbe')        |       0.45  |        0.635 |             0.488 |       0.494 |       0.352 |        0.481 |              0.464 |
| ('control', 'yxjA_Bsu')       |       0.021 |        0.194 |             0.17  |       0.088 |       0.085 |        0.085 |              0.117 |
| ('primary', 'CBAG4P_Cba')     |       0.211 |        0.18  |             0.225 |       0.208 |       0.154 |        0.198 |              0.248 |
| ('primary', 'SRP_Eco')        |       0.383 |        0.413 |             0.417 |       0.408 |       0.332 |        0.387 |              0.335 |
| ('primary', 'ZTP_Cbe')        |       0.398 |        0.43  |             0.441 |       0.44  |       0.34  |        0.435 |              0.403 |
| ('primary', 'fluoride_Bce')   |       0.403 |        0.461 |             0.44  |       0.416 |       0.349 |        0.406 |              0.326 |
| ('primary', 'yxjA_Bsu')       |       0.155 |        0.101 |             0.207 |       0.228 |       0.23  |        0.234 |              0.165 |
| ('secondary', 'SRP_Eco')      |       0.454 |        0.414 |             0.474 |       0.454 |       0.377 |        0.444 |              0.386 |
| ('secondary', 'ZTP_Cbe')      |       0.488 |        0.558 |             0.527 |       0.534 |       0.41  |        0.528 |              0.499 |
| ('secondary', 'fluoride_Bce') |       0.363 |        0.41  |             0.414 |       0.384 |       0.297 |        0.361 |              0.325 |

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

### P4_mfe_footprint
- CBAG4P_Cba: Δ +0.024 (95% CI -0.012, +0.072); 109 profiles / 1 series
- SRP_Eco: Δ -0.088 (95% CI -0.123, -0.049); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.038 (95% CI -0.065, -0.013); 207 profiles / 5 series
- fluoride_Bce: Δ -0.117 (95% CI -0.134, -0.102); 317 profiles / 5 series
- yxjA_Bsu: Δ -0.042 (95% CI -0.042, -0.042); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.067 (CI +0.015, +0.120)
- Q2 ZTP_Cbe: interaction +0.011 (CI -0.012, +0.031)
- Q2 SRP_Eco: interaction -0.009 (CI -0.031, +0.022)
- Q2 yxjA_Bsu (descriptive): interaction +0.010 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.046 (95% CI -0.083, -0.018); 110 profiles / 1 series
- SRP_Eco: Δ -0.005 (95% CI -0.045, +0.047); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.011 (95% CI -0.023, -0.001); 207 profiles / 5 series
- fluoride_Bce: Δ +0.021 (95% CI -0.005, +0.040); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.106 (95% CI -0.106, -0.106); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.099 (CI -0.158, -0.044)
- Q2 ZTP_Cbe: interaction -0.132 (CI -0.187, -0.062)
- Q2 SRP_Eco: interaction -0.057 (CI -0.167, +0.070)
- Q2 yxjA_Bsu (descriptive): interaction -0.129 (CI +nan, +nan)

### P1pk_pkiss
- CBAG4P_Cba: Δ -0.027 (95% CI -0.036, -0.018); 110 profiles / 1 series
- SRP_Eco: Δ -0.031 (95% CI -0.047, -0.009); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.007 (95% CI -0.033, +0.013); 207 profiles / 5 series
- fluoride_Bce: Δ -0.034 (95% CI -0.038, -0.029); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.027 (95% CI +0.027, +0.027); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.002 (CI -0.019, +0.021)
- Q2 ZTP_Cbe: interaction +0.019 (CI -0.045, +0.072)
- Q2 SRP_Eco: interaction -0.025 (CI -0.072, +0.022)
- Q2 yxjA_Bsu (descriptive): interaction +0.112 (CI +nan, +nan)

### P1pk_dp03
- CBAG4P_Cba: Δ -0.018 (95% CI -0.031, -0.007); 110 profiles / 1 series
- SRP_Eco: Δ -0.009 (95% CI -0.018, +0.002); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.002 (95% CI -0.015, +0.008); 207 profiles / 5 series
- fluoride_Bce: Δ -0.024 (95% CI -0.028, -0.017); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.021 (95% CI +0.021, +0.021); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.001 (CI -0.021, +0.020)
- Q2 ZTP_Cbe: interaction +0.003 (CI -0.022, +0.029)
- Q2 SRP_Eco: interaction -0.007 (CI -0.024, +0.008)
- Q2 yxjA_Bsu (descriptive): interaction +0.103 (CI +nan, +nan)

### P1pk_dp09
- CBAG4P_Cba: Δ -0.072 (95% CI -0.087, -0.056); 110 profiles / 1 series
- SRP_Eco: Δ -0.085 (95% CI -0.106, -0.056); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.101 (95% CI -0.168, -0.039); 207 profiles / 5 series
- fluoride_Bce: Δ -0.091 (95% CI -0.111, -0.073); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.023 (95% CI +0.023, +0.023); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.005 (CI -0.021, +0.029)
- Q2 ZTP_Cbe: interaction +0.038 (CI -0.083, +0.140)
- Q2 SRP_Eco: interaction -0.032 (CI -0.087, +0.021)
- Q2 yxjA_Bsu (descriptive): interaction +0.108 (CI +nan, +nan)

### Kpk_pkiss
- CBAG4P_Cba: Δ -0.015 (95% CI -0.021, -0.007); 110 profiles / 1 series
- SRP_Eco: Δ -0.034 (95% CI -0.055, -0.013); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.044 (95% CI -0.077, -0.016); 207 profiles / 5 series
- fluoride_Bce: Δ -0.036 (95% CI -0.042, -0.029); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.052 (95% CI -0.052, -0.052); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.020 (CI +0.008, +0.031)
- Q2 ZTP_Cbe: interaction +0.009 (CI -0.005, +0.026)
- Q2 SRP_Eco: interaction -0.032 (CI -0.086, +0.020)
- Q2 yxjA_Bsu (descriptive): interaction +0.096 (CI +nan, +nan)

## Metric spearman, SHAPE-Seq shift 1 (secondary/sensitivity)

### P4_mfe_footprint
- SRP_Eco: Δ -0.123 (95% CI -0.143, -0.094); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.039 (95% CI -0.074, -0.007); 104 profiles / 2 series
- fluoride_Bce: Δ -0.118 (95% CI -0.135, -0.102); 264 profiles / 4 series
- yxjA_Bsu: Δ -0.028 (95% CI -0.028, -0.028); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.013 (CI -0.066, +0.035)
- Q2 SRP_Eco: interaction +0.005 (CI -0.032, +0.043)
- Q2 yxjA_Bsu (descriptive): interaction +0.027 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.024 (95% CI -0.064, +0.150); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.013 (95% CI +0.009, +0.015); 104 profiles / 2 series
- fluoride_Bce: Δ +0.039 (95% CI -0.005, +0.084); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.093 (95% CI -0.093, -0.093); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.110 (CI -0.163, -0.060)
- Q2 SRP_Eco: interaction -0.040 (CI -0.172, +0.099)
- Q2 yxjA_Bsu (descriptive): interaction -0.129 (CI +nan, +nan)

### P1pk_pkiss
- SRP_Eco: Δ -0.078 (95% CI -0.096, -0.057); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.027 (95% CI -0.030, +0.067); 104 profiles / 2 series
- fluoride_Bce: Δ -0.022 (95% CI -0.036, -0.012); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.057 (95% CI +0.057, +0.057); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.016 (CI -0.052, +0.082)
- Q2 SRP_Eco: interaction -0.010 (CI -0.046, +0.024)
- Q2 yxjA_Bsu (descriptive): interaction +0.132 (CI +nan, +nan)

### P1pk_dp03
- SRP_Eco: Δ -0.017 (95% CI -0.025, -0.008); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.018 (95% CI -0.015, +0.039); 104 profiles / 2 series
- fluoride_Bce: Δ -0.004 (95% CI -0.015, +0.001); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.053 (95% CI +0.053, +0.053); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.625 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.001 (CI -0.039, +0.031)
- Q2 SRP_Eco: interaction -0.004 (CI -0.018, +0.008)
- Q2 yxjA_Bsu (descriptive): interaction +0.126 (CI +nan, +nan)

### P1pk_dp09
- SRP_Eco: Δ -0.138 (95% CI -0.177, -0.086); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.050 (95% CI -0.162, +0.034); 104 profiles / 2 series
- fluoride_Bce: Δ -0.067 (95% CI -0.095, -0.044); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.054 (95% CI +0.054, +0.054); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.024 (CI -0.099, +0.146)
- Q2 SRP_Eco: interaction +0.002 (CI -0.076, +0.081)
- Q2 yxjA_Bsu (descriptive): interaction +0.132 (CI +nan, +nan)

### Kpk_pkiss
- SRP_Eco: Δ -0.066 (95% CI -0.096, -0.042); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.035 (95% CI -0.054, -0.021); 104 profiles / 2 series
- fluoride_Bce: Δ -0.053 (95% CI -0.065, -0.047); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.043 (95% CI -0.043, -0.043); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.003 (CI -0.028, +0.033)
- Q2 SRP_Eco: interaction -0.004 (CI -0.050, +0.037)
- Q2 yxjA_Bsu (descriptive): interaction +0.124 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 0 (secondary/sensitivity)

### P4_mfe_footprint
- CBAG4P_Cba: Δ -0.019 (95% CI -0.040, +0.006); 110 profiles / 1 series
- SRP_Eco: Δ -0.084 (95% CI -0.102, -0.065); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.055 (95% CI -0.066, -0.043); 207 profiles / 5 series
- fluoride_Bce: Δ -0.116 (95% CI -0.127, -0.107); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.031 (95% CI -0.031, -0.031); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.037 (CI +0.015, +0.062)
- Q2 ZTP_Cbe: interaction -0.007 (CI -0.028, +0.010)
- Q2 SRP_Eco: interaction -0.005 (CI -0.026, +0.017)
- Q2 yxjA_Bsu (descriptive): interaction +0.006 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.013 (95% CI -0.020, -0.004); 110 profiles / 1 series
- SRP_Eco: Δ -0.005 (95% CI -0.036, +0.031); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.019 (95% CI -0.031, -0.008); 207 profiles / 5 series
- fluoride_Bce: Δ +0.016 (95% CI -0.002, +0.029); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.064 (95% CI -0.064, -0.064); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.812 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.041 (CI -0.067, -0.021)
- Q2 ZTP_Cbe: interaction -0.070 (CI -0.107, -0.029)
- Q2 SRP_Eco: interaction -0.036 (CI -0.121, +0.055)
- Q2 yxjA_Bsu (descriptive): interaction -0.095 (CI +nan, +nan)

### P1pk_pkiss
- CBAG4P_Cba: Δ -0.019 (95% CI -0.027, -0.010); 110 profiles / 1 series
- SRP_Eco: Δ -0.022 (95% CI -0.033, -0.007); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.004 (95% CI -0.021, +0.008); 207 profiles / 5 series
- fluoride_Bce: Δ -0.020 (95% CI -0.027, -0.012); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.018 (95% CI -0.018, -0.018); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.003 (CI -0.012, +0.016)
- Q2 ZTP_Cbe: interaction +0.008 (CI -0.034, +0.048)
- Q2 SRP_Eco: interaction -0.019 (CI -0.053, +0.016)
- Q2 yxjA_Bsu (descriptive): interaction +0.039 (CI +nan, +nan)

### P1pk_dp03
- CBAG4P_Cba: Δ -0.010 (95% CI -0.019, -0.003); 110 profiles / 1 series
- SRP_Eco: Δ -0.007 (95% CI -0.012, -0.002); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.002 (95% CI -0.010, +0.004); 207 profiles / 5 series
- fluoride_Bce: Δ -0.017 (95% CI -0.023, -0.010); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.017 (95% CI -0.017, -0.017); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.002 (CI -0.010, +0.014)
- Q2 ZTP_Cbe: interaction -0.002 (CI -0.021, +0.018)
- Q2 SRP_Eco: interaction -0.004 (CI -0.012, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction +0.038 (CI +nan, +nan)

### P1pk_dp09
- CBAG4P_Cba: Δ -0.049 (95% CI -0.063, -0.032); 110 profiles / 1 series
- SRP_Eco: Δ -0.058 (95% CI -0.075, -0.036); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.078 (95% CI -0.125, -0.036); 207 profiles / 5 series
- fluoride_Bce: Δ -0.057 (95% CI -0.066, -0.049); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.018 (95% CI -0.018, -0.018); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.004 (CI -0.018, +0.028)
- Q2 ZTP_Cbe: interaction -0.006 (CI -0.106, +0.092)
- Q2 SRP_Eco: interaction -0.020 (CI -0.071, +0.030)
- Q2 yxjA_Bsu (descriptive): interaction +0.039 (CI +nan, +nan)

### Kpk_pkiss
- CBAG4P_Cba: Δ -0.015 (95% CI -0.021, -0.009); 110 profiles / 1 series
- SRP_Eco: Δ -0.019 (95% CI -0.035, -0.001); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.028 (95% CI -0.047, -0.014); 207 profiles / 5 series
- fluoride_Bce: Δ -0.024 (95% CI -0.029, -0.016); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.043 (95% CI -0.043, -0.043); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.008 (CI +0.000, +0.015)
- Q2 ZTP_Cbe: interaction -0.005 (CI -0.016, +0.011)
- Q2 SRP_Eco: interaction -0.011 (CI -0.053, +0.031)
- Q2 yxjA_Bsu (descriptive): interaction +0.050 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 1 (secondary/sensitivity)

### P4_mfe_footprint
- SRP_Eco: Δ -0.100 (95% CI -0.123, -0.083); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.066 (95% CI -0.082, -0.047); 104 profiles / 2 series
- fluoride_Bce: Δ -0.108 (95% CI -0.116, -0.102); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.007 (95% CI -0.007, -0.007); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.014 (CI -0.042, +0.014)
- Q2 SRP_Eco: interaction -0.001 (CI -0.036, +0.033)
- Q2 yxjA_Bsu (descriptive): interaction +0.026 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.004 (95% CI -0.036, +0.071); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.006 (95% CI -0.002, +0.016); 104 profiles / 2 series
- fluoride_Bce: Δ +0.027 (95% CI -0.005, +0.058); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.052 (95% CI -0.052, -0.052); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.051 (CI -0.083, -0.020)
- Q2 SRP_Eco: interaction -0.037 (CI -0.112, +0.040)
- Q2 yxjA_Bsu (descriptive): interaction -0.087 (CI +nan, +nan)

### P1pk_pkiss
- SRP_Eco: Δ -0.063 (95% CI -0.082, -0.040); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.006 (95% CI -0.027, +0.025); 104 profiles / 2 series
- fluoride_Bce: Δ -0.010 (95% CI -0.016, -0.005); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.003 (95% CI -0.003, -0.003); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.005 (CI -0.038, +0.047)
- Q2 SRP_Eco: interaction -0.017 (CI -0.046, +0.010)
- Q2 yxjA_Bsu (descriptive): interaction +0.056 (CI +nan, +nan)

### P1pk_dp03
- SRP_Eco: Δ -0.011 (95% CI -0.014, -0.007); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.008 (95% CI -0.012, +0.020); 104 profiles / 2 series
- fluoride_Bce: Δ -0.003 (95% CI -0.007, +0.001); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.001 (95% CI +0.001, +0.001); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.000 (CI -0.024, +0.022)
- Q2 SRP_Eco: interaction -0.004 (CI -0.012, +0.003)
- Q2 yxjA_Bsu (descriptive): interaction +0.060 (CI +nan, +nan)

### P1pk_dp09
- SRP_Eco: Δ -0.105 (95% CI -0.145, -0.050); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.059 (95% CI -0.136, -0.014); 104 profiles / 2 series
- fluoride_Bce: Δ -0.034 (95% CI -0.047, -0.025); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.003 (95% CI -0.003, -0.003); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.010 (CI -0.109, +0.079)
- Q2 SRP_Eco: interaction -0.013 (CI -0.071, +0.054)
- Q2 yxjA_Bsu (descriptive): interaction +0.059 (CI +nan, +nan)

### Kpk_pkiss
- SRP_Eco: Δ -0.049 (95% CI -0.064, -0.035); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.027 (95% CI -0.041, -0.008); 104 profiles / 2 series
- fluoride_Bce: Δ -0.038 (95% CI -0.047, -0.030); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.051 (95% CI -0.051, -0.051); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.006 (CI -0.035, +0.023)
- Q2 SRP_Eco: interaction -0.009 (CI -0.034, +0.015)
- Q2 yxjA_Bsu (descriptive): interaction +0.058 (CI +nan, +nan)

Positive control (controls: eq_full − eq_footprint, Spearman): +0.087 (PASS)
