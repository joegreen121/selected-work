"""AUD-008 post-hoc sensitivity (NOT pre-registered; auditor-only, non-confirmatory): set B 3'-end mis-specification.

SPET-seq per-gene RC files 1..10 pool nascent chains whose RNAP position falls in gene decile k (Incarnato et al.
2017 NAR doi:10.1093/nar/gkx617). E-012 took the intermediate 3' end L as the last covered position, which is the
decile's upper edge, so most chains in the pool are shorter than L by up to one decile width (len/10).

Here, for the same 300 transcripts / intermediates scored in E-012 (taken from scores.csv), with the same reactivity
definition as scripts/benchmarks/run_spetseq.py (counts/coverage, A/C, coverage >= 50, 90% winsorised scaling):
  W_full : E-012 window, positions <= L-14 (replicates E-012 P0/P1/Pmature; sanity check)
  W_safe : positions <= Llo-14, Llo = floor((k-1)*len/10) (the lower decile edge): positions that exist and lie
           outside the 14-nt RNAP footprint in every chain of the pool
Predictors (ViennaRNA eq unpaired probability, same as runner): P0(L), P1(L-14), Pmature(full), P1lo(Llo-14),
Pmix = mean over l in [Llo, L] (step 3 nt) of P1(l-14) (length-mixture footprint equilibrium).
The kinetic predictor is not recomputed (cost). Spearman per intermediate, mean within transcript, transcript bootstrap.
Usage: .env\\python.exe agents/09_independent_scientific_audit/aud008_setB_window_sensitivity.py
"""
from __future__ import annotations

import sys
import tarfile
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rnakf.data_processing.rc import read_rc  # noqa: E402  (parser only)

TAR = ROOT / "data" / "raw" / "holdout_sealed" / "geo_gse95567_spetseq" / "GSE95567_SPET-seq.rc.tar.gz"
E = ROOT / "experiments" / "E-012_holdout_spetseq"
F, MIN_COV, MIN_AC = 14, 50, 15


def eq_unpaired(seq):
    import RNA
    fc = RNA.fold_compound(seq)
    _, e = fc.mfe()
    fc.exp_params_rescale(e)
    fc.pf()
    bpp = np.array(fc.bpp())
    p = bpp.sum(0) + bpp.sum(1)
    return 1 - np.clip(p[1:len(seq) + 1], 0, 1)


def reactivity(e, length):
    pos = [i for i in range(1, min(length, len(e.sequence)) + 1)
           if e.sequence[i - 1] in "AC" and e.coverage[i - 1] >= MIN_COV]
    if len(pos) < MIN_AC:
        return None
    r = np.array([e.counts[i - 1] / e.coverage[i - 1] for i in pos], float)
    q = np.percentile(r, 90)
    if q <= 0:
        return None
    return pd.Series(np.minimum(r / q, 1.0), index=pos)


def rho(arr, r):
    p = np.array([arr[i - 1] for i in r.index])
    return spearmanr(p, r.to_numpy()).statistic if np.std(p) > 0 and np.std(r) > 0 else np.nan


def work(task):
    tx, full, inters = task  # inters: (k, L, counts, coverage)
    from rnakf.data_processing.rc import RcEntry
    n = len(full)
    pm = eq_unpaired(full)
    cache = {}

    def fold(l):
        if l not in cache:
            cache[l] = eq_unpaired(full[:l])
        return cache[l]

    rows, diag = [], []
    for k, L, cnt, cov in inters:
        e = RcEntry(tx, full, cnt, cov, -1)
        reac = reactivity(e, L)
        m = L - F
        llo = min(int(np.floor((k - 1) * n / 10)), L)  # L can fall below the nominal lower edge (rare)
        cov_end = cov[max(0, L - 40):L]
        diag.append({"transcript": tx, "k": k, "L": L, "Llo": llo, "len": n,
                     "cov_at_L": int(cov[L - 1]), "cov_max_last40": int(cov_end.max()) if len(cov_end) else 0,
                     "cov_at_Lminus20": int(cov[L - 21]) if L > 20 else -1})
        if reac is None or m < MIN_AC:
            continue
        rf = reac[reac.index <= m]
        if len(rf) >= MIN_AC:
            p0, p1 = fold(L), fold(m)
            for name, arr in (("P0", p0), ("P1", p1), ("Pmature", pm)):
                rows.append({"transcript": tx, "k": k, "window": "W_full", "predictor": name, "rho": rho(arr, rf),
                             "n_pos": len(rf)})
        ms = llo - F
        rs = reac[reac.index <= ms] if ms >= MIN_AC else reac.iloc[:0]
        if len(rs) >= MIN_AC:
            mix = np.mean([fold(l - F)[:ms] for l in range(max(llo, MIN_AC + F), L + 1, 3)], axis=0)
            for name, arr in (("P0", fold(L)), ("P1", fold(m)), ("Pmature", pm), ("P1lo", fold(ms)),
                              ("Pmix", mix)):
                rows.append({"transcript": tx, "k": k, "window": "W_safe", "predictor": name, "rho": rho(arr, rs),
                             "n_pos": len(rs)})
    return rows, diag


def boot(d, seed=8, B=4000):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    rng = np.random.default_rng(seed)
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(B)]
    return d.mean(), np.percentile(bs, [2.5, 97.5]), len(d)


def main():
    sc = pd.read_csv(E / "scores.csv")
    want = sc.groupby("transcript").intermediate.apply(set).to_dict()
    tasks = {}
    with tarfile.open(TAR) as tf:
        for mem in tf.getmembers():
            if not (mem.isfile() and mem.name.endswith(".rc")) or ".." in mem.name:
                continue
            parts = mem.name.split("/")
            if len(parts) < 2 or parts[-2] not in want:
                continue
            tx, k = parts[-2], int(parts[-1].split(".")[0])
            with tempfile.NamedTemporaryFile(suffix=".rc", delete=False) as fh:
                fh.write(tf.extractfile(mem).read())
            try:
                ents, _ = read_rc(fh.name)
            finally:
                Path(fh.name).unlink(missing_ok=True)
            if not ents:
                continue
            e = ents[0]
            cv = np.where(e.coverage > 0)[0]
            if not len(cv):
                continue
            L = int(cv[-1] + 1)
            tasks.setdefault(tx, [e.sequence, []])[1].append((k, L, e.counts, e.coverage))
    tasks = [(tx, s, sorted(i, key=lambda x: x[0])) for tx, (s, i) in tasks.items()]
    print("transcripts loaded", len(tasks), flush=True)
    rows, diag = [], []
    with Pool(12) as pool:
        for r, d in pool.imap_unordered(work, tasks, chunksize=2):
            rows += r
            diag += d
    out = Path(__file__).with_name("aud008_window_sensitivity.csv")
    df = pd.DataFrame(rows)
    df.to_csv(out, index=False)
    dg = pd.DataFrame(diag)
    print("\nCoverage at inferred 3' end L (diagnostic; all intermediates of loaded transcripts):")
    print(dg[["cov_at_L", "cov_max_last40", "cov_at_Lminus20"]].describe().round(1).to_string())
    print("share cov_at_L <= 2:", round((dg.cov_at_L <= 2).mean(), 3))
    for win in ("W_full", "W_safe"):
        w = df[df.window == win].pivot_table(index=["transcript", "k"], columns="predictor", values="rho")
        tx = w.groupby(level=0).mean()
        print(f"\n=== {win}: {tx.shape[0]} transcripts, {len(w)} intermediates, "
              f"median n_pos {df[df.window == win].drop_duplicates(['transcript', 'k']).n_pos.median()}")
        print("  transcript-mean rho:", {c: round(tx[c].mean(), 4) for c in tx.columns})
        pairs = [("P1", "P0"), ("P1", "Pmature"), ("P0", "Pmature")]
        if win == "W_safe":
            pairs += [("P1lo", "P0"), ("P1lo", "Pmature"), ("Pmix", "Pmature"), ("Pmix", "P1lo"), ("P1lo", "P1")]
        for a, b in pairs:
            est, ci, n = boot((w[a] - w[b]).groupby(level=0).mean())
            print(f"  {a}-{b:8s} {est:+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}] n={n}")


if __name__ == "__main__":
    main()
