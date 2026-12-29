# E-013 pre-registration — does the race between polymerase speed and folding speed predict known final structures?

Written 2026-10-25 BEFORE any kinetic prediction was computed on reference structures. Requested by the user
(clarification after E-012: the intended question is whether polymerase speed vs RNA folding speed predicts the
final, actual fold). Engine: rnakf 0.2.0 kinetic engine (frozen at the commit containing this file).

## Question
For RNAs with known (reference) secondary structures, does simulating cotranscriptional folding at a realistic
polymerase speed, followed by relaxation, recover the known structure better than equilibrium folding (MFE / MEA)?
Secondary: is any advantage concentrated in RNAs whose cotranscriptional state is separated from the MFE by a barrier
that cannot be crossed within the relaxation window ("kinetically trapped" regime)?

## Data (reference structures from E-003; canonical nested reference pairs)
RNAs of 30-200 nt (runtime). PDB TS1 + TS2: all eligible. bpRNA TS0: 200 sampled at random. ArchiveII: 200 sampled at
random. Sampling seed 20261025. Unit: RNA (ArchiveII bootstrap by family).

## Simulation
Polymerase speed v = 40 nt/s (default; typical of Pol II and E. coli RNAP in vivo); sensitivity v = 10 and 200 nt/s.
Exit offset 15 nt, no pauses, termination dwell 0, post-transcription relaxation 60 s (12 log-spaced snapshots with
candidate refresh), k0 2e5 s^-1, max_states 30, findpath width 16 (engine defaults). Folding speed is therefore set by
the Turner energy landscape through findpath barriers and k0; k0 is not identifiable (stated limitation).

## Predictors (base-pair F1 against the reference)
- MFE (equilibrium), MEA (equilibrium, gamma 1).
- K_top: most occupied kinetic structure at the end of relaxation.
- K_pp: structure of pairs with kinetic pair probability > 0.5 at the end of relaxation.

## Regime metric
For each RNA at v = 40: barrier B = findpath saddle(K_top -> MFE) − E(K_top) (0 if K_top = MFE); crossing time
tau = 1/(k0 exp(−B/RT)). "Trapped" if K_top ≠ MFE and tau > 60 s; "equilibrated" otherwise.

## Decision rules
Primary: K_top − MFE F1 > +0.01 with 95 % CI > 0 in ≥ 2 of the 3 datasets at v = 40 → "kinetic folding improves
prediction of known structures". Otherwise "no demonstrated improvement".
Regime: within the trapped subset (pooled over datasets), K_top − MFE F1 > 0 with CI > 0 → "trapped cotranscriptional
states match known structures better than MFE"; CI < 0 → "trapping predicted by the model is not supported by known
structures".
Speed: report K_top − MFE at v = 10, 40, 200 (descriptive; direction of change with speed).

## Limitations stated in advance
Many reference structures come from refolded RNA or comparative analysis (biased toward equilibrium); length ≤ 200 nt;
k0 unidentifiable; one speed per RNA regardless of organism.
