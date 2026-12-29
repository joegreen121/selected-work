# E-004 cotranscriptional probing benchmark v2 — results
Baseline: D1_states_boltzmann; weighting: series

Pre-registered analysis (benchmark_preregistration_v2.md). Δ = candidate − max(eq_full, eq_footprint).
Group estimate = mean of series means; 95% CI = block bootstrap within series (block 30 lengths).

## Mean Spearman by group (shift 0)

|                               |   D1_states_boltzmann |   H1_macrostate |   K0_kinetic_dwell0 |   K_kinetic |   P0_eq_full |   P1_eq_footprint |   P3_drtransformer |   P4_mfe_footprint |
|:------------------------------|----------------------:|----------------:|--------------------:|------------:|-------------:|------------------:|-------------------:|-------------------:|
| ('control', 'CBAG4P_Cba')     |                 0.304 |           0.303 |               0.277 |       0.293 |        0.378 |             0.325 |            nan     |              0.281 |
| ('control', 'SRP_Eco')        |                 0.387 |           0.444 |               0.364 |       0.391 |        0.492 |             0.424 |              0.367 |              0.351 |
| ('control', 'ZTP_Cbe')        |                 0.433 |           0.378 |               0.318 |       0.376 |        0.635 |             0.488 |              0.341 |              0.464 |
| ('control', 'yxjA_Bsu')       |                -0.123 |           0.231 |              -0.123 |      -0.123 |        0.194 |             0.17  |            nan     |              0.117 |
| ('primary', 'CBAG4P_Cba')     |                 0.237 |           0.219 |               0.223 |       0.228 |        0.18  |             0.225 |            nan     |              0.248 |
| ('primary', 'SRP_Eco')        |                 0.39  |           0.412 |               0.363 |       0.392 |        0.413 |             0.417 |              0.364 |              0.335 |
| ('primary', 'ZTP_Cbe')        |                 0.386 |           0.367 |               0.313 |       0.354 |        0.43  |             0.441 |              0.314 |              0.403 |
| ('primary', 'fluoride_Bce')   |                 0.387 |           0.414 |               0.4   |       0.387 |        0.461 |             0.44  |              0.325 |              0.326 |
| ('primary', 'yxjA_Bsu')       |                -0.005 |           0.071 |              -0.005 |      -0.005 |        0.101 |             0.207 |            nan     |              0.165 |
| ('secondary', 'SRP_Eco')      |                 0.467 |           0.507 |               0.448 |       0.475 |        0.414 |             0.474 |              0.355 |              0.386 |
| ('secondary', 'ZTP_Cbe')      |                 0.462 |           0.386 |               0.289 |       0.391 |        0.558 |             0.527 |              0.361 |              0.499 |
| ('secondary', 'fluoride_Bce') |                 0.363 |           0.375 |               0.371 |       0.363 |        0.41  |             0.414 |              0.323 |              0.325 |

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
- CBAG4P_Cba: Δ -0.009 (95% CI -0.025, +0.000); 109 profiles / 1 series
- SRP_Eco: Δ +0.001 (95% CI -0.003, +0.006); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.017 (95% CI -0.034, -0.005); 207 profiles / 5 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 317 profiles / 5 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.002 (CI -0.018, +0.024)
- Q2 ZTP_Cbe: interaction +0.020 (CI -0.054, +0.107)
- Q2 SRP_Eco: interaction -0.005 (CI -0.014, +0.001)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.019 (95% CI -0.068, +0.019); 109 profiles / 1 series
- SRP_Eco: Δ +0.035 (95% CI +0.020, +0.050); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.017 (95% CI -0.030, -0.005); 207 profiles / 5 series
- fluoride_Bce: Δ +0.027 (95% CI +0.014, +0.046); 317 profiles / 5 series
- yxjA_Bsu: Δ +0.076 (95% CI +0.076, +0.076); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.375 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.016 (CI -0.080, +0.043)
- Q2 ZTP_Cbe: interaction -0.008 (CI -0.054, +0.037)
- Q2 SRP_Eco: interaction +0.008 (CI -0.017, +0.036)
- Q2 yxjA_Bsu (descriptive): interaction -0.277 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.011 (95% CI -0.044, +0.016); 108 profiles / 1 series
- SRP_Eco: Δ -0.030 (95% CI -0.042, -0.017); 223 profiles / 2 series
- ZTP_Cbe: Δ -0.073 (95% CI -0.098, -0.053); 206 profiles / 5 series
- fluoride_Bce: Δ +0.011 (95% CI +0.003, +0.031); 312 profiles / 5 series
- yxjA_Bsu: Δ -0.000 (95% CI -0.000, -0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.014 (CI -0.030, +0.052)
- Q2 ZTP_Cbe: interaction +0.047 (CI -0.079, +0.170)
- Q2 SRP_Eco: interaction -0.019 (CI -0.037, -0.006)
- Q2 yxjA_Bsu (descriptive): interaction -0.000 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ +0.000 (95% CI +0.000, +0.000); 109 profiles / 1 series
- SRP_Eco: Δ +0.000 (95% CI +0.000, +0.000); 224 profiles / 2 series
- ZTP_Cbe: Δ +0.000 (95% CI +0.000, +0.000); 207 profiles / 5 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 317 profiles / 5 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.000 (CI +0.000, +0.000)
- Q2 ZTP_Cbe: interaction +0.000 (CI +0.000, +0.000)
- Q2 SRP_Eco: interaction +0.000 (CI +0.000, +0.000)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.022 (95% CI -0.041, -0.004); 59 profiles / 1 series
- ZTP_Cbe: Δ +0.015 (95% CI +0.010, +0.019); 59 profiles / 2 series
- fluoride_Bce: Δ -0.064 (95% CI -0.080, -0.032); 317 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.016 (CI +0.004, +0.029)
- Q2 SRP_Eco: interaction +0.008 (CI -0.030, +0.047)

### P4_mfe_footprint
- CBAG4P_Cba: Δ +0.011 (95% CI -0.022, +0.026); 109 profiles / 1 series
- SRP_Eco: Δ -0.052 (95% CI -0.077, -0.025); 224 profiles / 2 series
- ZTP_Cbe: Δ +0.051 (95% CI +0.045, +0.056); 207 profiles / 5 series
- fluoride_Bce: Δ -0.061 (95% CI -0.077, -0.027); 317 profiles / 5 series
- yxjA_Bsu: Δ +0.170 (95% CI +0.170, +0.170); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.688 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.035 (CI +0.003, +0.060)
- Q2 ZTP_Cbe: interaction +0.027 (CI +0.001, +0.055)
- Q2 SRP_Eco: interaction +0.004 (CI -0.025, +0.030)
- Q2 yxjA_Bsu (descriptive): interaction -0.070 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.057 (95% CI -0.135, -0.003); 109 profiles / 1 series
- SRP_Eco: Δ +0.023 (95% CI -0.003, +0.060); 224 profiles / 2 series
- ZTP_Cbe: Δ +0.060 (95% CI +0.047, +0.071); 207 profiles / 5 series
- fluoride_Bce: Δ +0.071 (95% CI +0.027, +0.118); 317 profiles / 5 series
- yxjA_Bsu: Δ +0.107 (95% CI +0.107, +0.107); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.188 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.132 (CI -0.213, -0.065)
- Q2 ZTP_Cbe: interaction -0.157 (CI -0.228, -0.100)
- Q2 SRP_Eco: interaction -0.050 (CI -0.110, +0.024)
- Q2 yxjA_Bsu (descriptive): interaction -0.210 (CI +nan, +nan)

## Metric spearman, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ +0.002 (95% CI -0.013, +0.014); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.021 (95% CI -0.052, -0.004); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 264 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.020 (CI -0.034, +0.084)
- Q2 SRP_Eco: interaction -0.003 (CI -0.020, +0.012)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ +0.053 (95% CI +0.041, +0.064); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.057 (95% CI -0.067, -0.044); 104 profiles / 2 series
- fluoride_Bce: Δ +0.056 (95% CI +0.045, +0.069); 264 profiles / 4 series
- yxjA_Bsu: Δ +0.028 (95% CI +0.028, +0.028); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.500 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.011 (CI -0.021, +0.036)
- Q2 SRP_Eco: interaction -0.007 (CI -0.029, +0.012)
- Q2 yxjA_Bsu (descriptive): interaction -0.289 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.045 (95% CI -0.050, -0.042); 91 profiles / 1 series
- ZTP_Cbe: Δ -0.028 (95% CI -0.070, +0.002); 104 profiles / 2 series
- fluoride_Bce: Δ +0.013 (95% CI +0.003, +0.035); 260 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.055 (CI -0.034, +0.142)
- Q2 SRP_Eco: interaction -0.027 (CI -0.048, +0.002)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ +0.000 (95% CI +0.000, +0.000); 92 profiles / 1 series
- ZTP_Cbe: Δ +0.000 (95% CI +0.000, +0.000); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 264 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.000 (CI +0.000, +0.000)
- Q2 SRP_Eco: interaction +0.000 (CI +0.000, +0.000)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.048 (95% CI -0.055, -0.041); 59 profiles / 1 series
- ZTP_Cbe: Δ +0.006 (95% CI +0.004, +0.010); 58 profiles / 2 series
- fluoride_Bce: Δ -0.028 (95% CI -0.040, -0.003); 264 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.001 (CI -0.011, +0.008)
- Q2 SRP_Eco: interaction -0.008 (CI -0.035, +0.019)

### P4_mfe_footprint
- SRP_Eco: Δ -0.039 (95% CI -0.068, -0.008); 92 profiles / 1 series
- ZTP_Cbe: Δ +0.047 (95% CI +0.028, +0.058); 104 profiles / 2 series
- fluoride_Bce: Δ -0.027 (95% CI -0.036, -0.003); 264 profiles / 4 series
- yxjA_Bsu: Δ +0.072 (95% CI +0.072, +0.072); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.625 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.006 (CI -0.028, +0.047)
- Q2 SRP_Eco: interaction -0.006 (CI -0.045, +0.030)
- Q2 yxjA_Bsu (descriptive): interaction -0.193 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.072 (95% CI +0.032, +0.120); 92 profiles / 1 series
- ZTP_Cbe: Δ +0.069 (95% CI +0.033, +0.098); 104 profiles / 2 series
- fluoride_Bce: Δ +0.130 (95% CI +0.066, +0.204); 264 profiles / 4 series
- yxjA_Bsu: Δ +0.007 (95% CI +0.007, +0.007); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **IMPROVEMENT** (3/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.120 (CI -0.197, -0.043)
- Q2 SRP_Eco: interaction -0.060 (CI -0.108, -0.005)
- Q2 yxjA_Bsu (descriptive): interaction -0.348 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 0 (secondary/sensitivity)

### K_kinetic
- CBAG4P_Cba: Δ -0.008 (95% CI -0.022, +0.000); 110 profiles / 1 series
- SRP_Eco: Δ +0.002 (95% CI -0.002, +0.006); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.011 (95% CI -0.024, -0.003); 207 profiles / 5 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.001 (CI -0.017, +0.018)
- Q2 ZTP_Cbe: interaction +0.014 (CI -0.044, +0.078)
- Q2 SRP_Eco: interaction -0.001 (CI -0.008, +0.007)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.006 (95% CI -0.028, +0.012); 110 profiles / 1 series
- SRP_Eco: Δ +0.027 (95% CI +0.022, +0.032); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.003 (95% CI -0.014, +0.007); 207 profiles / 5 series
- fluoride_Bce: Δ +0.034 (95% CI +0.027, +0.046); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.079 (95% CI +0.079, +0.079); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.250 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.018 (CI -0.054, +0.015)
- Q2 ZTP_Cbe: interaction +0.001 (CI -0.039, +0.046)
- Q2 SRP_Eco: interaction +0.000 (CI -0.007, +0.011)
- Q2 yxjA_Bsu (descriptive): interaction -0.135 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.025 (95% CI -0.054, -0.002); 110 profiles / 1 series
- SRP_Eco: Δ -0.020 (95% CI -0.030, -0.011); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.058 (95% CI -0.078, -0.044); 207 profiles / 5 series
- fluoride_Bce: Δ -0.001 (95% CI -0.006, +0.012); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.001 (CI -0.038, +0.033)
- Q2 ZTP_Cbe: interaction +0.017 (CI -0.070, +0.112)
- Q2 SRP_Eco: interaction -0.006 (CI -0.018, +0.004)
- Q2 yxjA_Bsu (descriptive): interaction -0.000 (CI +nan, +nan)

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
- SRP_Eco: Δ -0.029 (95% CI -0.038, +0.025); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.053 (95% CI -0.058, -0.049); 62 profiles / 2 series
- fluoride_Bce: Δ -0.058 (95% CI -0.069, -0.033); 323 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.035 (CI -0.045, -0.026)
- Q2 SRP_Eco: interaction +0.001 (CI -0.033, +0.043)

### P4_mfe_footprint
- CBAG4P_Cba: Δ -0.019 (95% CI -0.046, +0.004); 110 profiles / 1 series
- SRP_Eco: Δ -0.058 (95% CI -0.072, -0.044); 228 profiles / 2 series
- ZTP_Cbe: Δ +0.013 (95% CI +0.010, +0.014); 207 profiles / 5 series
- fluoride_Bce: Δ -0.059 (95% CI -0.071, -0.033); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.133 (95% CI +0.133, +0.133); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.016 (CI -0.011, +0.040)
- Q2 ZTP_Cbe: interaction +0.012 (CI +0.004, +0.021)
- Q2 SRP_Eco: interaction -0.003 (CI -0.020, +0.017)
- Q2 yxjA_Bsu (descriptive): interaction -0.005 (CI +nan, +nan)

### P0_eq_full
- CBAG4P_Cba: Δ -0.013 (95% CI -0.027, -0.001); 110 profiles / 1 series
- SRP_Eco: Δ +0.021 (95% CI -0.006, +0.053); 228 profiles / 2 series
- ZTP_Cbe: Δ +0.045 (95% CI +0.036, +0.052); 207 profiles / 5 series
- fluoride_Bce: Δ +0.069 (95% CI +0.040, +0.104); 323 profiles / 5 series
- yxjA_Bsu: Δ +0.101 (95% CI +0.101, +0.101); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction -0.063 (CI -0.085, -0.043)
- Q2 ZTP_Cbe: interaction -0.084 (CI -0.132, -0.040)
- Q2 SRP_Eco: interaction -0.034 (CI -0.094, +0.035)
- Q2 yxjA_Bsu (descriptive): interaction -0.106 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.000 (95% CI -0.004, +0.003); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.018 (95% CI -0.039, -0.005); 104 profiles / 2 series
- fluoride_Bce: Δ +0.000 (95% CI +0.000, +0.000); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.010 (CI -0.028, +0.052)
- Q2 SRP_Eco: interaction -0.002 (CI -0.006, +0.002)
- Q2 yxjA_Bsu (descriptive): interaction +0.000 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ +0.038 (95% CI +0.021, +0.052); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.029 (95% CI -0.042, -0.021); 104 profiles / 2 series
- fluoride_Bce: Δ +0.051 (95% CI +0.049, +0.057); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.046 (95% CI +0.046, +0.046); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.250 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.002 (CI -0.019, +0.019)
- Q2 SRP_Eco: interaction -0.005 (CI -0.032, +0.024)
- Q2 yxjA_Bsu (descriptive): interaction -0.136 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.032 (95% CI -0.044, -0.019); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.045 (95% CI -0.076, -0.021); 104 profiles / 2 series
- fluoride_Bce: Δ +0.001 (95% CI -0.005, +0.015); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.000 (95% CI +0.000, +0.000); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.015 (CI -0.046, +0.080)
- Q2 SRP_Eco: interaction -0.008 (CI -0.027, +0.014)
- Q2 yxjA_Bsu (descriptive): interaction -0.000 (CI +nan, +nan)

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
- SRP_Eco: Δ -0.045 (95% CI -0.069, -0.005); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.036 (95% CI -0.039, -0.032); 61 profiles / 2 series
- fluoride_Bce: Δ -0.030 (95% CI -0.040, -0.010); 266 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.024 (CI -0.035, -0.014)
- Q2 SRP_Eco: interaction -0.004 (CI -0.033, +0.036)

### P4_mfe_footprint
- SRP_Eco: Δ -0.043 (95% CI -0.055, -0.028); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.015 (95% CI +0.005, +0.022); 104 profiles / 2 series
- fluoride_Bce: Δ -0.030 (95% CI -0.039, -0.012); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.088 (95% CI +0.088, +0.088); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.004 (CI -0.017, +0.030)
- Q2 SRP_Eco: interaction -0.005 (CI -0.018, +0.010)
- Q2 yxjA_Bsu (descriptive): interaction -0.053 (CI +nan, +nan)

### P0_eq_full
- SRP_Eco: Δ +0.062 (95% CI +0.030, +0.114); 96 profiles / 1 series
- ZTP_Cbe: Δ +0.055 (95% CI +0.031, +0.070); 104 profiles / 2 series
- fluoride_Bce: Δ +0.104 (95% CI +0.068, +0.146); 266 profiles / 4 series
- yxjA_Bsu: Δ +0.043 (95% CI +0.043, +0.043); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **IMPROVEMENT** (3/4); sign-flip p = 0.125 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction -0.065 (CI -0.108, -0.022)
- Q2 SRP_Eco: interaction -0.041 (CI -0.093, +0.017)
- Q2 yxjA_Bsu (descriptive): interaction -0.166 (CI +nan, +nan)

Positive control (controls: eq_full − eq_footprint, Spearman): +0.087 (PASS)
