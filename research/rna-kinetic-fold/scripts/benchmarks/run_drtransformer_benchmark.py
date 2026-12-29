"""E-002b: DrTransformer (Badelt et al. 2023) as reference kinetic predictor on the shorter E-002 conditions.

Same profiles, footprint and scoring as E-002 (pre-registration P3). DrTransformer reports occupancies at the end
of each nucleotide-extension step (t_ext = 1/v); this corresponds to dwell = 0 in the rnakf engine, so the
comparison is reported against rnakf kinetic (dwell 0) as well as the pre-registered defaults.
Only conditions whose molecule (leader + L_max - 10) is <= MAX_NT are run (DrTransformer runtime grows steeply).
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "benchmarks"))
from run_cotrans_benchmark import MIN_POS, averaged_profiles, load, score  # noqa: E402

EXE = ROOT / ".env" / "Scripts" / ("DrTransformer.exe" if sys.platform == "win32" else "DrTransformer")
OUT = ROOT / "experiments" / "E-002_cotrans_benchmark"
MAX_NT = 150
F = 14
V = 25.0
TIMEOUT_S = 1800
LINE = re.compile(r"^\s*(\d+)\s+\d+\s+([().]+)\s+(-?\d+\.\d+)\s+\[([\d.]+)\s*->\s*([\d.]+)\]")


def parse_log(text: str) -> dict[int, np.ndarray]:
    """{molecule length: unpaired probability} from end-of-step occupancies (first block per length)."""
    acc: dict[int, np.ndarray] = {}
    for ln in text.splitlines():
        m = LINE.match(ln)
        if not m:
            continue
        L, s, occ = int(m.group(1)), m.group(2), float(m.group(5))
        if len(s) != L:
            continue
        acc.setdefault(L, np.zeros(L))
        acc[L] += occ * np.array([c == "." for c in s], dtype=float)
    return acc


def run(task):
    cond, seq = task
    with tempfile.TemporaryDirectory() as td:
        try:
            p = subprocess.run([str(EXE), "--name", "x", "--logfile", "--t-ext", f"{1 / V:g}", "--t-end", f"{1 / V:g}"],
                               input=f">x\n{seq}\n", text=True, cwd=td, capture_output=True, timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            return cond, None, "timeout"
        logf = Path(td) / "x.log"
        if not logf.exists():
            return cond, None, f"no log (rc={p.returncode}): {p.stderr[-300:]}"
        return cond, parse_log(logf.read_text()), "ok"


def main():
    meta, vals = load()
    meta = meta[((meta.role == "cotranscriptional") & (meta.mutant == "wt") | (meta.role == "control_equilibrium"))
                & (~meta.ligand)].copy()
    meta["set"] = np.where(meta.role == "control_equilibrium", "control", "primary")
    prof = averaged_profiles(meta, vals)
    ci = meta.groupby("condition").agg(group=("group", "first"), set=("set", "first"),
                                       seq=("sequence", lambda s: max(s, key=len)),
                                       lead=("five_prime_leader", "first"), Lmax=("length", "max")).reset_index()
    ci["lead"] = ci["lead"].fillna("")
    ci["mol"] = ci.apply(lambda r: (r.lead + r.seq)[: len(r.lead) + r.Lmax - 10], axis=1)
    ci = ci[ci.mol.str.len() <= MAX_NT]
    print(f"DrTransformer conditions: {len(ci)}", flush=True)
    with Pool(min(14, max(1, len(ci)))) as pool:
        res = {c: (r, st) for c, r, st in pool.map(run, list(zip(ci.condition, ci.mol)))}
    rows = []
    for r in ci.itertuples():
        pred, status = res[r.condition]
        print(r.condition[:60], status, flush=True)
        if pred is None:
            continue
        lead = len(r.lead)
        for L, (reac, nrep) in prof.get(r.condition, {}).items():
            m = L - F
            if m < MIN_POS or (lead + m) not in pred:
                continue
            s = score(pred[lead + m], lead, reac, m)
            if s:
                rows.append({"condition": r.condition, "group": r.group, "set": r.set, "length": L, "F": F,
                             "n_replicates": nrep, "predictor": "drtransformer", "v": V, "dwell": 0.0,
                             "spearman": s[0], "auroc": s[1], "n_pos": s[2]})
    pd.DataFrame(rows).to_csv(OUT / "scores_drtransformer.csv", index=False)
    print(f"rows={len(rows)}")


if __name__ == "__main__":
    main()
