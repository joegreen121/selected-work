"""AUD-004: how often does cluster_samples raise for random sequences (current sparse code)?"""
import random, sys
from rnakf.folding.thermo import ThermoConfig, make_fold_compound, sample_structures
from rnakf.ensembles.clustering import cluster_samples
n, trials = int(sys.argv[1]), int(sys.argv[2])
fails = 0
for t in range(trials):
    random.seed(1000 + t)
    seq = "".join(random.choice("ACGU") for _ in range(n))
    fc = make_fold_compound(seq, ThermoConfig()); _, e = fc.mfe(); fc.exp_params_rescale(e); fc.pf()
    try:
        cluster_samples(sample_structures(fc, 1000, 1), 6)
    except ValueError:
        fails += 1
print(f"n={n}: {fails}/{trials} random sequences raise in cluster_samples")
