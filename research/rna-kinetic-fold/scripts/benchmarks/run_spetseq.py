"""Hold-out set B: E. coli SPET-seq in vivo nascent RNA (GSE95567), as pre-registered in
benchmark_preregistration_v3_holdout.md (incl. the set-B feasibility amendment).

Usage: python scripts/benchmarks/run_spetseq.py [--workers 14]
Outputs: experiments/E-012_holdout_spetseq/{scores.csv, eligibility.csv, summary.json, run_info.json}
"""
from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rnakf.data_processing.rc import read_rc  # noqa: E402

SEALED = ROOT / "data" / "raw" / "holdout_sealed" / "geo_gse95567_spetseq"
OUT = ROOT / "experiments" / "E-012_holdout_spetseq"
SEED = 20261016
F = 14
V = 45.0
MIN_COV, MIN_AC, MAX_LEN, N_TX = 50, 15, 600, 300


def load_tar(name: str) -> dict[str, dict[str, bytes]]:
    """{folder: {file: bytes}} for .rc members (read into memory; never executed)."""
    out: dict = {}
    with tarfile.open(SEALED / name) as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith(".rc") and ".." not in m.name:
                parts = m.name.split("/")
                out.setdefault(parts[-2] if len(parts) > 1 else "", {})[parts[-1]] = tf.extractfile(m).read()
    return out


def parse(blob: bytes):
    with tempfile.NamedTemporaryFile(suffix=".rc", delete=False) as fh:
        fh.write(blob)
        path = fh.name
    try:
        ents, _ = read_rc(path)
    finally:
        Path(path).unlink(missing_ok=True)
    return ents


def reactivity(e, length: int):
    """counts/coverage, A/C positions with coverage >= MIN_COV, 90% winsorised scaling; 1-based positions <= length."""
    pos = [i for i in range(1, min(length, len(e.sequence)) + 1)
           if e.sequence[i - 1] in "AC" and e.coverage[i - 1] >= MIN_COV]
    if len(pos) < MIN_AC:
        return None
    r = np.array([e.counts[i - 1] / e.coverage[i - 1] for i in pos], float)
    q = np.percentile(r, 90)
    if q <= 0:
        return None
    return pd.Series(np.minimum(r / q, 1.0), index=pos)


def eq_unpaired(seq: str):
    import RNA
    fc = RNA.fold_compound(seq)
    _, e = fc.mfe()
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
    return 1 - np.clip(paired, 0, 1)


def run_transcript(task):
    from rnakf.kinetics.cotrans import KineticConfig, grow, unpaired_after_dwell, unpaired_macrostate
    tx, full_seq, inters = task  # inters: list of (k, intermediate 3' end L, reactivity Series)
    need = {L - F: L for _, L, _ in inters if L - F >= MIN_AC}
    kin = {}
    if need:
        cfg = KineticConfig()
        mol = full_seq[: max(need)]
        times = (np.arange(1, len(mol) + 1) + F) / V
        cache = {}

        def cb(m, states, p, E):
            if m in need:
                kin[m] = (unpaired_after_dwell(states, p, E, cfg, 0.0),
                          unpaired_macrostate(states, p, E, cfg, 0.0, cache=cache))
        grow(mol, times, cfg, cb, start_len=min(len(mol), 8))
    rows = []
    mature_up = eq_unpaired(full_seq)
    for k, L, reac in inters:
        m = L - F
        if m < MIN_AC:
            continue
        r = reac[reac.index <= m]
        if len(r) < MIN_AC:
            continue
        preds = {"P0_eq_full": eq_unpaired(full_seq[:L]), "P1_eq_footprint": eq_unpaired(full_seq[:m]),
                 "Pmature_eq_fulllength": mature_up}
        if m in kin:
            preds["K_kinetic"], preds["H1_macrostate"] = kin[m]
        for name, arr in preds.items():
            p = np.array([arr[i - 1] for i in r.index])
            rho = spearmanr(p, r.to_numpy()).statistic if np.std(p) > 0 and np.std(r) > 0 else np.nan
            rows.append({"transcript": tx, "intermediate": k, "length": L, "predictor": name, "spearman": rho,
                         "n_pos": len(r)})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    spet = load_tar("GSE95567_SPET-seq.rc.tar.gz")
    elig, tasks, notes = [], [], set()
    for tx, files in spet.items():
        inters = []
        full = None
        for fn, blob in files.items():
            k = int(fn.split(".")[0])
            ents = parse(blob)
            if not ents:
                continue
            e = ents[0]
            if full is None or len(e.sequence) > len(full):
                full = e.sequence
            covered = np.where(e.coverage > 0)[0]
            L = len(e.sequence)
            if len(covered) and covered[-1] + 1 < L:
                notes.add("intermediate 3' end taken from last covered position")
                L = int(covered[-1] + 1)
            reac = reactivity(e, L)
            if reac is not None:
                inters.append((k, L, reac))
        ok = full is not None and len(full) <= MAX_LEN and len(inters) >= 3
        elig.append({"transcript": tx, "length": len(full) if full else 0, "n_eligible_intermediates": len(inters),
                     "eligible": ok})
        if ok:
            tasks.append((tx, full, sorted(inters)))
    pd.DataFrame(elig).to_csv(OUT / "eligibility.csv", index=False)
    rng = np.random.default_rng(SEED)
    if len(tasks) > N_TX:
        tasks = [tasks[i] for i in sorted(rng.choice(len(tasks), N_TX, replace=False))]
    print(f"eligible={sum(e['eligible'] for e in elig)} sampled={len(tasks)} notes={notes}", flush=True)
    rows = []
    with Pool(args.workers) as pool:
        for r in pool.imap_unordered(run_transcript, tasks, chunksize=2):
            rows += r
    sc = pd.DataFrame(rows)
    sc.to_csv(OUT / "scores.csv", index=False)
    # transcript-level aggregation, then bootstrap over transcripts
    tx = sc.pivot_table(index="transcript", columns="predictor", values="spearman", aggfunc="mean")

    def boot(d, levels):
        d = d.dropna().to_numpy()
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
        return float(d.mean()), [float(x) for x in np.percentile(bs, levels)], int(len(d))

    summ = {"n_transcripts": int(tx.shape[0]), "notes": sorted(notes),
            "mean_by_predictor": {c: round(float(tx[c].mean()), 4) for c in tx.columns},
            "HA_P1_minus_P0": boot(tx.P1_eq_footprint - tx.P0_eq_full, (2.5, 97.5))}
    if "K_kinetic" in tx:
        est, ci90, n = boot(tx.K_kinetic - tx.P1_eq_footprint, (5, 95))
        summ["HB_K_minus_P1"] = {"estimate": est, "ci90": ci90, "n": n,
                                 "equivalent_within_0.03": ci90[0] > -0.03 and ci90[1] < 0.03}
        summ["H1_minus_P1"] = boot(tx.H1_macrostate - tx.P1_eq_footprint, (2.5, 97.5))
    summ["HD_P1_minus_mature_fulllength_on_nascent"] = boot(tx.P1_eq_footprint - tx.Pmature_eq_fulllength, (2.5, 97.5))
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (OUT / "run_info.json").write_text(json.dumps({"prereg": "reports/validation/benchmark_preregistration_v3_holdout.md",
                                                   "git_commit": commit, "seed": SEED, "F": F, "v_nt_s": V,
                                                   "wall_seconds": round(time.time() - t0, 1)}, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
