# E-003 structure benchmark — thermodynamic baseline (ViennaRNA 2.7.2, Turner 2004)

Reference structures: bpRNA TS0, bpRNA-new, PDB TS1/TS2 (SPOT-RNA splits), ArchiveII (<= 1000 nt).
'canonical' = canonical nested subset of reference pairs; 'all' = all reference pairs incl. pseudoknots and
non-canonical pairs (unreachable for nested secondary-structure predictors).
ORACLE = best of top-3 cluster centroids chosen using the reference (upper bound for 'alternatives contain the
answer'; not a deployable predictor).

RNAs per set: ArchiveII 3950, PDB_TS1 62, PDB_TS2 39, bpRNA_TS0 1288, bpRNA_new 5388

## Mean F1

|                            |   ORACLE_best_of_top3_clusters |   centroid |   cluster1 |   mea |   mfe |
|:---------------------------|-------------------------------:|-----------:|-----------:|------:|------:|
| ('all', 'ArchiveII')       |                          0.67  |      0.596 |      0.594 | 0.593 | 0.578 |
| ('all', 'PDB_TS1')         |                          0.662 |      0.601 |      0.607 | 0.609 | 0.611 |
| ('all', 'PDB_TS2')         |                          0.787 |      0.771 |      0.768 | 0.771 | 0.775 |
| ('all', 'bpRNA_TS0')       |                          0.569 |      0.51  |      0.504 | 0.504 | 0.492 |
| ('all', 'bpRNA_new')       |                          0.704 |      0.63  |      0.626 | 0.626 | 0.617 |
| ('canonical', 'ArchiveII') |                          0.674 |      0.599 |      0.597 | 0.596 | 0.58  |
| ('canonical', 'PDB_TS1')   |                          0.776 |      0.706 |      0.707 | 0.712 | 0.712 |
| ('canonical', 'PDB_TS2')   |                          0.893 |      0.886 |      0.88  | 0.884 | 0.887 |
| ('canonical', 'bpRNA_TS0') |                          0.592 |      0.53  |      0.523 | 0.523 | 0.509 |
| ('canonical', 'bpRNA_new') |                          0.704 |      0.631 |      0.627 | 0.626 | 0.617 |

## Mean MCC

|                            |   ORACLE_best_of_top3_clusters |   centroid |   cluster1 |   mea |   mfe |
|:---------------------------|-------------------------------:|-----------:|-----------:|------:|------:|
| ('all', 'ArchiveII')       |                          0.671 |      0.598 |      0.594 | 0.593 | 0.578 |
| ('all', 'PDB_TS1')         |                          0.677 |      0.614 |      0.615 | 0.617 | 0.618 |
| ('all', 'PDB_TS2')         |                          0.799 |      0.784 |      0.78  | 0.783 | 0.786 |
| ('all', 'bpRNA_TS0')       |                          0.577 |      0.517 |      0.511 | 0.511 | 0.499 |
| ('all', 'bpRNA_new')       |                          0.711 |      0.637 |      0.633 | 0.632 | 0.624 |
| ('canonical', 'ArchiveII') |                          0.675 |      0.601 |      0.598 | 0.597 | 0.581 |
| ('canonical', 'PDB_TS1')   |                          0.777 |      0.709 |      0.708 | 0.713 | 0.712 |
| ('canonical', 'PDB_TS2')   |                          0.893 |      0.887 |      0.881 | 0.885 | 0.888 |
| ('canonical', 'bpRNA_TS0') |                          0.603 |      0.54  |      0.534 | 0.534 | 0.521 |
| ('canonical', 'bpRNA_new') |                          0.711 |      0.637 |      0.633 | 0.633 | 0.625 |

## Paired differences (canonical reference), 95% bootstrap CI (ArchiveII resampled by family)

| set | MEA − MFE | centroid − MFE | cluster1 − MFE | ORACLE top-3 − MFE |
|---|---|---|---|---|
| ArchiveII | +0.016 (+0.003, +0.027) | +0.019 (+0.006, +0.035) | +0.017 (+0.003, +0.031) | +0.094 (+0.075, +0.110) |
| PDB_TS1 | +0.000 (-0.031, +0.028) | -0.006 (-0.031, +0.013) | -0.005 (-0.038, +0.028) | +0.064 (+0.031, +0.103) |
| PDB_TS2 | -0.004 (-0.010, +0.001) | -0.001 (-0.011, +0.010) | -0.007 (-0.013, -0.002) | +0.006 (-0.005, +0.019) |
| bpRNA_TS0 | +0.013 (+0.008, +0.018) | +0.020 (+0.015, +0.026) | +0.014 (+0.008, +0.020) | +0.082 (+0.074, +0.091) |
| bpRNA_new | +0.009 (+0.006, +0.012) | +0.014 (+0.010, +0.017) | +0.010 (+0.007, +0.013) | +0.087 (+0.083, +0.092) |

## Per-nucleotide paired/unpaired Brier score (lower is better; canonical reference)

| set       |   brier_paired_prob |   brier_mfe_binary |
|:----------|--------------------:|-------------------:|
| ArchiveII |              0.1725 |             0.2361 |
| PDB_TS1   |              0.1412 |             0.1814 |
| PDB_TS2   |              0.079  |             0.0846 |
| bpRNA_TS0 |              0.2341 |             0.3012 |
| bpRNA_new |              0.1851 |             0.2408 |

## Base-pair probability reliability (pairs with p >= 0.01, all sets pooled; canonical reference)

|   bin |   mean_predicted_p |   observed_fraction_in_reference |   n_pairs |
|------:|-------------------:|---------------------------------:|----------:|
|     0 |              0.035 |                            0.044 |    751912 |
|     1 |              0.143 |                            0.107 |    149732 |
|     2 |              0.247 |                            0.156 |     81527 |
|     3 |              0.348 |                            0.184 |     57163 |
|     4 |              0.449 |                            0.224 |     48727 |
|     5 |              0.549 |                            0.282 |     42218 |
|     6 |              0.65  |                            0.315 |     41710 |
|     7 |              0.751 |                            0.384 |     44586 |
|     8 |              0.852 |                            0.466 |     58543 |
|     9 |              0.977 |                            0.715 |    233051 |

Interpretation: predicted pair probabilities are over-confident — pairs predicted with high probability are
present in the reference less often than predicted. Probabilities are Boltzmann probabilities under the
Turner 2004 model, not calibrated probabilities of being correct.
