# Agent 11: unresolved questions (2026-10-16)

1. Do failed ViennaRNA stochastic backtracks (`[ERROR] backtracking failed for qm 2`) return partial structures inside
   the sample list, or are they dropped? If they are returned, the samples and cluster fractions are biased for long
   RNAs (AUD-004 L2).
2. Does `sc_add_SHAPE_deigan` treat negative reactivities as missing (zero pseudo-energy)? If so, the pipeline's
   coverage warning overcounts the observed positions (AUD-004 L1).
3. Is the 4-job cap check race in `submit_kinetic` reachable in practice? A 12-way flood did not get past it.
