"""AUD-002 engine checks (Agent 09): saddle units, detailed balance, pruning-induced rate cutoff, candidate-set bias.
Imports rnakf read-only; modifies nothing."""
import sys, math
from pathlib import Path
import numpy as np, RNA
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).resolve().parent / "frozen_213bc13" / "src"))
from rnakf.kinetics.cotrans import KineticConfig, _Energy, _propagate, grow, KCAL_R, candidates

seq = "GGGAAAUCCCGCGCAAAGCGCGGGAUUUCCCAAAGGGCGCAAAGCGCCC"
cfg = KineticConfig()
E = _Energy(seq, cfg)
mfe = E.mfe(); op = "." * len(seq)
raw = E.fc.path_findpath_saddle(op, mfe, 4)
print("1) findpath_saddle raw:", raw, type(raw).__name__, "| E(open)=", E.energy(op), "E(mfe)=", E.energy(mfe))
path = E.fc.path_findpath(op, mfe, 4)
print("   max energy along explicit findpath path (kcal):", max(st.en for st in path), "-> raw/100 =", raw / 100)

# 2) detailed balance / stationary distribution
cand = sorted(candidates(mfe, E, cfg, 1) | {op, mfe}, key=E.energy)[:8]
p0 = np.zeros(len(cand)); p0[-1] = 1
pinf = _propagate(cand, p0, E, cfg, 1e6)
RT = KCAL_R * 310.15
en = np.array([E.energy(s) for s in cand]); boltz = np.exp(-(en - en.min()) / RT); boltz /= boltz.sum()
print("2) stationary vs Boltzmann over the same states: max abs diff =", np.abs(pinf - boltz).max().round(6))
print("   (note: states farther than max_bp_distance from every other state form disconnected components)")

# 3) pruning-induced cutoff during growth: two-state toy via master equation
dt = 1 / 15.0
for k in (0.05, 0.1, 0.15, 0.3, 1.0):
    transferred = 1 - math.exp(-k * dt)
    print(f"3) rate {k:5.2f}/s: mass moved per 1-nt step = {transferred:.4f} -> {'PRUNED (<0.01)' if transferred < 0.01 else 'kept'}")
print("   barrier at which k0*exp(-dG/RT) = 0.15/s with k0=2e5:", round(RT * math.log(2e5 / 0.15), 2), "kcal/mol")

# 4) grow on a real-ish sequence: how MFE-like is the state set, how much mass is pruned
import pandas as pd
meta = pd.read_csv(ROOT / "data/benchmarks/cotrans_probing_v2/profiles_meta.csv")
r = meta[(meta.construct == "FLUORSW")].iloc[0]
full = str(r.five_prime_leader if isinstance(r.five_prime_leader, str) else "") + max(meta[meta.construct == "FLUORSW"].sequence, key=len)
full = full[:110]
times = np.arange(1, len(full) + 1) / 15.0
rec = []
def cb(m, states, p, E):
    mfe = E.mfe(); occ = [(s, w) for s, w in zip(states, p) if w > 0]
    d = sum(w * RNA.bp_distance(s, mfe) for s, w in occ)
    # full ensemble expected distance from MFE for reference
    fc = RNA.fold_compound(E.seq); _, e = fc.mfe(); fc.exp_params_rescale(e); fc.pf()
    rec.append((m, len(states), len(occ), d, fc.mean_bp_distance(), dict(zip(states, p)).get(mfe, 0.0)))
for prune in (0.01, 1e-6):
    rec.clear()
    c = KineticConfig(prune_threshold=prune, max_states=20)
    lost = grow(full, times, c, cb, start_len=8)
    a = np.array([x[1:] for x in rec])
    print(f"4) prune={prune}: total pruned mass={lost:.3f}; mean states={a[:,0].mean():.1f}, occupied={a[:,1].mean():.1f}; "
          f"mean occupancy-weighted bp-distance to MFE={a[:,2].mean():.2f}; MFE occupancy mean={a[:,4].mean():.2f}; "
          f"ensemble mean pairwise bp distance (pf)={a[:,3].mean():.2f}")
