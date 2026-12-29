"""E-004: cotranscriptional probing benchmark v2 (reports/validation/benchmark_preregistration_v2.md).

Usage: python scripts/benchmarks/run_cotrans_benchmark_v2.py [--workers 14] [--quick] [--data DIR] [--out DIR]
Outputs (default experiments/E-004_cotrans_benchmark_v2/): scores.csv, noise_ceiling.csv, run_info.json
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import subprocess
import sys
import tempfile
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
from rnakf.kinetics.cotrans import KineticConfig, _propagate, grow, unpaired_after_dwell, unpaired_macrostate  # noqa: E402
from rnakf.folding.pseudoknot import dressed_unpaired, pk_ensemble  # noqa: E402

V = 15.0
MIN_POS = 15
DRT_MAX_NT = 150
DRT = ROOT / ".env" / "Scripts" / ("DrTransformer.exe" if sys.platform == "win32" else "DrTransformer")
LINE = re.compile(r"^\s*(\d+)\s+\d+\s+([().]+)\s+(-?\d+\.\d+)\s+\[([\d.]+)\s*->\s*([\d.]+)\]")


def series_key(r) -> str:
    name = re.sub(r"[, _]*(rep(licate)?\s*\d+)", "", str(r.rdat_name), flags=re.I).strip(" ,_")
    return "|".join(str(x) for x in (r.construct, name, r.role, r.mutant, r.method, r.roadblock, r.readout))


def load(data_dir: Path):
    meta = pd.read_csv(data_dir / "profiles_meta.csv")
    meta = meta[(meta.status == "ok") & (meta.quality == "ok") & (~meta.ligand) & (~meta.lm_design)].copy()
    meta["series"] = meta.apply(series_key, axis=1)
    meta["five_prime_leader"] = meta["five_prime_leader"].fillna("")
    known = meta.roadblock != "unknown"
    meta["set"] = ""
    meta.loc[(meta.role == "cotranscriptional") & (meta.mutant == "wt") & known, "set"] = "primary"
    meta.loc[(meta.role == "control_equilibrium") & (meta.mutant == "wt"), "set"] = "control"
    meta.loc[(meta.role == "cotranscriptional") & (meta.mutant != "wt"), "set"] = "secondary"
    meta = meta[meta.set != ""]
    prof = pd.read_csv(data_dir / "profiles.csv.gz")
    vals = {pid: g.set_index("position")["reactivity"] for pid, g in prof.groupby("profile_id")}
    return meta, vals


def scale(s: pd.Series):
    s = s.clip(lower=0)
    pos = s[s > 0]
    if len(pos) < 5:
        return None
    q = np.percentile(pos, 90)
    return s / q if q > 0 else None


def profiles(meta, vals):
    """{series: {L: dict(mean=Series, halves=(Series, Series) or None, n=int)}}"""
    out: dict = {}
    for (ser, L), g in meta.groupby(["series", "length"]):
        sc = [x for x in (scale(vals[p]) for p in g.profile_id if p in vals) if x is not None]
        if not sc:
            continue
        halves = None
        if len(sc) >= 2:
            halves = (pd.concat(sc[0::2], axis=1).mean(axis=1), pd.concat(sc[1::2], axis=1).mean(axis=1))
        out.setdefault(ser, {})[int(L)] = {"mean": pd.concat(sc, axis=1).mean(axis=1), "halves": halves, "n": len(sc)}
    return out


def eq_unpaired(seq: str):
    md = RNA.md()
    fc = RNA.fold_compound(seq, md)
    s, e = fc.mfe()
    fc.exp_params_rescale(e)
    fc.pf()
    bpp = fc.bpp()
    n = len(seq)
    paired = np.zeros(n)
    for i in range(1, n + 1):
        row = bpp[i]
        for j in range(i + 1, n + 1):
            if row[j] > 0:
                paired[i - 1] += row[j]
                paired[j - 1] += row[j]
    return 1 - np.clip(paired, 0, 1), np.array([c == "." for c in s], dtype=float)


OPTS = {"pk_models": [], "pk_only": False, "max_states": 30, "k0": 2e5, "skip_h1": False, "drt_mode": "step", "drt_k0": None, "skip_eq": False,
        "skip_drt": False}


def predict_series(task):
    """All predictors for one series. Returns {L: {predictor: unpaired array over molecule incl. leader}}."""
    ser, seq, lead, Ls, Fm, T, quick, opts = task
    OPTS.update(opts)
    t0 = time.time()
    out: dict = {L: {} for L in Ls}
    for L in Ls if OPTS["pk_models"] else []:  # E-008 loop-loop (pseudoknot) aware equilibrium predictors
        for mdl in OPTS["pk_models"]:
            r = pk_ensemble(seq[: lead + L - Fm], 500, model=mdl, seed=1)
            out[L][f"P1pk_{mdl}"] = np.array(r["unpaired_probability"])
    for L in ([] if OPTS["skip_eq"] else Ls):  # equilibrium predictors
        up_full, _ = eq_unpaired(seq[: lead + L])
        up_fp, mfe_fp = eq_unpaired(seq[: lead + L - Fm])
        out[L].update({"P0_eq_full": up_full, "P1_eq_footprint": up_fp, "P4_mfe_footprint": mfe_fp})
    cfg = KineticConfig(max_states=12 if quick else OPTS["max_states"], findpath_width=2 if quick else 16,
                        k0=OPTS["k0"])
    need = {L - Fm: L for L in Ls}
    mmax = max(need)
    mol = seq[: lead + mmax]
    times = (np.arange(1, len(mol) + 1) - lead + Fm) / V
    cache: dict = {}

    def cb(m_mol, states, p, E):
        m = m_mol - lead
        if m not in need:
            return
        L = need[m]
        dwell = max(0.0, T - L / V)
        en = np.array([E.energy(s) for s in states])
        w = np.exp(-(en - en.min()) / (0.0019872 * 310.15))
        w /= w.sum()
        if OPTS["pk_models"]:
            q = _propagate(states, p, E, cfg, dwell) if dwell > 0 else p
            mdl = OPTS["pk_models"][0]
            acc = np.zeros(len(E.seq))
            for s, wq in zip(states, q):
                if wq > 0:
                    acc += wq * dressed_unpaired(E.seq, s, mdl)[1]
            out[L][f"Kpk_{mdl}"] = acc
        if OPTS["pk_only"]:
            return
        out[L].update({
            "K_kinetic": unpaired_after_dwell(states, p, E, cfg, dwell),
            "K0_kinetic_dwell0": unpaired_after_dwell(states, p, E, cfg, 0.0),
            **({} if OPTS["skip_h1"] else {"H1_macrostate": unpaired_macrostate(states, p, E, cfg, dwell, cache=cache)}),
            "D1_states_boltzmann": sum(wi * np.array([c == "." for c in s], dtype=float) for wi, s in zip(w, states)),
        })

    removed = grow(mol, np.maximum(times, 0), cfg, cb, start_len=min(len(mol), max(8, lead + 1)))
    if len(mol) <= DRT_MAX_NT and DRT.exists() and not quick and OPTS["drt_mode"] == "per_length_dwell":
        # halted-complex emulation: for each length, transcribe to L (molecule L - Fm) then relax for the dwell
        for m, L in need.items():
            dwell = max(1.0 / V, T - L / V)
            args = [str(DRT), "--name", "x", "--logfile", "--t-ext", f"{1 / V:g}", "--t-end", f"{dwell:g}",
                    "--stop", str(lead + m)] + (["--k0", f"{OPTS['drt_k0']:g}"] if OPTS["drt_k0"] else [])
            with tempfile.TemporaryDirectory() as td:
                try:
                    subprocess.run(args, input=">x\n" + mol[: lead + m] + "\n", text=True, cwd=td, capture_output=True,
                                   timeout=600)
                    last = {}
                    for ln in (Path(td) / "x.log").read_text().splitlines():
                        mm = LINE.match(ln)
                        if mm and int(mm.group(1)) == lead + m and len(mm.group(2)) == lead + m:
                            last.setdefault("acc", np.zeros(lead + m))
                            last["acc"] += float(mm.group(5)) * np.array([c == "." for c in mm.group(2)], dtype=float)
                    if "acc" in last:
                        out[L]["P3_drtransformer_dwell"] = last["acc"]
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    pass
    if len(mol) <= DRT_MAX_NT and DRT.exists() and not quick and OPTS["drt_mode"] == "step" and not OPTS["skip_drt"]:
        with tempfile.TemporaryDirectory() as td:
            try:
                subprocess.run([str(DRT), "--name", "x", "--logfile", "--t-ext", f"{1 / V:g}", "--t-end", f"{1 / V:g}"],
                               input=f">x\n{mol}\n", text=True, cwd=td, capture_output=True, timeout=1800)
                acc: dict = {}
                for ln in (Path(td) / "x.log").read_text().splitlines():
                    mm = LINE.match(ln)
                    if mm and len(mm.group(2)) == int(mm.group(1)):
                        k = int(mm.group(1))
                        acc.setdefault(k, np.zeros(k))
                        acc[k] += float(mm.group(5)) * np.array([c == "." for c in mm.group(2)], dtype=float)
                for m, L in need.items():
                    if lead + m in acc:
                        out[L]["P3_drtransformer"] = acc[lead + m]
            except (subprocess.TimeoutExpired, FileNotFoundError):
                pass
    return ser, out, time.time() - t0, removed


def auroc(p, y):
    lo, hi = np.percentile(y, 50), np.percentile(y, 75)
    pos, neg = p[y >= hi], p[y <= lo]
    if len(pos) < 3 or len(neg) < 3 or hi <= lo:
        return np.nan
    r = rankdata(np.concatenate([pos, neg]))
    return (r[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def score(pred, lead, reac: pd.Series, window: int, shift: int = 0):
    idx = [i for i in reac.index if np.isfinite(reac[i]) and 1 <= i + shift <= window]
    if len(idx) < MIN_POS:
        return None
    y = reac.loc[idx].to_numpy()
    p = np.array([pred[lead + i + shift - 1] for i in idx])
    rho = spearmanr(p, y).statistic if np.std(p) > 0 and np.std(y) > 0 else np.nan
    return rho, auroc(p, y), len(idx)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--data", default=str(ROOT / "data" / "benchmarks" / "cotrans_probing_v2"))
    ap.add_argument("--out", default=str(ROOT / "experiments" / "E-004_cotrans_benchmark_v2"))
    ap.add_argument("--max-states", type=int, default=30)
    ap.add_argument("--k0", type=float, default=2e5)
    ap.add_argument("--skip-h1", action="store_true")
    ap.add_argument("--skip-eq", action="store_true")
    ap.add_argument("--skip-drt", action="store_true")
    ap.add_argument("--drt-mode", choices=["step", "per_length_dwell"], default="step")
    ap.add_argument("--drt-k0", type=float, default=None)
    ap.add_argument("--groups", default="", help="comma list of groups to restrict to")
    ap.add_argument("--ac-only", action="store_true", help="score A/C positions only (DMS)")
    ap.add_argument("--prereg", required=False, default="UNSPECIFIED", help="pre-registration governing this run")
    ap.add_argument("--pk-models", default="", help="comma list: pkiss,dp03,dp09 (E-008)")
    ap.add_argument("--pk-only", action="store_true", help="only pseudoknot predictors + P0/P1 baselines")
    args = ap.parse_args()
    opts = {"max_states": args.max_states, "k0": args.k0, "skip_h1": args.skip_h1, "skip_eq": args.skip_eq,
            "skip_drt": args.skip_drt or args.pk_only, "drt_mode": args.drt_mode, "drt_k0": args.drt_k0,
            "pk_models": [m for m in args.pk_models.split(",") if m], "pk_only": args.pk_only}
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta, vals = load(Path(args.data))
    prof = profiles(meta, vals)
    info = meta.groupby("series").agg(group=("group", "first"), set=("set", "first"), readout=("readout", "first"),
                                      seq=("sequence", lambda s: max(s, key=len)), lead=("five_prime_leader", "first"),
                                      Fm=("F_model", "first"), Fe=("F_eval", "first"), T=("probe_time_s", "first"),
                                      construct=("construct", "first")).reset_index()
    if args.quick:
        info = info.groupby("group").head(1)
    if args.groups:
        info = info[info.group.isin(args.groups.split(","))]
    tasks = []
    for r in info.itertuples():
        Ls = sorted(L for L in prof.get(r.series, {}) if L - r.Fe >= MIN_POS)
        if Ls:
            tasks.append((r.series, r.lead + r.seq, len(r.lead), Ls[:6] if args.quick else Ls, int(r.Fm), float(r.T),
                          args.quick, opts))
    print(f"series={len(tasks)} profiles={sum(len(t[3]) for t in tasks)}", flush=True)
    t0 = time.time()
    preds, runlog = {}, []
    with Pool(args.workers) as pool:
        for ser, out, dt, removed in pool.imap_unordered(predict_series,
                                                         sorted(tasks, key=lambda t: -len(t[1]) * len(t[3]))):
            preds[ser] = out
            runlog.append({"series": ser, "seconds": round(dt, 1), "removed_mass_total": round(removed, 4)})
            print(f"{dt:6.0f}s {ser[:90]}", flush=True)
    rows, nc = [], []
    if args.quick:
        # Smoke runs must never compute metrics against measured data (AUD-005): record prediction shapes only.
        shapes = [{"series": s, "length": L, "predictor": k, "n": len(v)} for s, o in preds.items()
                  for L, pr in o.items() for k, v in pr.items()]
        pd.DataFrame(shapes).to_csv(out_dir / "prediction_shapes.csv", index=False)
        print(f"quick smoke: {len(shapes)} predictions checked; no scoring performed")
        return
    for r in info.itertuples():
        lead = len(r.lead)
        for L, pr in preds.get(r.series, {}).items():
            d = prof[r.series][L]
            window = L - int(r.Fe)
            shifts = (0, 1) if r.readout == "RT-stop" else (0,)
            reac_used = d["mean"]
            if args.ac_only:  # DMS: only A and C report pairing state (pre-registration v3-holdout)
                reac_used = reac_used[[i for i in reac_used.index if 1 <= i <= len(r.seq) and r.seq[i - 1] in "AC"]]
            for name, arr in pr.items():
                for sh in shifts:
                    s = score(arr, lead, reac_used, window, sh)
                    if s:
                        rows.append({"series": r.series, "group": r.group, "set": r.set, "construct": r.construct,
                                     "readout": r.readout, "length": L, "shift": sh, "predictor": name,
                                     "spearman": s[0], "auroc": s[1], "n_pos": s[2], "n_replicates": d["n"]})
            if d["halves"] is not None:
                a, b = d["halves"]
                idx = [i for i in a.index if i in b.index and 1 <= i <= window and np.isfinite(a[i]) and np.isfinite(b[i])]
                if len(idx) >= MIN_POS:
                    nc.append({"series": r.series, "group": r.group, "set": r.set, "length": L,
                               "split_half_spearman": spearmanr(a[idx], b[idx]).statistic})
    pd.DataFrame(rows).to_csv(out_dir / "scores.csv", index=False)
    pd.DataFrame(nc).to_csv(out_dir / "noise_ceiling.csv", index=False)
    pd.DataFrame(runlog).to_csv(out_dir / "series_runtime.csv", index=False)
    import datetime
    import hashlib
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "src", "scripts"], capture_output=True, text=True,
                                cwd=ROOT).stdout.strip())
    data_dir = Path(args.data)
    data_hash = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(data_dir.glob("profiles*"))}
    meta_info = {"rnakf": __version__, "ViennaRNA": RNA.__version__, "python": platform.python_version(),
                 "prereg": args.prereg, "git_commit": commit, "git_dirty_src_or_scripts": dirty,
                 "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                 "data_sha256": data_hash, "data": str(data_dir.relative_to(ROOT)) if data_dir.is_relative_to(ROOT)
                 else str(data_dir), "quick": args.quick,
                 "v_nt_per_s": V, "opts": opts, "n_series": len(tasks), "n_rows": len(rows), "wall_seconds": round(time.time() - t0, 1)}
    (out_dir / "run_info.json").write_text(json.dumps(meta_info, indent=1))
    print(json.dumps(meta_info, indent=1))


if __name__ == "__main__":
    main()
