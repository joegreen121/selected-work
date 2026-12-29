"""E-013: polymerase speed vs folding speed on known structures (reports/validation/E-013_preregistration_speed_vs_folding.md).

Usage: python scripts/benchmarks/run_e013_known_structures.py [--workers 14]
Outputs: experiments/E-013_speed_vs_folding/{per_rna.csv, summary.json, run_info.json}
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "benchmarks"))
import RNA  # noqa: E402

from rnakf.folding.structure_utils import db_from_pairs, pairs_from_db  # noqa: E402
from rnakf.kinetics.cotrans import KineticConfig, _Energy, simulate  # noqa: E402
from rnakf.kinetics.timing import TranscriptionScenario  # noqa: E402
from run_structure_benchmark import bp_metrics, canonical_nested, load_sets  # noqa: E402

OUT = ROOT / "experiments" / "E-013_speed_vs_folding"
SEED = 20261025
SPEEDS = (10.0, 40.0, 200.0)
RT = 0.0019872 * 310.15


def kinetic_final(seq: str, v: float):
    tsc = TranscriptionScenario(rate_median_kb_min=v * 60 / 1000, rate_sigma_ln=0, exit_offset_nt=15,
                                termination_dwell_s=0, rate_source="user-specified (benchmark setting)")
    cfg = KineticConfig(post_transcription_s=60.0)
    snap = simulate(seq, tsc, None, cfg).snapshots[-1]
    states = sorted(snap.states, key=lambda x: -x[2])
    top = states[0][0]
    n = len(seq)
    pp = {}
    for s, _e, w in states:
        for p in pairs_from_db(s):
            pp[p] = pp.get(p, 0.0) + w
    kpp = db_from_pairs([p for p, w in pp.items() if w > 0.5], n)
    return top, kpp, states[0][2]


def run_one(rec):
    set_name, rid, fam, seq, pairs = rec
    n = len(seq)
    ref = set(canonical_nested(seq, pairs))
    md = RNA.md()
    fc = RNA.fold_compound(seq, md)
    mfe, e_mfe = fc.mfe()
    fc.exp_params_rescale(e_mfe)
    fc.pf()
    mea, _ = fc.MEA()
    row = {"set": set_name, "id": rid, "family": fam, "length": n,
           "f1_mfe": bp_metrics(set(pairs_from_db(mfe)), ref, n)["f1"],
           "f1_mea": bp_metrics(set(pairs_from_db(mea)), ref, n)["f1"]}
    for v in SPEEDS:
        top, kpp, occ = kinetic_final(seq, v)
        row[f"f1_ktop_v{int(v)}"] = bp_metrics(set(pairs_from_db(top)), ref, n)["f1"]
        row[f"f1_kpp_v{int(v)}"] = bp_metrics(set(pairs_from_db(kpp)), ref, n)["f1"]
        row[f"ktop_occ_v{int(v)}"] = occ
        if v == 40.0:
            E = _Energy(seq, KineticConfig())
            if top == mfe:
                B = 0.0
            else:
                B = max(0.0, E.saddle(top, mfe) - E.energy(top))
            tau = 1.0 / (2e5 * math.exp(-B / RT))
            row.update({"ktop_equals_mfe": top == mfe, "barrier_kcal": round(B, 2), "tau_s": tau,
                        "regime": "trapped" if (top != mfe and tau > 60.0) else "equilibrated",
                        "bpdist_ktop_mfe": RNA.bp_distance(top, mfe)})
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_sets()
    df = df[(df.sequence.str.len() >= 30) & (df.sequence.str.len() <= 200)]
    rng = np.random.default_rng(SEED)
    parts = []
    for st, g in df.groupby("set"):
        if st.startswith("PDB"):
            parts.append(g)
        elif st in ("bpRNA_TS0", "ArchiveII"):
            parts.append(g.iloc[sorted(rng.choice(len(g), min(200, len(g)), replace=False))])
    sel = pd.concat(parts)
    sel = sel.assign(set=sel.set.replace({"PDB_TS1": "PDB", "PDB_TS2": "PDB"}))
    recs = list(sel.itertuples(index=False, name=None))
    print(f"RNAs: {sel.groupby('set').size().to_dict()}", flush=True)
    t0 = time.time()
    with Pool(args.workers) as pool:
        rows = pool.map(run_one, sorted(recs, key=lambda r: -len(r[3])), chunksize=1)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "per_rna.csv", index=False)

    def boot(d: pd.DataFrame, col, fam: bool):
        x = (d[col] - d.f1_mfe).to_numpy()
        if fam:
            groups = [x[(d.family == f).to_numpy()] for f in d.family.unique()]
            bs = [np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]).mean() for _ in range(4000)]
        else:
            bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)]
        return {"mean": float(x.mean()), "ci95": [float(q) for q in np.percentile(bs, [2.5, 97.5])], "n": int(len(x))}

    summ = {"by_set": {}, "trapped": {}, "speed": {}}
    for st, g in res.groupby("set"):
        fam = st == "ArchiveII"
        summ["by_set"][st] = {c: boot(g, c, fam) for c in ("f1_ktop_v40", "f1_kpp_v40", "f1_mea")}
        summ["speed"][st] = {f"v{int(v)}": float((g[f"f1_ktop_v{int(v)}"] - g.f1_mfe).mean()) for v in SPEEDS}
    passing = sum(1 for st, d in summ["by_set"].items() if d["f1_ktop_v40"]["mean"] > 0.01 and d["f1_ktop_v40"]["ci95"][0] > 0)
    summ["primary_decision"] = "kinetic folding improves prediction of known structures" if passing >= 2 else \
        "no demonstrated improvement"
    tr = res[res.regime == "trapped"]
    summ["trapped"] = {"n": int(len(tr)), "fraction": float(len(tr) / len(res)),
                       "ktop_minus_mfe": boot(tr, "f1_ktop_v40", False) if len(tr) > 5 else None}
    eq = res[res.regime == "equilibrated"]
    summ["equilibrated"] = {"n": int(len(eq)), "ktop_minus_mfe": boot(eq, "f1_ktop_v40", False) if len(eq) > 5 else None}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (OUT / "run_info.json").write_text(json.dumps({"prereg": "reports/validation/E-013_preregistration_speed_vs_folding.md",
                                                   "git_commit": commit, "seed": SEED, "speeds_nt_s": SPEEDS,
                                                   "wall_seconds": round(time.time() - t0, 1)}, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
