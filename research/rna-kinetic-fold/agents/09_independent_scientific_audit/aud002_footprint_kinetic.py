"""AUD-002 (Agent 09): does a better-fitting footprint (F_model 8/11 instead of 14) change K/H1 vs P1 on the
Gln111 SHAPE-Seq series? Frozen E-004 runner; read-only."""
import sys
from pathlib import Path
from multiprocessing import Pool
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "frozen_213bc13" / "src"))
import _runner_E004_frozen as R
def job(t):
    R.DRT = Path("__none__"); return R.predict_series(t[0])[:2] + (t[1],)
def main():
    meta, vals = R.load(ROOT / "data/benchmarks/cotrans_probing_v2"); prof = R.profiles(meta, vals)
    info = meta.groupby("series").agg(set=("set", "first"), seq=("sequence", lambda s: max(s, key=len)), lead=("five_prime_leader", "first"),
                                      Fe=("F_eval", "first"), T=("probe_time_s", "first")).reset_index()
    info = info[(info.set == "primary") & (info.series.str.startswith("SRPECLI|") | info.series.str.startswith("FLUORSW|Fluoride Riboswitch, B. cereus|"))]
    jobs, rr = [], {}
    for r in info.itertuples():
        Ls = sorted(L for L in prof[r.series] if L - r.Fe >= R.MIN_POS); rr[r.series] = r
        for F in (8, 11, 14):
            jobs.append(((r.series, r.lead + r.seq, len(r.lead), Ls, F, float(r.T), False), F))
    rows = []
    with Pool(14) as pool:
        for ser, out, F in pool.imap_unordered(job, jobs):
            r = rr[ser]
            for L, pr in out.items():
                for name, arr in pr.items():
                    s = R.score(arr, len(r.lead), prof[ser][L]["mean"], L - int(r.Fe), 0)
                    if s: rows.append(dict(series=ser[:30], F_model=F, predictor=name, spearman=s[0]))
    df = pd.DataFrame(rows); df.to_csv(HERE / "aud002_footprint_kinetic.csv", index=False)
    pd.set_option("display.width", 250)
    print(df.pivot_table(index=["series", "F_model"], columns="predictor", values="spearman").round(3).to_string())
if __name__ == "__main__":
    main()
