"""AUD-004: diagnose 'unbalanced brackets' in cluster_samples for a random 3000-nt sequence (seed 0)."""
import random, numpy as np
from collections import Counter
from rnakf.folding.thermo import ThermoConfig, make_fold_compound, sample_structures
from rnakf.folding.structure_utils import pairs_from_db
from rnakf.ensembles import clustering as C
random.seed(0)
seq = "".join(random.choice("ACGU") for _ in range(3000))
cfg = ThermoConfig(); fc = make_fold_compound(seq, cfg)
_, mfe = fc.mfe(); fc.exp_params_rescale(mfe); fc.pf()
S = sample_structures(fc, 1000, 1)
print("samples", len(S), "lengths", Counter(len(s) for s in S))
bad = 0
for s in S:
    try: pairs_from_db(s)
    except ValueError: bad += 1
print("unparseable samples", bad)
X, inv = C._indicator_matrix(S)
print("X dtype", X.dtype, "shape", X.shape, "max entry", X.max())
freq = np.asarray(X.mean(axis=0)).ravel()
pairs = [inv[k] for k in np.where(freq > 0.5)[0]]
used = Counter(x for p in pairs for x in p)
print("whole-set majority pairs", len(pairs), "nucleotides used twice", [k for k, v in used.items() if v > 1][:5])
try:
    C.cluster_samples(S, 6)
    print("cluster_samples OK")
except Exception as e:
    print("cluster_samples FAILED:", e)
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
sizes = np.asarray(X.sum(axis=1)).ravel()
D = sizes[:, None] + sizes[None, :] - 2 * (X @ X.T).toarray()
D = np.maximum(D, 0); np.fill_diagonal(D, 0)
Z = linkage(squareform(D, checks=False), method="average")
for k in range(2, 7):
    lab = fcluster(Z, k, criterion="maxclust") - 1
    for c in set(lab):
        Xc = X[lab == c]
        f_sparse = np.asarray(Xc.mean(axis=0)).ravel()
        f_dense = Xc.toarray().mean(axis=0)
        ps = [inv[i] for i in np.where(f_sparse > 0.5)[0]]
        u = Counter(x for p in ps for x in p)
        dup = [x for x, v in u.items() if v > 1]
        if dup or not np.allclose(f_sparse, f_dense):
            print(f"k={k} cluster {c} size {Xc.shape[0]}: dup nts {dup[:4]}, sparse==dense {np.allclose(f_sparse, f_dense)}, max f {f_sparse.max()}")
