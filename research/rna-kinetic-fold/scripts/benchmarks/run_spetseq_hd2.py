"""E-012 H-D part 2 (pre-registered, previously omitted): for the 300 sampled transcripts, is the MATURE in vivo DMS-seq
profile better predicted by equilibrium of the full-length transcript than by equilibrium folding of each SPET-seq
intermediate (same positions)? Same reactivity definition as set B (A/C, coverage >= 50, 90% winsorised)."""
import json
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
sys.path.insert(0, str(ROOT / "scripts" / "benchmarks"))
from rnakf.data_processing.rc import read_rc  # noqa: E402
from run_spetseq import eq_unpaired, reactivity  # noqa: E402

E = ROOT / "experiments" / "E-012_holdout_spetseq"


def task(args):
    tx, seq, lengths, reac = args
    full = eq_unpaired(seq)
    rows = []
    for L in lengths:
        r = reac[reac.index <= L]
        if len(r) < 15:
            continue
        inter = eq_unpaired(seq[:L])
        for name, arr in (("full_length_eq", full), ("intermediate_eq", inter)):
            p = np.array([arr[i - 1] for i in r.index])
            rows.append({"transcript": tx, "length": L, "predictor": name,
                         "spearman": spearmanr(p, r.to_numpy()).statistic if np.std(p) > 0 else np.nan})
    return rows


def main():
    sc = pd.read_csv(E / "scores.csv")
    lens = sc.groupby("transcript").length.apply(lambda s: sorted(set(s))).to_dict()
    with tarfile.open(ROOT / "data/raw/holdout_sealed/geo_gse95567_spetseq/GSE95567_DMS-seq.rc.tar.gz") as tf:
        blob = tf.extractfile("DMS-seq/Mature.rc").read()
    with tempfile.NamedTemporaryFile(suffix=".rc", delete=False) as fh:
        fh.write(blob)
    ents, _ = read_rc(fh.name)
    Path(fh.name).unlink()
    mature = {e.transcript_id: e for e in ents}
    tasks = []
    for tx, Ls in lens.items():
        e = mature.get(tx)
        if e is None:
            continue
        reac = reactivity(e, len(e.sequence))
        if reac is not None:
            tasks.append((tx, e.sequence, Ls, reac))
    with Pool(14) as pool:
        rows = [r for rs in pool.map(task, tasks) for r in rs]
    df = pd.DataFrame(rows)
    df.to_csv(E / "hd2_scores.csv", index=False)
    t = df.pivot_table(index="transcript", columns="predictor", values="spearman", aggfunc="mean").dropna()
    d = (t.full_length_eq - t.intermediate_eq).to_numpy()
    rng = np.random.default_rng(20261016)
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
    res = {"n_transcripts": int(len(d)), "full_minus_intermediate_mean": float(d.mean()),
           "ci95": [float(x) for x in np.percentile(bs, [2.5, 97.5])], "median": float(np.median(d)),
           "prediction": "positive (mature profile better predicted by full-length equilibrium)"}
    (E / "hd2_summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
