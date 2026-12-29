import faulthandler, sys; faulthandler.enable()
from rnakf.folding.thermo import *
from rnakf.ensembles.clustering import cluster_samples
seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC"
print("fold", flush=True); eq = fold_equilibrium(seq)
print("sample", flush=True); s = sample_structures(eq["fold_compound"], 200, 1)
print("cluster", flush=True); c = cluster_samples(s)
print("layout", flush=True); layout_coordinates(eq["mfe"]["structure"])
print("done", len(c))
