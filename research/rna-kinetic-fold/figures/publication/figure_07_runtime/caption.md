**Figure 7. Computational cost (single process; Intel i9-10885H, Windows 11).** Median wall time (points: individual
random sequences) of the equilibrium pipeline (MFE, partition function, ≤ 500 samples, clustering, layouts) and of one
realisation of the kinetic engine (v0.2 defaults) versus RNA length. Equilibrium: 0.04 s at 50 nt to ~135 s at 3,000 nt
(roughly cubic). Kinetic engine: ~2 s at 50 nt to ~160 s at 400 nt per timing realisation; the kinetic explorer's
default of three realisations therefore takes ~8 min near its 400-nt limit. Source data: source_data.csv.
