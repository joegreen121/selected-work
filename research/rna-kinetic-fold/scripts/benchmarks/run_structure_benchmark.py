"""E-003: base-pair accuracy and probability calibration of the thermodynamic baseline on reference structures.

Datasets (data/raw; provenance in state/data_manifest.csv):
  bpRNA TS0 (SPOT-RNA split), bpRNA-new (mxfold2; family-held-out), PDB TS1 + TS2 (SPOT-RNA), ArchiveII (<= 1000 nt).
Predictors: MFE, MEA (gamma = 1), centroid, rank-1 cluster centroid; ORACLE best-of-top-3 cluster centroids
(labelled as an oracle: it uses the reference to pick, so it measures whether alternatives contain the answer).
Metrics per RNA: precision, recall, F1, MCC over base pairs (exact match); reference pairs scored as given
("all", incl. pseudoknots/non-canonical) and canonical nested subset ("canonical").
Calibration: reliability of base-pair probabilities (p >= 0.01) and per-nucleotide paired probability (Brier).

Usage: python scripts/benchmarks/run_structure_benchmark.py [--workers 14] [--max-per-set N]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import zipfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import RNA  # noqa: E402

from rnakf.ensembles.clustering import cluster_samples  # noqa: E402
from rnakf.folding.structure_utils import pairs_from_db  # noqa: E402
from rnakf.folding.thermo import ThermoConfig, fold_equilibrium, sample_structures  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "experiments" / "E-003_structure_benchmark"
CANON = {("A", "U"), ("U", "A"), ("G", "C"), ("C", "G"), ("G", "U"), ("U", "G")}
MAX_LEN = 1000


def load_sets(max_per_set=None):
    recs = []
    z = zipfile.ZipFile(RAW / "spot_rna_bprna" / "bpRNA_dataset.zip")
    for name in sorted(n for n in z.namelist() if n.startswith("bpRNA_dataset/TS0/") and n.endswith(".st")):
        lines = [ln for ln in z.read(name).decode().splitlines() if ln and not ln.startswith("#")]
        seq, db = lines[0].strip().upper().replace("T", "U"), lines[1].strip()
        recs.append(("bpRNA_TS0", Path(name).stem, "", seq, sorted(pairs_from_db(db))))
    z = zipfile.ZipFile(RAW / "spot_rna_pdb" / "PDB_dataset.zip")
    for ts in ("TS1", "TS2"):
        for name in sorted(n for n in z.namelist() if n.startswith(f"PDB_dataset/{ts}_labels/") and not n.endswith("/")):
            pid = name.rsplit("/", 1)[1]
            seq_txt = z.read(f"PDB_dataset/{ts}_sequences/{pid}").decode().splitlines()
            seq = "".join(ln.strip() for ln in seq_txt if not ln.startswith(">")).upper().replace("T", "U")
            pairs = set()
            for ln in z.read(name).decode().splitlines():
                m = re.match(r"^\s*(\d+)\s+(\d+)\s*$", ln)
                if m:
                    i, j = sorted((int(m.group(1)), int(m.group(2))))
                    if i != j:
                        pairs.add((i, j))
            recs.append((f"PDB_{ts}", pid, "", seq, sorted(pairs)))
    for fname, set_name in (("hf_multimolecule_bprna-new", "bpRNA_new"), ("hf_multimolecule_archiveii", "ArchiveII")):
        d = pd.read_parquet(RAW / fname / "test.parquet")
        for r in d.itertuples():
            fam = getattr(r, "family", "") or ""
            try:
                pairs = sorted(pairs_from_db(r.secondary_structure))
            except ValueError:
                continue
            recs.append((set_name, r.id, fam, r.sequence.upper().replace("T", "U"), pairs))
    df = pd.DataFrame(recs, columns=["set", "id", "family", "sequence", "pairs"])
    df = df[df.sequence.str.fullmatch(r"[ACGU]+") & (df.sequence.str.len() <= MAX_LEN) & (df.sequence.str.len() >= 10)]
    if max_per_set:
        df = df.groupby("set").head(max_per_set)
    return df.reset_index(drop=True)


def bp_metrics(pred: set, ref: set, n: int) -> dict:
    tp = len(pred & ref)
    fp, fn = len(pred) - tp, len(ref) - tp
    tn = n * (n - 1) // 2 - tp - fp - fn
    p = tp / (tp + fp) if tp + fp else (1.0 if not ref else 0.0)
    r = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    den = np.sqrt(float(tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = (tp * tn - fp * fn) / den if den > 0 else 0.0
    return {"precision": p, "recall": r, "f1": f1, "mcc": mcc}


def canonical_nested(seq, pairs):
    used, out = set(), []
    for i, j in pairs:
        if (seq[i - 1], seq[j - 1]) in CANON and i not in used and j not in used and j - i > 3:
            out.append((i, j))
            used |= {i, j}
    # remove crossing pairs greedily (keep pairs not crossing any earlier-kept pair)
    nested = []
    for i, j in sorted(out, key=lambda x: x[1] - x[0]):
        if all(not (a < i < b < j or i < a < j < b) for a, b in nested):
            nested.append((i, j))
    return sorted(nested)


def run_one(rec):
    set_name, rid, fam, seq, pairs = rec
    n = len(seq)
    eq = fold_equilibrium(seq, ThermoConfig())
    fc = eq["fold_compound"]
    samples = sample_structures(fc, 500, seed=1)
    clusters = cluster_samples(samples, max_clusters=6)
    preds = {"mfe": eq["mfe"]["structure"], "mea": eq["mea"]["structure"], "centroid": eq["centroid"]["structure"],
             "cluster1": clusters[0].centroid if clusters else eq["centroid"]["structure"]}
    refs = {"all": set(pairs), "canonical": set(canonical_nested(seq, pairs))}
    out = []
    for rname, ref in refs.items():
        for pname, db in preds.items():
            out.append({"set": set_name, "id": rid, "family": fam, "length": n, "ref": rname, "predictor": pname,
                        **bp_metrics(set(pairs_from_db(db)), ref, n)})
        top3 = [bp_metrics(set(pairs_from_db(c.centroid)), ref, n) for c in clusters[:3]] or \
               [bp_metrics(set(pairs_from_db(preds["centroid"])), ref, n)]
        best = max(top3, key=lambda m: m["f1"])
        out.append({"set": set_name, "id": rid, "family": fam, "length": n, "ref": rname,
                    "predictor": "ORACLE_best_of_top3_clusters", **best})
    # calibration data (reference = canonical nested subset)
    P = eq["P"]
    ref = refs["canonical"]
    cal = [(float(P[i, j]), int((i, j) in ref)) for i in range(1, n + 1) for j in range(i + 1, n + 1) if P[i, j] >= 0.01]
    paired_ref = np.zeros(n)
    for i, j in ref:
        paired_ref[i - 1] = paired_ref[j - 1] = 1
    pp = np.array(eq["per_nucleotide"]["paired_probability"])
    brier = float(np.mean((pp - paired_ref) ** 2))
    mfe_bin = np.array([c != "." for c in preds["mfe"]], dtype=float)
    brier_mfe = float(np.mean((mfe_bin - paired_ref) ** 2))
    return out, cal, {"set": set_name, "id": rid, "length": n, "brier_paired_prob": brier, "brier_mfe_binary": brier_mfe,
                      "n_clusters": len(clusters), "mfe_probability": eq["mfe"]["probability"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--max-per-set", type=int, default=None)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_sets(args.max_per_set)
    print(df.groupby("set").size().to_string(), flush=True)
    recs = list(df.itertuples(index=False, name=None))
    order = np.argsort([-len(r[3]) for r in recs])  # longest first for load balance
    t0 = time.time()
    rows, cal, nt = [], [], []
    with Pool(args.workers) as pool:
        for k, (o, c, b) in enumerate(pool.imap_unordered(run_one, [recs[i] for i in order], chunksize=4)):
            rows += o
            cal += [(b["set"], p, y) for p, y in c]
            nt.append(b)
            if k % 500 == 0:
                print(f"{k}/{len(recs)} {time.time() - t0:.0f}s", flush=True)
    suffix = f"_max{args.max_per_set}" if args.max_per_set else ""
    pd.DataFrame(rows).to_csv(OUT / f"scores{suffix}.csv", index=False)
    pd.DataFrame(nt).to_csv(OUT / f"nucleotide_brier{suffix}.csv", index=False)
    cal = pd.DataFrame(cal, columns=["set", "p", "y"])
    cal["bin"] = np.minimum((cal.p * 10).astype(int), 9)
    rel = cal.groupby(["set", "bin"]).agg(mean_p=("p", "mean"), frac_true=("y", "mean"), n=("y", "size")).reset_index()
    rel.to_csv(OUT / f"pair_reliability{suffix}.csv", index=False)
    info = {"ViennaRNA": RNA.__version__, "n_rnas": len(recs), "max_len": MAX_LEN, "samples_per_rna": 500,
            "wall_seconds": round(time.time() - t0, 1)}
    (OUT / f"run_info{suffix}.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info))


if __name__ == "__main__":
    main()
