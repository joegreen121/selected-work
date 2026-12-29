"""E-002: cotranscriptional probing benchmark, implementing reports/validation/benchmark_preregistration_v1.md.

Usage: python scripts/benchmarks/run_cotrans_benchmark.py [--quick] [--workers 14]
Outputs: experiments/E-002_cotrans_benchmark/{predictions.npz, scores.csv, summary.json, run_info.json}
"""
from __future__ import annotations

import argparse
import gzip
import json
import platform
import re
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import RNA  # noqa: E402

from rnakf import __version__  # noqa: E402
from rnakf.kinetics.cotrans import KineticConfig, grow, unpaired_after_dwell  # noqa: E402

BENCH = ROOT / "data" / "benchmarks" / "cotrans_probing_v1"
OUT = ROOT / "experiments" / "E-002_cotrans_benchmark"
F_GRID = [10, 12, 14, 16, 18]
V_GRID = [5.0, 25.0, 100.0]
DWELL_GRID = [0.0, 5.0, 30.0]
DEFAULT = {"F": 14, "v": 25.0, "dwell": 5.0}
MIN_POS = 15


def condition_key(row) -> str:
    name = re.sub(r"[, _]*(rep(licate)?\s*\d+)", "", str(row.rdat_name), flags=re.I).strip(" ,_")
    return "|".join(str(x) for x in (row.construct, name, row.role, row.ligand, row.mutant, row.ntp, row.method))


def load():
    meta = pd.read_csv(BENCH / "profiles_meta.csv")
    meta = meta[(meta.status == "ok") & (meta.quality == "ok")].copy()
    meta["condition"] = meta.apply(condition_key, axis=1)
    prof = pd.read_csv(BENCH / "profiles.csv.gz")
    vals = {pid: g.set_index("position")["reactivity"] for pid, g in prof.groupby("profile_id")}
    return meta, vals


def scale(s: pd.Series) -> pd.Series | None:
    s = s.clip(lower=0)
    pos = s[s > 0]
    if len(pos) < 5:
        return None
    q = np.percentile(pos, 90)
    return s / q if q > 0 else None


def averaged_profiles(meta, vals):
    """{condition: {L: (mean scaled reactivity Series, n_replicates)}}"""
    out: dict = {}
    for (cond, L), g in meta.groupby(["condition", "length"]):
        scaled = [x for x in (scale(vals[pid]) for pid in g.profile_id if pid in vals) if x is not None]
        if not scaled:
            continue
        out.setdefault(cond, {})[int(L)] = (pd.concat(scaled, axis=1).mean(axis=1), len(scaled))
    return out


# ------------------------------------------------------------------ predictions (worker functions)
def eq_predictions(task):
    """Equilibrium unpaired probabilities and MFE indicators for every molecule length m (incl. leader)."""
    cond, full_seq, lead, m_values = task
    md = RNA.md()
    md.temperature = 37.0
    res = {}
    for m in m_values:
        s = full_seq[: lead + m]
        fc = RNA.fold_compound(s, md)
        mfe_s, mfe = fc.mfe()
        fc.exp_params_rescale(mfe)
        fc.pf()
        bpp = fc.bpp()
        n = len(s)
        paired = np.zeros(n)
        for i in range(1, n + 1):
            row = bpp[i]
            for j in range(i + 1, n + 1):
                pij = row[j]
                if pij > 0:
                    paired[i - 1] += pij
                    paired[j - 1] += pij
        res[m] = {"eq": 1 - np.clip(paired, 0, 1), "mfe": np.array([c == "." for c in mfe_s], dtype=float)}
    return cond, res


def kin_predictions(task):
    cond, full_seq, lead, m_max, v, quick = task
    cfg = KineticConfig(max_states=12 if quick else 20, findpath_width=2 if quick else 4)
    seq = full_seq[: lead + m_max]
    n = len(seq)
    times = np.arange(1, n + 1) / v  # molecule reaches length m when Pol II reaches m + F; constant offset
    rec: dict = {}
    t0 = time.time()

    def cb(m, states, p, E):
        if m - lead < 1:
            return
        rec[m - lead] = {d: unpaired_after_dwell(states, p, E, cfg, d) for d in DWELL_GRID}
        # D1 diagnostic (exploratory): Boltzmann weights over the same state set (resolution control)
        en = np.array([E.energy(s) for s in states])
        w = np.exp(-(en - en.min()) / (0.0019872 * 310.15))
        w /= w.sum()
        rec[m - lead]["boltz"] = sum(wi * np.array([c == "." for c in s], dtype=float) for wi, s in zip(w, states))

    lost = grow(seq, times, cfg, cb, start_len=min(n, max(8, lead + 1)))
    return cond, v, rec, lost, time.time() - t0


# ------------------------------------------------------------------ scoring
def auroc(pred, y):
    lo, hi = np.percentile(y, 50), np.percentile(y, 75)
    pos, neg = pred[y >= hi], pred[y <= lo]
    if len(pos) < 3 or len(neg) < 3 or hi <= lo:
        return np.nan
    r = rankdata(np.concatenate([pos, neg]))
    return (r[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def score(pred_full, lead, reac: pd.Series, m):
    pos = [i for i in reac.index if 1 <= i <= m and np.isfinite(reac[i])]
    if len(pos) < MIN_POS:
        return None
    y = reac.loc[pos].to_numpy()
    p = np.array([pred_full[lead + i - 1] for i in pos])
    if np.std(y) == 0 or np.std(p) == 0:
        rho = np.nan
    else:
        rho = spearmanr(p, y).statistic
    return rho, auroc(p, y), len(pos)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="small subset + reduced engine settings (smoke run)")
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--tag", default="", help="write outputs to a subfolder (exploratory runs)")
    args = ap.parse_args()
    global OUT
    if args.tag:
        OUT = OUT / args.tag
    OUT.mkdir(parents=True, exist_ok=True)
    meta, vals = load()
    sets = {
        "primary": (meta.role == "cotranscriptional") & (~meta.ligand) & (meta.mutant == "wt"),
        "control": (meta.role == "control_equilibrium") & (~meta.ligand),
        "secondary": (meta.role == "cotranscriptional") & (~meta.ligand) & (meta.mutant != "wt"),
    }
    meta["set"] = ""
    for k, m in sets.items():
        meta.loc[m, "set"] = k
    meta = meta[meta.set != ""]
    if args.quick:
        keep = meta.groupby("group").condition.first().tolist()
        meta = meta[meta.condition.isin(keep)]
        meta = meta[meta.length <= meta.groupby("condition").length.transform("min") + 25]
    prof = averaged_profiles(meta, vals)
    cinfo = meta.groupby("condition").agg(group=("group", "first"), set=("set", "first"),
                                          seq=("sequence", lambda s: max(s, key=len)),
                                          lead=("five_prime_leader", "first"), Lmax=("length", "max"),
                                          Lmin=("length", "min")).reset_index()
    cinfo["lead"] = cinfo["lead"].fillna("")
    print(f"conditions={len(cinfo)} profiles={sum(len(v) for v in prof.values())}", flush=True)

    eq_tasks, kin_tasks = [], []
    for r in cinfo.itertuples():
        full = r.lead + r.seq
        m_vals = sorted({L - F for L in prof.get(r.condition, {}) for F in F_GRID if L - F >= MIN_POS})
        if not m_vals:
            continue
        eq_tasks.append((r.condition, full, len(r.lead), m_vals))
        for v in V_GRID:
            kin_tasks.append((r.condition, full, len(r.lead), max(m_vals), v, args.quick))
    t0 = time.time()
    with Pool(args.workers) as pool:
        eq_res = dict(pool.map(eq_predictions, eq_tasks))
        print(f"equilibrium done {time.time() - t0:.0f}s", flush=True)
        kin_res, kin_meta = {}, []
        for cond, v, rec, lost, dt in pool.imap_unordered(kin_predictions, kin_tasks):
            kin_res[(cond, v)] = rec
            kin_meta.append({"condition": cond, "v": v, "pruned_mass": lost, "seconds": round(dt, 1)})
            print(f"kinetic {cond[:50]} v={v} {dt:.0f}s pruned={lost:.3f}", flush=True)

    import pickle
    with open(OUT / ("predictions_quick.pkl" if args.quick else "predictions.pkl"), "wb") as fh:
        pickle.dump({"eq": eq_res, "kin": kin_res, "cinfo": cinfo, "prof": prof}, fh)
    rows = []
    for r in cinfo.itertuples():
        lead = len(r.lead)
        for L, (reac, nrep) in prof.get(r.condition, {}).items():
            for F in F_GRID:
                m = L - F
                if m < MIN_POS or m not in eq_res.get(r.condition, {}):
                    continue
                base = {"condition": r.condition, "group": r.group, "set": r.set, "length": L, "F": F,
                        "n_replicates": nrep}
                for pred_name in ("eq", "mfe"):
                    assert len(eq_res[r.condition][m][pred_name]) == lead + m
                    s = score(eq_res[r.condition][m][pred_name], lead, reac, m)
                    if s:
                        rows.append({**base, "predictor": "eq_footprint" if pred_name == "eq" else "mfe_footprint",
                                     "v": np.nan, "dwell": np.nan, "spearman": s[0], "auroc": s[1], "n_pos": s[2]})
                for v in V_GRID:
                    rec = kin_res.get((r.condition, v), {})
                    if m not in rec:
                        continue
                    for d in DWELL_GRID + ["boltz"]:
                        pred = rec[m][d]  # covers the whole molecule incl. the 5' leader (length lead + m)
                        assert len(pred) == lead + m, (r.condition, m, len(pred))
                        s = score(pred, lead, reac, m)
                        if s:
                            rows.append({**base, "predictor": "kinetic" if d != "boltz" else "kin_states_boltzmann",
                                         "v": v, "dwell": d if d != "boltz" else np.nan, "spearman": s[0],
                                         "auroc": s[1], "n_pos": s[2]})
            # P0: full-length equilibrium (no footprint) = eq at m = L, scored on positions 1..L-14 (default F)
            m0, mF = L, L - DEFAULT["F"]
            if m0 in eq_res.get(r.condition, {}) and mF >= MIN_POS:
                s = score(eq_res[r.condition][m0]["eq"], lead, reac, mF)
                if s:
                    rows.append({"condition": r.condition, "group": r.group, "set": r.set, "length": L,
                                 "F": DEFAULT["F"], "n_replicates": nrep, "predictor": "eq_full", "v": np.nan,
                                 "dwell": np.nan, "spearman": s[0], "auroc": s[1], "n_pos": s[2]})
    scores = pd.DataFrame(rows)
    scores.to_csv(OUT / ("scores_quick.csv" if args.quick else "scores.csv"), index=False)
    pd.DataFrame(kin_meta).to_csv(OUT / ("kinetic_runs_quick.csv" if args.quick else "kinetic_runs.csv"), index=False)
    info = {"rnakf": __version__, "ViennaRNA": RNA.__version__, "python": platform.python_version(),
            "prereg": "reports/validation/benchmark_preregistration_v1.md", "quick": args.quick,
            "grids": {"F": F_GRID, "v": V_GRID, "dwell": DWELL_GRID}, "default": DEFAULT,
            "n_conditions": int(len(cinfo)), "n_score_rows": int(len(scores)),
            "wall_seconds": round(time.time() - t0, 1)}
    (OUT / ("run_info_quick.json" if args.quick else "run_info.json")).write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
