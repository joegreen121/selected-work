"""AUD-002 (Agent 09): footprint identifiability scan for the equilibrium predictor. For each primary/control
series, equilibrium unpaired probability of the first L−F nt (plus leader), F in a grid, scored on the SAME
pre-registered window 1..L−F_eval. Uses frozen E-004 runner functions; read-only."""
import sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "frozen_213bc13" / "src"))
import _runner_E004_frozen as R
FS = [0, 4, 8, 11, 14, 18, 22, 26]

def job(t):
    ser, seq, lead, Ls, Fe, prof, meta = t
    rows = []
    for L in Ls:
        for F in FS:
            if L - F < 5: continue
            up, _ = R.eq_unpaired(seq[: lead + L - F])
            up = np.concatenate([up, np.ones(F)])  # positions beyond molecule (not scored anyway when F<=Fe)
            s = R.score(up, lead, prof[L], L - Fe, 0)
            if s: rows.append(dict(**meta, length=L, F=F, spearman=s[0]))
    return rows

def main():
    meta, vals = R.load(ROOT / "data/benchmarks/cotrans_probing_v2"); prof = R.profiles(meta, vals)
    info = meta.groupby("series").agg(group=("group", "first"), set=("set", "first"), seq=("sequence", lambda s: max(s, key=len)),
                                      lead=("five_prime_leader", "first"), Fe=("F_eval", "first"), Fm=("F_model", "first"),
                                      method=("method", "first"), roadblock=("roadblock", "first")).reset_index()
    info = info[info.set.isin(["primary", "control"])]
    tasks = []
    for r in info.itertuples():
        Ls = sorted(L for L in prof.get(r.series, {}) if L - r.Fe >= R.MIN_POS)
        if Ls:
            tasks.append((r.series, r.lead + r.seq, len(r.lead), Ls, int(r.Fe), {L: prof[r.series][L]["mean"] for L in Ls},
                          dict(series=r.series[:45], group=r.group, set=r.set, method=r.method, roadblock=r.roadblock, Fm=r.Fm)))
    rows = []
    with Pool(14) as pool:
        for rr in pool.imap_unordered(job, tasks): rows += rr
    df = pd.DataFrame(rows); df.to_csv(HERE / "aud002_footprint_scan.csv", index=False)
    pd.set_option("display.width", 250)
    t = df.groupby(["set", "group", "method", "roadblock", "Fm", "series", "F"]).spearman.mean().unstack("F").round(3)
    print(t.to_string())

if __name__ == "__main__":
    main()
