# E-004 cotranscriptional probing benchmark v2 — results

Pre-registered analysis (benchmark_preregistration_v2.md). Δ = candidate − max(eq_full, eq_footprint).
Group estimate = mean of series means; 95% CI = block bootstrap within series (block 30 lengths).

## Mean Spearman by group (shift 0)

|                             |   D1_states_boltzmann |   H1_macrostate |   K0_kinetic_dwell0 |   K_kinetic |   P0_eq_full |   P1_eq_footprint |   P4_mfe_footprint |
|:----------------------------|----------------------:|----------------:|--------------------:|------------:|-------------:|------------------:|-------------------:|
| ('control', 'yxjA_Bsu')     |                 0.104 |           0.262 |               0.104 |       0.104 |        0.134 |             0.15  |              0.132 |
| ('primary', 'CBAG4P_Cba')   |                 0.594 |           0.441 |               0.607 |       0.594 |        0.217 |             0.423 |              0.594 |
| ('primary', 'SRP_Eco')      |                 0.358 |           0.282 |               0.29  |       0.358 |        0.331 |             0.252 |              0.423 |
| ('primary', 'ZTP_Cbe')      |                 0.484 |           0.483 |               0.387 |       0.484 |        0.553 |             0.534 |              0.53  |
| ('primary', 'fluoride_Bce') |                 0.393 |           0.5   |               0.386 |       0.393 |        0.477 |             0.399 |              0.384 |

Replicate split-half noise ceiling (mean Spearman):

|                         |   split_half_spearman |
|:------------------------|----------------------:|
| ('control', 'yxjA_Bsu') |                 0.518 |
| ('primary', 'ZTP_Cbe')  |                 0.914 |

## Metric spearman, SHAPE-Seq shift 0 (primary)

### K_kinetic
- CBAG4P_Cba: Δ +0.163 (95% CI +0.163, +0.163); 5 profiles / 1 series
- SRP_Eco: Δ +0.002 (95% CI +0.002, +0.002); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.069 (95% CI -0.069, -0.069); 1 profiles / 1 series
- fluoride_Bce: Δ -0.150 (95% CI -0.150, -0.150); 5 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.562 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ +0.017 (95% CI +0.017, +0.017); 6 profiles / 1 series
- SRP_Eco: Δ -0.075 (95% CI -0.075, -0.075); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.070 (95% CI -0.070, -0.070); 1 profiles / 1 series
- fluoride_Bce: Δ -0.032 (95% CI -0.032, -0.032); 6 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.938 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ +0.170 (95% CI +0.170, +0.170); 4 profiles / 1 series
- SRP_Eco: Δ -0.067 (95% CI -0.067, -0.067); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.166 (95% CI -0.166, -0.166); 1 profiles / 1 series
- fluoride_Bce: Δ -0.164 (95% CI -0.164, -0.164); 4 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.750 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ +0.163 (95% CI +0.163, +0.163); 5 profiles / 1 series
- SRP_Eco: Δ +0.002 (95% CI +0.002, +0.002); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.069 (95% CI -0.069, -0.069); 1 profiles / 1 series
- fluoride_Bce: Δ -0.150 (95% CI -0.150, -0.150); 5 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (1/4); sign-flip p = 0.562 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### P4_mfe_footprint
- CBAG4P_Cba: Δ +0.163 (95% CI +0.163, +0.163); 5 profiles / 1 series
- SRP_Eco: Δ +0.066 (95% CI +0.066, +0.066); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.023 (95% CI -0.023, -0.023); 1 profiles / 1 series
- fluoride_Bce: Δ -0.160 (95% CI -0.160, -0.160); 5 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (2/4); sign-flip p = 0.438 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

## Metric spearman, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### H1_macrostate
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### K0_kinetic_dwell0
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### D1_states_boltzmann
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### P4_mfe_footprint
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 0 (secondary/sensitivity)

### K_kinetic
- CBAG4P_Cba: Δ -0.050 (95% CI -0.050, -0.050); 6 profiles / 1 series
- SRP_Eco: Δ -0.041 (95% CI -0.041, -0.041); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.093 (95% CI -0.093, -0.093); 1 profiles / 1 series
- fluoride_Bce: Δ -0.160 (95% CI -0.160, -0.160); 6 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### H1_macrostate
- CBAG4P_Cba: Δ +0.007 (95% CI +0.007, +0.007); 6 profiles / 1 series
- SRP_Eco: Δ -0.050 (95% CI -0.050, -0.050); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.083 (95% CI -0.083, -0.083); 1 profiles / 1 series
- fluoride_Bce: Δ -0.004 (95% CI -0.004, -0.004); 6 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 0.875 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### K0_kinetic_dwell0
- CBAG4P_Cba: Δ -0.092 (95% CI -0.092, -0.092); 6 profiles / 1 series
- SRP_Eco: Δ -0.144 (95% CI -0.144, -0.144); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.176 (95% CI -0.176, -0.176); 1 profiles / 1 series
- fluoride_Bce: Δ -0.203 (95% CI -0.203, -0.203); 6 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### D1_states_boltzmann
- CBAG4P_Cba: Δ -0.050 (95% CI -0.050, -0.050); 6 profiles / 1 series
- SRP_Eco: Δ -0.041 (95% CI -0.041, -0.041); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.093 (95% CI -0.093, -0.093); 1 profiles / 1 series
- fluoride_Bce: Δ -0.160 (95% CI -0.160, -0.160); 6 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### P4_mfe_footprint
- CBAG4P_Cba: Δ -0.050 (95% CI -0.050, -0.050); 6 profiles / 1 series
- SRP_Eco: Δ -0.021 (95% CI -0.021, -0.021); 6 profiles / 1 series
- ZTP_Cbe: Δ -0.065 (95% CI -0.065, -0.065); 1 profiles / 1 series
- fluoride_Bce: Δ -0.186 (95% CI -0.186, -0.186); 6 profiles / 1 series
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = 1.000 (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

## Metric auroc, SHAPE-Seq shift 1 (secondary/sensitivity)

### K_kinetic
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### H1_macrostate
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### K0_kinetic_dwell0
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### D1_states_boltzmann
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

### P4_mfe_footprint
- decision (≥3/4 core groups Δ≥0.03 & CI>0, yxjA same sign): **no demonstrated improvement** (0/4); sign-flip p = nan (min attainable 1/16)
- Q2 yxjA_Bsu (descriptive): interaction +nan (CI +nan, +nan)

Positive control (controls: eq_full − eq_footprint, Spearman): -0.015 (FAIL)
