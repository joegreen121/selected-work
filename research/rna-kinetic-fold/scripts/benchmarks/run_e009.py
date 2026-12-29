"""E-009: WT vs slow (R749H) Pol II nascent RNA structure (GSE149018), as pre-registered in
reports/validation/E-009_preregistration_slow_polII.md.

Stages (run in order; each stage writes to experiments/E-009_slow_polII/):
  extract  - extract the needed bedgraphs from the GEO tarball (listed by name; nothing executed)
  windows  - build 100-nt windows on protein-coding genes; compute observed ΔDMS and ΔPIP per window
  gate     - cross-assay gate (Spearman ΔDMS vs ΔPIP < 0, gene-block bootstrap CI < 0)
  predict  - ONLY if the gate passed: kinetic predictions for sampled windows; primary test
Usage: python scripts/benchmarks/run_e009.py <stage> [--workers 14]
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import tarfile
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
RAW = ROOT / "data" / "raw" / "GSE149018"
HG = ROOT / "data" / "raw" / "hg19"
OUT = ROOT / "experiments" / "E-009_slow_polII"
NEEDED = ["WT_pos_dms_bgsub.bedgraph", "WT_neg_dms_bgsub.bedgraph", "R749H_pos_dms_bgsub.bedgraph",
          "R749H_neg_dms_bgsub.bedgraph", "WT_pos_structure_score_no_FP.bedgraph",
          "WT_neg_structure_score_no_FP.bedgraph", "R749H_pos_structure_score_no_FP.bedgraph",
          "R749H_neg_structure_score_no_FP.bedgraph", "WT_tNetSeq_rep1.bedgraph", "WT_tNetSeq_rep2.bedgraph",
          "WT_tNetSeq_rep3.bedgraph"]
WIN = 100
SEED = 20261016


def stage_extract():
    dest = RAW / "extracted"
    dest.mkdir(exist_ok=True)
    with tarfile.open(RAW / "GSE149018_processed_data_files.tar.gz") as tf:
        members = tf.getmembers()
        names = [m.name for m in members]
        (OUT / "tar_members.txt").write_text("\n".join(names))
        for m in members:
            base = Path(m.name).name
            if any(base == n or base.startswith(n.replace(".bedgraph", "")) for n in NEEDED) and m.isfile():
                if ".." in m.name or m.name.startswith(("/", "\\")):
                    raise ValueError(f"unsafe member path {m.name}")
                with tf.extractfile(m) as src, open(dest / base, "wb") as dst:
                    dst.write(src.read())
    print("extracted:", sorted(p.name for p in dest.iterdir()))


def _chunks(path: Path, chunksize: int = 5_000_000):
    # comment="t" drops UCSC "track ..." lines (chromosome names and numbers never contain "t")
    return pd.read_csv(path, sep="\t", header=None, comment="t", usecols=[0, 1, 2, 3],
                       names=["chrom", "start", "end", "value"], dtype={"chrom": str}, chunksize=chunksize)


def gene_intervals(G: pd.DataFrame, strand: str) -> dict:
    """{chrom: (merged starts0, merged ends0)} for genes on `strand` (0-based half-open)."""
    out = {}
    for chrom, g in G[G.strand == strand].groupby("chrom"):
        iv = sorted(zip(g.start - 1, g.end))
        ms, me = [], []
        for s, e in iv:
            if ms and s <= me[-1]:
                me[-1] = max(me[-1], e)
            else:
                ms.append(s)
                me.append(e)
        out[chrom] = (np.array(ms), np.array(me))
    return out


def read_bedgraph(path: Path, iv: dict) -> dict:
    """Stream a bedgraph and keep only intervals overlapping `iv`; returns {chrom: (sorted 1-based pos, values)}."""
    parts: dict = defaultdict(list)
    for ch in _chunks(path):
        for chrom, g in ch.groupby("chrom"):
            if chrom not in iv:
                continue
            ms, me = iv[chrom]
            k = np.searchsorted(ms, g.end.to_numpy(), side="left") - 1
            keep = (k >= 0) & (me[np.clip(k, 0, None)] > g.start.to_numpy())
            if keep.any():
                parts[chrom].append(g[keep])
    out = {}
    for chrom, lst in parts.items():
        g = pd.concat(lst)
        lens = (g.end - g.start).to_numpy()
        pos = np.repeat(g.start.to_numpy(), lens) + np.concatenate([np.arange(n) for n in lens]) + 1
        val = np.repeat(g.value.to_numpy(), lens)
        o = np.argsort(pos, kind="stable")
        out[chrom] = (pos[o], val[o])
    return out


def window_coverage(path: Path, win: pd.DataFrame) -> np.ndarray:
    """Sum of coverage x overlap for each window (rows: chrom, g0, g1 genomic 1-based inclusive), streaming."""
    tot = np.zeros(len(win))
    by = {c: (g.g0.to_numpy() - 1, g.g1.to_numpy(), g.index.to_numpy()) for c, g in win.groupby("chrom")}
    for ch in _chunks(path):
        for chrom, g in ch.groupby("chrom"):
            if chrom not in by:
                continue
            ws, we, wi = by[chrom]
            o = np.argsort(ws)
            ws, we, wi = ws[o], we[o], wi[o]
            s, e, v = g.start.to_numpy(), g.end.to_numpy(), g.value.to_numpy()
            a = np.searchsorted(we, s, side="right")
            valid = a < len(ws)
            ac = np.clip(a, 0, len(ws) - 1)
            inside = valid & (ws[ac] <= s) & (e <= we[ac])  # row fully inside one window (vectorised)
            np.add.at(tot, wi[ac[inside]], v[inside] * (e[inside] - s[inside]))
            rest = np.where(valid & ~inside & (ws[ac] < e))[0]  # partial overlaps (rare): exact loop
            for r in rest:
                k = a[r]
                while k < len(ws) and ws[k] < e[r]:
                    tot[wi[k]] += v[r] * (min(e[r], we[k]) - max(s[r], ws[k]))
                    k += 1
    return tot


def genes():
    rows = []
    with gzip.open(HG / "gencode.v19.annotation.gtf.gz", "rt") as fh:
        for ln in fh:
            if ln.startswith("#"):
                continue
            f = ln.split("\t")
            if f[2] != "gene" or 'gene_type "protein_coding"' not in f[8]:
                continue
            gid = f[8].split('gene_id "')[1].split('"')[0]
            name = f[8].split('gene_name "')[1].split('"')[0]
            rows.append((f[0], int(f[3]), int(f[4]), f[6], gid, name))
    g = pd.DataFrame(rows, columns=["chrom", "start", "end", "strand", "gene_id", "gene"])
    # drop genes overlapping an antisense gene (strand-ambiguous tracks)
    keep = []
    for chrom, gg in g.groupby("chrom"):
        gg = gg.sort_values("start")
        arr = gg[["start", "end", "strand"]].to_numpy()
        for k, (s, e, st) in enumerate(arr):
            ov = (arr[:, 0] <= e) & (arr[:, 1] >= s) & (arr[:, 2] != st)
            keep.append(not ov.any())
    return g.sort_values(["chrom", "start"]).reset_index(drop=True)[keep]


def stage_windows():
    import pyfaidx
    ex = RAW / "extracted"
    G = genes()
    iv = {"pos": gene_intervals(G, "+"), "neg": gene_intervals(G, "-")}
    tracks = {}
    for n in NEEDED:
        if "tNetSeq" in n:
            continue  # coverage handled per window by streaming (memory)
        tracks[n] = read_bedgraph(ex / n, iv["pos" if "_pos_" in n else "neg"])
        print("read", n, flush=True)
    fa = pyfaidx.Fasta(str(HG / "hg19.fa"))
    rows = []
    for gr in G.itertuples():
        s = "pos" if gr.strand == "+" else "neg"

        def vals(name):
            t_ = tracks[name].get(gr.chrom)
            if t_ is None:
                return {}
            pos, val = t_
            a, b = np.searchsorted(pos, gr.start, "left"), np.searchsorted(pos, gr.end, "right")
            return dict(zip(pos[a:b].tolist(), val[a:b].tolist()))

        dw, dm = vals(f"WT_{s}_dms_bgsub.bedgraph"), vals(f"R749H_{s}_dms_bgsub.bedgraph")
        if len(dw) < 20 or len(dm) < 20:
            continue
        pw, pm = vals(f"WT_{s}_structure_score_no_FP.bedgraph"), vals(f"R749H_{s}_structure_score_no_FP.bedgraph")
        seq = str(fa[gr.chrom][gr.start - 1:gr.end]).upper().replace("T", "U")
        if gr.strand == "-":
            seq = seq[::-1].translate(str.maketrans("ACGU", "UGCA"))
        off = (lambda p_: p_ - gr.start) if gr.strand == "+" else (lambda p_: gr.end - p_)
        acw = np.array([v for p_, v in dw.items() if seq[off(p_)] in "AC"])
        acm = np.array([v for p_, v in dm.items() if seq[off(p_)] in "AC"])
        if len(acw) < 20 or len(acm) < 20:
            continue
        qw, qm = np.percentile(acw, 95), np.percentile(acm, 95)
        if qw <= 0 or qm <= 0:
            continue
        L = gr.end - gr.start + 1
        for w0 in range(0, L - WIN + 1, WIN):
            gpos = [gr.start + w0 + k if gr.strand == "+" else gr.end - w0 - k for k in range(WIN)]
            wac = [p_ for p_ in gpos if p_ in dw and p_ in dm and seq[off(p_)] in "AC"]
            if len(wac) < 20:
                continue
            d_dms = np.mean([min(dm[p_] / qm, 1) for p_ in wac]) - np.mean([min(dw[p_] / qw, 1) for p_ in wac])
            pip = [p_ for p_ in gpos if p_ in pw and p_ in pm]
            d_pip = np.mean([pm[p_] - pw[p_] for p_ in pip]) if len(pip) >= 10 else np.nan
            rows.append({"gene_id": gr.gene_id, "gene": gr.gene, "chrom": gr.chrom, "strand": gr.strand,
                         "g0": min(gpos), "g1": max(gpos), "window_start_offset": w0, "n_ac": len(wac),
                         "delta_dms": d_dms, "delta_pip": d_pip, "window_seq": seq[w0:w0 + WIN],
                         "context_seq": seq[max(0, w0 - 150):w0 + WIN]})
    df = pd.DataFrame(rows)
    print(f"candidate windows (before coverage filter)={len(df)}", flush=True)
    cov = np.zeros(len(df))
    for r in (1, 2, 3):
        cov += window_coverage(ex / f"WT_tNetSeq_rep{r}.bedgraph", df) / 3
        print("coverage rep", r, flush=True)
    df["wt_tnet_mean_cov"] = cov / WIN
    df = df[df.wt_tnet_mean_cov >= 1].reset_index(drop=True)
    df.to_csv(OUT / "windows.csv.gz", index=False)
    print(f"windows={len(df)} genes={df.gene_id.nunique() if len(df) else 0}")


def gene_block_boot(df, fn, n=2000):
    rng = np.random.default_rng(SEED)
    genes_ = df.gene_id.unique()
    idx = {g: np.where(df.gene_id.to_numpy() == g)[0] for g in genes_}
    est = fn(df)
    bs = []
    for _ in range(n):
        pick = rng.choice(genes_, len(genes_))
        bs.append(fn(df.iloc[np.concatenate([idx[g] for g in pick])]))
    return est, np.percentile(bs, [2.5, 97.5]).tolist()


def stage_gate():
    df = pd.read_csv(OUT / "windows.csv.gz").dropna(subset=["delta_dms", "delta_pip"])
    rho = lambda d: spearmanr(d.delta_dms, d.delta_pip).statistic  # noqa: E731
    est, ci = gene_block_boot(df, rho)
    passed = bool(est < 0 and ci[1] < 0)
    res = {"n_windows": len(df), "n_genes": int(df.gene_id.nunique()), "spearman_ddms_dpip": est, "ci95": ci,
           "gate_passed": passed, "rule": "Spearman(ΔDMS, ΔPIP) < 0 with gene-block 95% CI < 0"}
    (OUT / "gate.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def _predict_one(task):
    from rnakf.kinetics.cotrans import KineticConfig, _propagate, grow
    ctx, wlen, ratio = task
    cfg = KineticConfig()
    v_wt = 2500 / 60.0
    out = {}
    for label, v in (("wt", v_wt), ("slow", v_wt * ratio)):
        times = (np.arange(1, len(ctx) + 1) + 15) / v
        holder = {}

        def cb(m, states, p, E):
            if m == len(ctx):
                holder["s"] = (states, p, E)

        grow(ctx, times, cfg, cb, start_len=min(len(ctx), 20))
        states, p, E = holder["s"]
        acc = np.zeros(len(ctx))
        for d in (50, 200, 500, 1000):
            q = _propagate(states, p, E, cfg, d / v)
            for s, w in zip(states, q):
                acc += w * np.array([c == "." for c in s], dtype=float) / 4
        out[label] = acc[-wlen:]
    return out


def stage_predict(workers: int, ratio: float):
    gate = json.loads((OUT / "gate.json").read_text())
    if not gate["gate_passed"]:
        print("Gate failed: E-009 is uninformative for model testing (pre-registered stop).")
        return
    df = pd.read_csv(OUT / "windows.csv.gz").dropna(subset=["delta_dms"])
    df = df.groupby("gene_id", group_keys=False).apply(lambda g: g.sample(min(len(g), 5), random_state=SEED))
    df = df.sample(min(len(df), 2000), random_state=SEED).reset_index(drop=True)
    tasks = [(c, len(w), ratio) for c, w in zip(df.context_seq, df.window_seq)]
    with Pool(workers) as pool:
        preds = pool.map(_predict_one, tasks, chunksize=4)
    pd_ = []
    for w, pr in zip(df.window_seq, preds):
        ac = np.array([c in "AC" for c in w])
        pd_.append(float((pr["slow"][ac] - pr["wt"][ac]).mean()))
    df["pred_delta_unpaired"] = pd_
    df.to_csv(OUT / f"predictions_ratio{ratio}.csv.gz", index=False)
    rho = lambda d: spearmanr(d.pred_delta_unpaired, d.delta_dms).statistic  # noqa: E731
    est, ci = gene_block_boot(df, rho)
    res = {"ratio": ratio, "n_windows": len(df), "n_genes": int(df.gene_id.nunique()),
           "spearman_pred_vs_observed": est, "ci95": ci, "skill": bool(est > 0 and ci[0] > 0),
           "fraction_pred_abs_gt_0.05": float((df.pred_delta_unpaired.abs() > 0.05).mean())}
    (OUT / f"primary_ratio{ratio}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["extract", "windows", "gate", "predict"])
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--ratio", type=float, default=0.5)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"extract": stage_extract, "windows": stage_windows, "gate": stage_gate}.get(
        a.stage, lambda: stage_predict(a.workers, a.ratio))()


if __name__ == "__main__":
    main()
