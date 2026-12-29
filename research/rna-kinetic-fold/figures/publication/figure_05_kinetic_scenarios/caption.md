**Figure 5. Reversible opening, competition and kinetic trapping in the rnakf cotranscriptional engine (designed
sequences; simulated).** Each panel shows the simulated occupancy (solid) of states carrying the early "local"
pairing (blue) or a competing "alternative" pairing (orange), and the equilibrium probability of each in the final
molecule (dashed). Grey: transcription in progress (constant 50 nt/s). Signatures are register-independent (≥ 60 % of
the 5' segment paired anywhere in the partner region). **S1** a GC-rich local hairpin persists after a weak
downstream complement appears. **S2** a weak AU hairpin is displaced within ~0.1 s once a strong long-range partner
emerges. **S3** a wobble-containing local helix and a more stable Watson-Crick partner with no toehold: the
alternative dominates at equilibrium (0.99) but reaches only 0.02 one second after transcription and takes ~20 s to
reach half occupancy — favourability and accessibility differ. **S4** a moderate hairpin far from the 3' end (outside
the refolding window) is captured via partial opening and strand displacement (toehold + arm); without
partial-opening/displacement candidates the capture at the end of transcription is 0.0 instead of 0.3 (test
`test_s4_...`). **S5** a bistable switch relaxes from 100/0 to a coexisting 80/20 ensemble matching equilibrium.
**S6** an exon-1 segment first pairs with an intronic complement; after intron removal (vertical line) the exon-1–
exon-2 interaction forms. Straight segments between snapshots are interpolation; relaxation phases are sampled at 12
log-spaced times. Absolute time scales scale with the attempt frequency k0 (2×10^5 s⁻¹), which is not identifiable
from available data; only orderings and qualitative regimes should be interpreted. These are model-behaviour checks,
not experimental observations. Source data: `source_data.csv`; script: `generate_figure.py`.
