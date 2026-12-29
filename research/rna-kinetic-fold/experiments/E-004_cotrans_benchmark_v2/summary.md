# E-004 cotranscriptional probing benchmark v2 — results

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
- CBAG4P_Cba: Δ -0.012 (95% CI -0.041, +0.019); 109 profiles / 1 series
- SRP_Eco: Δ -0.065 (95% CI -0.086, -0.042); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.097 (95% CI -0.118, -0.073); 207 profiles / 5 series
- fluoride_Bce: Δ -0.094 (95% CI -0.139, -0.056); 317 profiles / 5 series
- yxjA_Bsu: Δ -0.212 (95% CI -0.212, -0.212); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.088 (CI +0.036, +0.145)
- Q2 ZTP_Cbe: interaction +0.161 (CI +0.080, +0.234)
- Q2 SRP_Eco: interaction +0.012 (CI -0.028, +0.055)
- Q2 yxjA_Bsu (descriptive): interaction +0.111 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.022 (95% CI -0.031, -0.010); 110 profiles / 1 series
- SRP_Eco: Δ -0.042 (95% CI -0.072, -0.013); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.098 (95% CI -0.110, -0.081); 207 profiles / 5 series
- fluoride_Bce: Δ -0.066 (95% CI -0.093, -0.043); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.136 (95% CI -0.136, -0.136); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.069 (CI +0.011, +0.144)
- Q2 ZTP_Cbe: interaction +0.133 (CI +0.080, +0.195)
- Q2 SRP_Eco: interaction +0.021 (CI -0.043, +0.074)
- Q2 yxjA_Bsu (descriptive): interaction -0.166 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.015 (95% CI -0.029, -0.004); 108 profiles / 1 series
- SRP_Eco: Δ -0.095 (95% CI -0.116, -0.072); 223 profiles / 2 series
- ZTP_Cbe: Δ -0.153 (95% CI -0.178, -0.123); 206 profiles / 5 series
- fluoride_Bce: Δ -0.082 (95% CI -0.117, -0.049); 312 profiles / 5 series
- yxjA_Bsu: Δ -0.212 (95% CI -0.212, -0.212); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.101 (CI +0.046, +0.166)
- Q2 ZTP_Cbe: interaction +0.187 (CI +0.046, +0.299)
- Q2 SRP_Eco: interaction -0.005 (CI -0.043, +0.038)
- Q2 yxjA_Bsu (descriptive): interaction +0.111 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ -0.003 (95% CI -0.041, +0.044); 109 profiles / 1 series
- SRP_Eco: Δ -0.066 (95% CI -0.086, -0.045); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.080 (95% CI -0.095, -0.063); 207 profiles / 5 series
- fluoride_Bce: Δ -0.094 (95% CI -0.139, -0.055); 317 profiles / 5 series
- yxjA_Bsu: Δ -0.212 (95% CI -0.212, -0.212); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.086 (CI +0.038, +0.144)
- Q2 ZTP_Cbe: interaction +0.141 (CI +0.074, +0.226)
- Q2 SRP_Eco: interaction +0.017 (CI -0.022, +0.060)
- Q2 yxjA_Bsu (descriptive): interaction +0.111 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.128 (95% CI -0.129, -0.128); 59 profiles / 1 series
- ZTP_Cbe: Δ -0.053 (95% CI -0.091, -0.024); 59 profiles / 2 series
- fluoride_Bce: Δ -0.154 (95% CI -0.181, -0.124); 322 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.200 (CI +0.089, +0.325)
- Q2 SRP_Eco: interaction +0.022 (CI -0.006, +0.051)

### P4_mfe_footprint
- CBAG4P_Cba: Δ +0.009 (95% CI -0.035, +0.058); 109 profiles / 1 series
- SRP_Eco: Δ -0.118 (95% CI -0.152, -0.087); 224 profiles / 2 series
- ZTP_Cbe: Δ -0.029 (95% CI -0.044, -0.016); 207 profiles / 5 series
- fluoride_Bce: Δ -0.155 (95% CI -0.181, -0.125); 317 profiles / 5 series
- yxjA_Bsu: Δ -0.042 (95% CI -0.042, -0.042); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.120 (CI +0.065, +0.180)
- Q2 ZTP_Cbe: interaction +0.168 (CI +0.095, +0.240)
- Q2 SRP_Eco: interaction +0.021 (CI -0.043, +0.070)
- Q2 yxjA_Bsu (descriptive): interaction +0.041 (CI +nan, +nan)

## Metric spearman, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.116 (95% CI -0.141, -0.108); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.121 (95% CI -0.164, -0.062); 104 profiles / 2 series
- fluoride_Bce: Δ -0.149 (95% CI -0.209, -0.094); 264 profiles / 4 series
- yxjA_Bsu: Δ -0.100 (95% CI -0.100, -0.100); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.123 (CI +0.011, +0.221)
- Q2 SRP_Eco: interaction +0.027 (CI -0.000, +0.050)
- Q2 yxjA_Bsu (descriptive): interaction +0.262 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ -0.097 (95% CI -0.199, -0.036); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.156 (95% CI -0.184, -0.114); 104 profiles / 2 series
- fluoride_Bce: Δ -0.093 (95% CI -0.140, -0.050); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.071 (95% CI -0.071, -0.071); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.114 (CI +0.054, +0.174)
- Q2 SRP_Eco: interaction +0.015 (CI -0.092, +0.109)
- Q2 yxjA_Bsu (descriptive): interaction -0.027 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.160 (95% CI -0.173, -0.151); 91 profiles / 1 series
- ZTP_Cbe: Δ -0.128 (95% CI -0.184, -0.056); 104 profiles / 2 series
- fluoride_Bce: Δ -0.135 (95% CI -0.187, -0.085); 260 profiles / 4 series
- yxjA_Bsu: Δ -0.099 (95% CI -0.099, -0.099); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.157 (CI +0.002, +0.281)
- Q2 SRP_Eco: interaction +0.003 (CI -0.037, +0.037)
- Q2 yxjA_Bsu (descriptive): interaction +0.262 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ -0.118 (95% CI -0.141, -0.105); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.100 (95% CI -0.128, -0.058); 104 profiles / 2 series
- fluoride_Bce: Δ -0.149 (95% CI -0.208, -0.095); 264 profiles / 4 series
- yxjA_Bsu: Δ -0.100 (95% CI -0.100, -0.100); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.103 (CI +0.025, +0.189)
- Q2 SRP_Eco: interaction +0.030 (CI -0.002, +0.054)
- Q2 yxjA_Bsu (descriptive): interaction +0.262 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.175 (95% CI -0.190, -0.161); 59 profiles / 1 series
- ZTP_Cbe: Δ -0.076 (95% CI -0.118, -0.044); 58 profiles / 2 series
- fluoride_Bce: Δ -0.177 (95% CI -0.220, -0.130); 265 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.113 (CI -0.002, +0.242)
- Q2 SRP_Eco: interaction +0.020 (CI -0.012, +0.052)

### P4_mfe_footprint
- SRP_Eco: Δ -0.157 (95% CI -0.209, -0.120); 92 profiles / 1 series
- ZTP_Cbe: Δ -0.053 (95% CI -0.071, -0.029); 104 profiles / 2 series
- fluoride_Bce: Δ -0.176 (95% CI -0.221, -0.129); 264 profiles / 4 series
- yxjA_Bsu: Δ -0.028 (95% CI -0.028, -0.028); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.109 (CI +0.061, +0.177)
- Q2 SRP_Eco: interaction +0.023 (CI -0.042, +0.077)
- Q2 yxjA_Bsu (descriptive): interaction +0.068 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 0 (secondary/sensitivity)

### K_kinetic
- CBAG4P_Cba: Δ -0.027 (95% CI -0.058, -0.003); 110 profiles / 1 series
- SRP_Eco: Δ -0.049 (95% CI -0.064, -0.034); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.080 (95% CI -0.093, -0.065); 207 profiles / 5 series
- fluoride_Bce: Δ -0.086 (95% CI -0.118, -0.061); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.165 (95% CI -0.165, -0.165); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.044 (CI +0.005, +0.085)
- Q2 ZTP_Cbe: interaction +0.080 (CI +0.030, +0.123)
- Q2 SRP_Eco: interaction +0.012 (CI -0.023, +0.041)
- Q2 yxjA_Bsu (descriptive): interaction +0.048 (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ -0.026 (95% CI -0.062, -0.002); 110 profiles / 1 series
- SRP_Eco: Δ -0.023 (95% CI -0.040, -0.009); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.072 (95% CI -0.081, -0.057); 207 profiles / 5 series
- fluoride_Bce: Δ -0.051 (95% CI -0.074, -0.033); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.085 (95% CI -0.085, -0.085); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.025 (CI -0.024, +0.076)
- Q2 ZTP_Cbe: interaction +0.067 (CI +0.029, +0.107)
- Q2 SRP_Eco: interaction +0.014 (CI -0.024, +0.043)
- Q2 yxjA_Bsu (descriptive): interaction -0.087 (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.045 (95% CI -0.092, -0.013); 110 profiles / 1 series
- SRP_Eco: Δ -0.071 (95% CI -0.090, -0.051); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.127 (95% CI -0.145, -0.107); 207 profiles / 5 series
- fluoride_Bce: Δ -0.086 (95% CI -0.109, -0.065); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.165 (95% CI -0.165, -0.165); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.043 (CI -0.015, +0.098)
- Q2 ZTP_Cbe: interaction +0.084 (CI -0.000, +0.158)
- Q2 SRP_Eco: interaction +0.008 (CI -0.029, +0.038)
- Q2 yxjA_Bsu (descriptive): interaction +0.048 (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ -0.019 (95% CI -0.034, -0.001); 110 profiles / 1 series
- SRP_Eco: Δ -0.050 (95% CI -0.068, -0.037); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.069 (95% CI -0.080, -0.058); 207 profiles / 5 series
- fluoride_Bce: Δ -0.086 (95% CI -0.118, -0.061); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.165 (95% CI -0.165, -0.165); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.044 (CI +0.022, +0.067)
- Q2 ZTP_Cbe: interaction +0.066 (CI +0.015, +0.114)
- Q2 SRP_Eco: interaction +0.014 (CI -0.028, +0.046)
- Q2 yxjA_Bsu (descriptive): interaction +0.048 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.110 (95% CI -0.140, -0.062); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.113 (95% CI -0.145, -0.089); 62 profiles / 2 series
- fluoride_Bce: Δ -0.143 (95% CI -0.160, -0.124); 323 profiles / 5 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.060 (CI -0.012, +0.137)
- Q2 SRP_Eco: interaction +0.015 (CI -0.042, +0.062)

### P4_mfe_footprint
- CBAG4P_Cba: Δ -0.038 (95% CI -0.052, -0.027); 110 profiles / 1 series
- SRP_Eco: Δ -0.108 (95% CI -0.132, -0.084); 228 profiles / 2 series
- ZTP_Cbe: Δ -0.056 (95% CI -0.066, -0.047); 207 profiles / 5 series
- fluoride_Bce: Δ -0.144 (95% CI -0.161, -0.126); 323 profiles / 5 series
- yxjA_Bsu: Δ -0.031 (95% CI -0.031, -0.031); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 CBAG4P_Cba: interaction +0.060 (CI +0.037, +0.079)
- Q2 ZTP_Cbe: interaction +0.079 (CI +0.030, +0.124)
- Q2 SRP_Eco: interaction +0.011 (CI -0.040, +0.053)
- Q2 yxjA_Bsu (descriptive): interaction +0.043 (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- SRP_Eco: Δ -0.092 (95% CI -0.123, -0.073); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.101 (95% CI -0.124, -0.062); 104 profiles / 2 series
- fluoride_Bce: Δ -0.120 (95% CI -0.153, -0.094); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.095 (95% CI -0.095, -0.095); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.064 (CI +0.003, +0.124)
- Q2 SRP_Eco: interaction +0.017 (CI -0.022, +0.055)
- Q2 yxjA_Bsu (descriptive): interaction +0.119 (CI +nan, +nan)

### H1_macrostate
- SRP_Eco: Δ -0.055 (95% CI -0.105, -0.024); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.112 (95% CI -0.134, -0.079); 104 profiles / 2 series
- fluoride_Bce: Δ -0.069 (95% CI -0.101, -0.040); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.049 (95% CI -0.049, -0.049); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.056 (CI +0.015, +0.098)
- Q2 SRP_Eco: interaction +0.014 (CI -0.046, +0.075)
- Q2 yxjA_Bsu (descriptive): interaction -0.017 (CI +nan, +nan)

### K0_kinetic_dwell0
- SRP_Eco: Δ -0.124 (95% CI -0.170, -0.097); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.128 (95% CI -0.161, -0.079); 104 profiles / 2 series
- fluoride_Bce: Δ -0.119 (95% CI -0.142, -0.095); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.095 (95% CI -0.095, -0.095); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.070 (CI -0.020, +0.151)
- Q2 SRP_Eco: interaction +0.011 (CI -0.042, +0.067)
- Q2 yxjA_Bsu (descriptive): interaction +0.119 (CI +nan, +nan)

### D1_states_boltzmann
- SRP_Eco: Δ -0.092 (95% CI -0.126, -0.068); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.083 (95% CI -0.108, -0.058); 104 profiles / 2 series
- fluoride_Bce: Δ -0.120 (95% CI -0.153, -0.091); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.095 (95% CI -0.095, -0.095); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.054 (CI +0.014, +0.096)
- Q2 SRP_Eco: interaction +0.019 (CI -0.027, +0.059)
- Q2 yxjA_Bsu (descriptive): interaction +0.119 (CI +nan, +nan)

### P3_drtransformer
- SRP_Eco: Δ -0.151 (95% CI -0.197, -0.105); 63 profiles / 1 series
- ZTP_Cbe: Δ -0.119 (95% CI -0.151, -0.095); 61 profiles / 2 series
- fluoride_Bce: Δ -0.150 (95% CI -0.170, -0.129); 266 profiles / 4 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.030 (CI -0.032, +0.096)
- Q2 SRP_Eco: interaction +0.013 (CI -0.056, +0.081)

### P4_mfe_footprint
- SRP_Eco: Δ -0.135 (95% CI -0.181, -0.098); 96 profiles / 1 series
- ZTP_Cbe: Δ -0.068 (95% CI -0.087, -0.052); 104 profiles / 2 series
- fluoride_Bce: Δ -0.150 (95% CI -0.169, -0.129); 266 profiles / 4 series
- yxjA_Bsu: Δ -0.007 (95% CI -0.007, -0.007); 3 profiles / 3 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 ZTP_Cbe: interaction +0.058 (CI +0.030, +0.088)
- Q2 SRP_Eco: interaction +0.014 (CI -0.039, +0.062)
- Q2 yxjA_Bsu (descriptive): interaction +0.066 (CI +nan, +nan)

Positive control (controls: eq_full − eq_footprint, Spearman): +0.087 (PASS)
