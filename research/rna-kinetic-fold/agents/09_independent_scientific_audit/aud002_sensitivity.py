"""AUD-002 identifiability / sensitivity (Agent 09). Re-runs the E-004 predictors (runner imported read-only,
module globals patched in memory only) for one primary series per core group under k0, v and pruning variants.
Writes agents/09_independent_scientific_audit/aud002_sensitivity.csv"""
import sys, functools, itertools
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "frozen_213bc13" / "src"))
import _runner_E004_frozen as R  # runner + engine frozen at E-004 commit 213bc13
from rnakf.kinetics.cotrans import KineticConfig

PICK = {"fluoride_Bce": "FLUORSW|Fluoride Riboswitch, B. cereus|", "ZTP_Cbe": "ZTPRSW|pfl ZTP Riboswitch, C. beijerinckii, 0 mM ZMP|",
        "SRP_Eco": "SRPECLI|", "CBAG4P_Cba": "CBAG4P|", "fluoride_TEC": "CRCBFL|"}
VARIANTS = [dict(k0=2e5, v=15, prune=0.01), dict(k0=2e3, v=15, prune=0.01), dict(k0=2e7, v=15, prune=0.01),
            dict(k0=2e5, v=5, prune=0.01), dict(k0=2e5, v=30, prune=0.01), dict(k0=2e5, v=15, prune=1e-4),
            dict(k0=2e5, v=15, prune=0.01, T=0.0)]

def job(arg):
    task, var = arg
    R.V = var["v"]; R.DRT = Path("__none__")
    R.KineticConfig = functools.partial(KineticConfig, k0=var["k0"], prune_threshold=var["prune"])
    if "T" in var:
        task = task[:5] + (var["T"],) + task[6:]
    ser, out, dt = R.predict_series(task)
    return ser, var, out

def main():
    meta, vals = R.load(ROOT / "data/benchmarks/cotrans_probing_v2")
    prof = R.profiles(meta, vals)
    info = meta.groupby("series").agg(group=("group", "first"), set=("set", "first"), readout=("readout", "first"),
                                      seq=("sequence", lambda s: max(s, key=len)), lead=("five_prime_leader", "first"),
                                      Fm=("F_model", "first"), Fe=("F_eval", "first"), T=("probe_time_s", "first")).reset_index()
    info = info[info.set == "primary"]
    tasks = {}
    for g, pre in PICK.items():
        r = info[info.series.str.startswith(pre)].iloc[0]
        Ls = sorted(L for L in prof[r.series] if L - r.Fe >= R.MIN_POS)
        tasks[r.series] = ((r.series, r.lead + r.seq, len(r.lead), Ls, int(r.Fm), float(r["T"]), False), r)
    jobs = [(t, v) for (t, _r) in tasks.values() for v in VARIANTS]
    rows = []
    with Pool(14) as pool:
        for ser, var, out in pool.imap_unordered(job, jobs):
            r = tasks[ser][1]
            for L, pr in out.items():
                for name, arr in pr.items():
                    s = R.score(arr, len(r.lead), prof[ser][L]["mean"], L - int(r.Fe), 0)
                    if s:
                        rows.append(dict(series=ser[:40], group=r.group, length=L, predictor=name, spearman=s[0],
                                         variant=f"k0={var['k0']:.0e},v={var['v']},prune={var['prune']}" + (",T=0" if "T" in var else "")))
    df = pd.DataFrame(rows)
    df.to_csv(Path(__file__).with_name("aud002_sensitivity.csv"), index=False)
    pd.set_option("display.width", 250)
    print(df.pivot_table(index=["series", "variant"], columns="predictor", values="spearman").round(3).to_string())

if __name__ == "__main__":
    main()
