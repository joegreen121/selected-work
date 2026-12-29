"""AUD-002 (Agent 09): is the E-004 kinetic predictor deterministic across PYTHONHASHSEED (set-iteration order)?
Usage: PYTHONHASHSEED=<n> python aud002_determinism.py"""
import sys, os
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "frozen_213bc13" / "src"))
import _runner_E004_frozen as R
R.DRT = Path("__none__")
meta, vals = R.load(ROOT / "data/benchmarks/cotrans_probing_v2"); prof = R.profiles(meta, vals)
for pre in ("SRPECLI|", "FLUORSW|Fluoride Riboswitch, B. cereus|"):
    g = meta[(meta.set == "primary") & meta.series.str.startswith(pre)]
    ser = g.series.iloc[0]; lead = g.five_prime_leader.iloc[0]; seq = max(g.sequence, key=len)
    Fe, Fm, T = int(g.F_eval.iloc[0]), int(g.F_model.iloc[0]), float(g.probe_time_s.iloc[0])
    Ls = sorted(L for L in prof[ser] if L - Fe >= R.MIN_POS)
    _, out, _ = R.predict_series((ser, lead + seq, len(lead), Ls, Fm, T, False))
    sp = {k: np.nanmean([R.score(out[L][k], len(lead), prof[ser][L]["mean"], L - Fe)[0] for L in Ls]) for k in ("K_kinetic", "D1_states_boltzmann", "P1_eq_footprint")}
    print(os.environ.get("PYTHONHASHSEED"), ser[:20], {k: round(v, 3) for k, v in sp.items()})
