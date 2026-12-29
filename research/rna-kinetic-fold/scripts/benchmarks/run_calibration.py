"""E-006: calibration of base-pair and per-nucleotide probabilities (Turner-model Boltzmann probabilities -> estimated
probability that the pair / pairing state is in the reference structure).

Leakage control: maps are FIT on bpRNA TR0 (training split), the method is SELECTED on bpRNA VL0, and performance is
reported on TS0, bpRNA-new (family-held-out from TR0), PDB TS1+TS2 and ArchiveII (ArchiveII shares families with
bpRNA; reported but not independent). No test data are used for fitting or selection.

Usage: python scripts/benchmarks/run_calibration.py [--workers 14] [--n-train 3000]
Outputs: experiments/E-006_calibration/{summary.md, summary.json, calibration_maps.json}; models/release/calibration_v1.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import zipfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "benchmarks"))
import RNA  # noqa: E402

from rnakf.folding.structure_utils import pairs_from_db  # noqa: E402
from run_structure_benchmark import canonical_nested, load_sets  # noqa: E402

OUT = ROOT / "experiments" / "E-006_calibration"
RAW = ROOT / "data" / "raw"


def load_split(split: str, n: int | None, max_len: int = 500, seed: int = 0):
    z = zipfile.ZipFile(RAW / "spot_rna_bprna" / "bpRNA_dataset.zip")
    names = sorted(x for x in z.namelist() if x.startswith(f"bpRNA_dataset/{split}/") and x.endswith(".st"))
    recs = []
    for name in names:
        lines = [ln for ln in z.read(name).decode().splitlines() if ln and not ln.startswith("#")]
        seq, db = lines[0].strip().upper().replace("T", "U"), lines[1].strip()
        if set(seq) <= set("ACGU") and 10 <= len(seq) <= max_len:
            recs.append((split, Path(name).stem, "", seq, sorted(pairs_from_db(db))))
    rng = np.random.default_rng(seed)
    if n and len(recs) > n:
        recs = [recs[i] for i in sorted(rng.choice(len(recs), n, replace=False))]
    return recs


def features(rec):
    """Pair-level (p, y) for p >= 0.01 and nucleotide-level (paired prob, y)."""
    set_name, rid, fam, seq, pairs = rec
    md = RNA.md()
    fc = RNA.fold_compound(seq, md)
    _, e = fc.mfe()
    fc.exp_params_rescale(e)
    fc.pf()
    bpp = fc.bpp()
    n = len(seq)
    ref = set(canonical_nested(seq, pairs))
    pp, py = [], []
    paired = np.zeros(n)
    for i in range(1, n + 1):
        row = bpp[i]
        for j in range(i + 1, n + 1):
            p = row[j]
            if p > 0:
                paired[i - 1] += p
                paired[j - 1] += p
                if p >= 0.01:
                    pp.append(p)
                    py.append(int((i, j) in ref))
    yn = np.zeros(n)
    for i, j in ref:
        yn[i - 1] = yn[j - 1] = 1
    return set_name, np.array(pp), np.array(py), np.clip(paired, 0, 1), yn


def metrics(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    bins = np.minimum((p * 10).astype(int), 9)
    ece = sum(abs(p[bins == b].mean() - y[bins == b].mean()) * (bins == b).mean() for b in range(10) if (bins == b).any())
    return {"brier": float(np.mean((p - y) ** 2)), "log_loss": float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))),
            "ece": float(ece), "n": int(len(p))}


class Platt:
    def __init__(self):
        self.m = LogisticRegression(C=1e4)

    def fit(self, p, y):
        x = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
        self.m.fit(x[:, None], y)
        return self

    def predict(self, p):
        x = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
        return self.m.predict_proba(x[:, None])[:, 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--n-train", type=int, default=3000)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    train = load_split("TR0", args.n_train)
    val = load_split("VL0", None)
    test = list(load_sets().itertuples(index=False, name=None))
    with Pool(args.workers) as pool:
        F = {}
        for name, recs in (("train", train), ("val", val), ("test", test)):
            F[name] = pool.map(features, recs, chunksize=8)
            print(f"{name}: {len(recs)} RNAs, {time.time() - t0:.0f}s", flush=True)

    def stack(rows, level):
        if level == "pair":
            return np.concatenate([r[1] for r in rows]), np.concatenate([r[2] for r in rows])
        return np.concatenate([r[3] for r in rows]), np.concatenate([r[4] for r in rows])

    rel_rows = []
    summary, maps = {"fit": "bpRNA TR0", "n_train_rnas": len(train), "select": "bpRNA VL0", "levels": {}}, {}
    L = ["# E-006 probability calibration", "", f"Fit on bpRNA TR0 ({len(train)} RNAs <= 500 nt), method selected on "
         f"VL0 ({len(val)} RNAs), evaluated on held-out sets (no refitting).", ""]
    for level in ("pair", "nucleotide"):
        ptr, ytr = stack(F["train"], level)
        pva, yva = stack(F["val"], level)
        cands = {"isotonic": IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(ptr, ytr),
                 "platt": Platt().fit(ptr, ytr)}
        val_scores = {k: metrics(m.predict(pva), yva) for k, m in cands.items()}
        val_scores["uncalibrated"] = metrics(pva, yva)
        best = min(("isotonic", "platt"), key=lambda k: val_scores[k]["log_loss"])
        model = cands[best]
        res = {"selected": best, "validation": val_scores, "test": {}}
        sets = sorted({r[0] for r in F["test"]})
        L += [f"## {level}-level (selected on VL0: **{best}**)", "",
              "| set | Brier raw | Brier cal | log-loss raw | log-loss cal | ECE raw | ECE cal | n |", "|---|---|---|---|---|---|---|---|"]
        for st in sets:
            rows = [r for r in F["test"] if r[0] == st]
            p, y = stack(rows, level)
            pc = model.predict(p)
            for kind, pv in (("raw", p), ("calibrated", pc)):
                bins = np.minimum((pv * 10).astype(int), 9)
                for b_ in range(10):
                    sel = bins == b_
                    if sel.any():
                        rel_rows.append({"level": level, "set": st, "kind": kind, "bin": b_, "mean_p": float(pv[sel].mean()),
                                         "observed": float(y[sel].mean()), "n": int(sel.sum())})
            a, b = metrics(p, y), metrics(pc, y)
            res["test"][st] = {"raw": a, "calibrated": b}
            L.append(f"| {st} | {a['brier']:.4f} | {b['brier']:.4f} | {a['log_loss']:.4f} | {b['log_loss']:.4f} | "
                     f"{a['ece']:.4f} | {b['ece']:.4f} | {a['n']} |")
        grid = np.round(np.linspace(0, 1, 101), 2)
        maps[level] = {"method": best, "grid_p": grid.tolist(), "calibrated": np.round(model.predict(grid), 5).tolist()}
        summary["levels"][level] = res
        L.append("")
    L += ["Calibrated values estimate the probability that a pair (or pairing state) is in the reference structure",
          "for RNAs resembling bpRNA. They are applied as a monotone map for display; they are not a thermodynamic",
          "ensemble and need not sum consistently across a row of the pair matrix.", ""]
    (OUT / "summary.md").write_text("\n".join(L), encoding="utf-8")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    pd.DataFrame(rel_rows).to_csv(OUT / "reliability_tables.csv", index=False)
    maps["provenance"] = {"experiment": "E-006", "fit": "bpRNA TR0 subsample", "select": "bpRNA VL0",
                          "ViennaRNA": RNA.__version__, "energy_model": "Turner 2004", "temperature_C": 37}
    (OUT / "calibration_maps.json").write_text(json.dumps(maps, indent=1))
    rel = ROOT / "models" / "release"
    rel.mkdir(parents=True, exist_ok=True)
    (rel / "calibration_v1.json").write_text(json.dumps(maps, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
