"""AUD-002 sensitivity part 2 (Agent 09): pruning vs state-cap, using the runner frozen at E-004 commit 213bc13
(_runner_E004_frozen.py, identical to the file that produced scores.csv). Patches module globals in memory only."""
import sys, functools
from pathlib import Path
from multiprocessing import Pool
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "frozen_213bc13" / "src"))
import _runner_E004_frozen as R
from rnakf.kinetics.cotrans import KineticConfig
R.ROOT = ROOT
PICK = ["ZTPRSW|pfl ZTP Riboswitch, C. beijerinckii, 0 mM ZMP|", "SRPECLI|", "FLUORSW|Fluoride Riboswitch, B. cereus|"]
VARIANTS = [dict(prune=0.01, ms=20), dict(prune=0.01, ms=60), dict(prune=1e-3, ms=60), dict(prune=1e-4, ms=60),
            dict(prune=0.01, ms=20, k0=2e7), dict(prune=0.01, ms=20, k0=2e9)]

def job(arg):
    task, var = arg
    R.DRT = Path("__none__")
    base = functools.partial(KineticConfig, prune_threshold=var["prune"], k0=var.get("k0", 2e5))
    R.KineticConfig = lambda **kw: base(**{**kw, "max_states": var["ms"]})
    return R.predict_series(task)[:2] + (var,)

def main():
    meta, vals = R.load(ROOT / "data/benchmarks/cotrans_probing_v2"); prof = R.profiles(meta, vals)
    info = meta.groupby("series").agg(group=("group", "first"), set=("set", "first"), seq=("sequence", lambda s: max(s, key=len)),
                                      lead=("five_prime_leader", "first"), Fm=("F_model", "first"), Fe=("F_eval", "first"),
                                      T=("probe_time_s", "first")).reset_index()
    info = info[info.set == "primary"]; tasks = {}
    for pre in PICK:
        r = info[info.series.str.startswith(pre)].iloc[0]
        Ls = sorted(L for L in prof[r.series] if L - r.Fe >= R.MIN_POS)
        tasks[r.series] = ((r.series, r.lead + r.seq, len(r.lead), Ls, int(r.Fm), float(r["T"]), False), r)
    rows = []
    with Pool(14) as pool:
        for ser, out, var in pool.imap_unordered(job, [(t, v) for t, _ in tasks.values() for v in VARIANTS]):
            r = tasks[ser][1]
            for L, pr in out.items():
                for name, arr in pr.items():
                    s = R.score(arr, len(r.lead), prof[ser][L]["mean"], L - int(r.Fe), 0)
                    if s: rows.append(dict(series=ser[:30], length=L, predictor=name, spearman=s[0],
                                           variant=f"prune={var['prune']},max_states={var['ms']},k0={var.get('k0', 2e5):.0e}"))
    df = pd.DataFrame(rows); df.to_csv(HERE / "aud002_sensitivity2.csv", index=False)
    pd.set_option("display.width", 250)
    print(df.pivot_table(index=["series", "variant"], columns="predictor", values="spearman").round(3).to_string())

if __name__ == "__main__":
    main()
