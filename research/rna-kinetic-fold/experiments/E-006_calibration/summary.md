# E-006 probability calibration

Fit on bpRNA TR0 (3000 RNAs <= 500 nt), method selected on VL0 (1286 RNAs), evaluated on held-out sets (no refitting).

## pair-level (selected on VL0: **isotonic**)

| set | Brier raw | Brier cal | log-loss raw | log-loss cal | ECE raw | ECE cal | n |
|---|---|---|---|---|---|---|---|
| ArchiveII | 0.1356 | 0.1142 | 0.4791 | 0.3723 | 0.1024 | 0.0506 | 816176 |
| PDB_TS1 | 0.1227 | 0.1308 | 0.4442 | 0.4196 | 0.0807 | 0.1058 | 3534 |
| PDB_TS2 | 0.0715 | 0.1283 | 0.2776 | 0.4039 | 0.0384 | 0.1797 | 1182 |
| bpRNA_TS0 | 0.1548 | 0.1011 | 0.5964 | 0.3319 | 0.1457 | 0.0059 | 160072 |
| bpRNA_new | 0.1329 | 0.1049 | 0.4875 | 0.3413 | 0.1107 | 0.0342 | 528205 |

## nucleotide-level (selected on VL0: **isotonic**)

| set | Brier raw | Brier cal | log-loss raw | log-loss cal | ECE raw | ECE cal | n |
|---|---|---|---|---|---|---|---|
| ArchiveII | 0.1900 | 0.1786 | 0.7031 | 0.5338 | 0.1399 | 0.1115 | 801143 |
| PDB_TS1 | 0.1408 | 0.1603 | 0.5345 | 0.4937 | 0.0941 | 0.1565 | 4656 |
| PDB_TS2 | 0.0759 | 0.1215 | 0.3196 | 0.3991 | 0.0512 | 0.1820 | 1999 |
| bpRNA_TS0 | 0.2472 | 0.1745 | 1.0122 | 0.5201 | 0.2264 | 0.0058 | 173792 |
| bpRNA_new | 0.2001 | 0.1599 | 0.7782 | 0.4839 | 0.1704 | 0.0456 | 592254 |

Calibrated values estimate the probability that a pair (or pairing state) is in the reference structure
for RNAs resembling bpRNA. They are applied as a monotone map for display; they are not a thermodynamic
ensemble and need not sum consistently across a row of the pair matrix.
