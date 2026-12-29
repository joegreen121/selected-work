"""AUD-002: does _refresh stop generating candidates when occupied states >= max_states? (Agent 09, read-only)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, RNA
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).resolve().parent / "frozen_213bc13" / "src"))
from rnakf.kinetics.cotrans import KineticConfig, grow
meta = pd.read_csv(ROOT / "data/benchmarks/cotrans_probing_v2/profiles_meta.csv")
for construct, Fm in (("ZTPRSW", 18), ("SRPECLI", 14), ("FLUORSW", 14)):
    g = meta[meta.construct == construct]
    lead = g.five_prime_leader.dropna().iloc[0] if g.five_prime_leader.notna().any() else ""
    mol = lead + max(g.sequence, key=len)
    times = np.maximum((np.arange(1, len(mol) + 1) - len(lead) + Fm) / 15.0, 0)
    for prune in (0.01, 1e-4):
        rec = []
        def cb(m, states, p, E):
            occ = int((p > 0).sum()); mfe = E.mfe()
            unp_tail = np.mean([s[-5:] == "....." for s, w in zip(states, p) if w > 0])
            rec.append((occ >= 20, mfe in states, float(dict(zip(states, p)).get(mfe, 0)), unp_tail,
                        sum(w * RNA.bp_distance(s, mfe) for s, w in zip(states, p))))
        cfg = KineticConfig(max_states=20, prune_threshold=prune)
        lost = grow(mol, times, cfg, cb, start_len=max(8, len(lead) + 1))
        a = np.array(rec, dtype=float)
        print(f"{construct} len={len(mol)} prune={prune}: steps={len(a)}, frac steps saturated (occupied>=20)={a[:,0].mean():.2f}, "
              f"MFE in state set={a[:,1].mean():.2f}, mean MFE occupancy={a[:,2].mean():.2f}, "
              f"mean bp-dist to MFE (last 20% of growth)={a[int(.8*len(a)):,4].mean():.1f}, pruned mass={lost:.2f}")
