"""Summarise E-003 (structure benchmark): F1/MCC per set and predictor, paired differences with bootstrap CIs
(by family for ArchiveII, by RNA otherwise), per-nucleotide Brier scores, and base-pair probability reliability."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "experiments" / "E-003_structure_benchmark"
rng = np.random.default_rng(20261016)


def boot_diff(p: pd.DataFrame, a: str, b: str, by_family: bool):
    d = (p[a] - p[b]).to_numpy()
    if by_family:
        fam = p["family"].to_numpy()
        ufam = np.unique(fam)
        groups = [d[fam == f] for f in ufam]
        bs = [np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]).mean() for _ in range(2000)]
    else:
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
    return float(d.mean()), [float(x) for x in np.percentile(bs, [2.5, 97.5])]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    s = pd.read_csv(E / "scores.csv")
    s["family"] = s["family"].fillna("").astype(str)
    b = pd.read_csv(E / "nucleotide_brier.csv")
    rel = pd.read_csv(E / "pair_reliability.csv")
    out = {"n_rnas": s.groupby("set").id.nunique().to_dict(), "f1": {}, "mcc": {}, "diffs": {}}
    L = ["# E-003 structure benchmark — thermodynamic baseline (ViennaRNA 2.7.2, Turner 2004)", "",
         "Reference structures: bpRNA TS0, bpRNA-new, PDB TS1/TS2 (SPOT-RNA splits), ArchiveII (<= 1000 nt).",
         "'canonical' = canonical nested subset of reference pairs; 'all' = all reference pairs incl. pseudoknots and",
         "non-canonical pairs (unreachable for nested secondary-structure predictors).",
         "ORACLE = best of top-3 cluster centroids chosen using the reference (upper bound for 'alternatives contain the",
         "answer'; not a deployable predictor).", "",
         "RNAs per set: " + ", ".join(f"{k} {v}" for k, v in out["n_rnas"].items()), ""]
    for metric in ("f1", "mcc"):
        t = s.pivot_table(index=["ref", "set"], columns="predictor", values=metric, aggfunc="mean").round(3)
        out[metric] = {f"{a}|{bb}": r.to_dict() for (a, bb), r in t.iterrows()}
        L += [f"## Mean {metric.upper()}", "", t.to_markdown(), ""]
    L += ["## Paired differences (canonical reference), 95% bootstrap CI (ArchiveII resampled by family)", "",
          "| set | MEA − MFE | centroid − MFE | cluster1 − MFE | ORACLE top-3 − MFE |", "|---|---|---|---|---|"]
    for st, g in s[s.ref == "canonical"].groupby("set"):
        p = g.pivot_table(index=["id", "family"], columns="predictor", values="f1").reset_index()
        row, cells = {}, []
        for c in ("mea", "centroid", "cluster1", "ORACLE_best_of_top3_clusters"):
            est, ci = boot_diff(p, c, "mfe", st == "ArchiveII")
            row[c] = {"diff": est, "ci95": ci}
            cells.append(f"{est:+.3f} ({ci[0]:+.3f}, {ci[1]:+.3f})")
        out["diffs"][st] = row
        L.append(f"| {st} | " + " | ".join(cells) + " |")
    br = b.groupby("set")[["brier_paired_prob", "brier_mfe_binary"]].mean()
    out["brier"] = br.round(4).to_dict()
    L += ["", "## Per-nucleotide paired/unpaired Brier score (lower is better; canonical reference)", "",
          br.round(4).to_markdown(), ""]
    r = rel.groupby("bin").apply(lambda g: pd.Series({"mean_predicted_p": np.average(g.mean_p, weights=g.n),
                                                      "observed_fraction_in_reference": np.average(g.frac_true, weights=g.n),
                                                      "n_pairs": int(g.n.sum())}))
    out["reliability_all_sets"] = r.round(4).to_dict()
    L += ["## Base-pair probability reliability (pairs with p >= 0.01, all sets pooled; canonical reference)", "",
          r.round(3).to_markdown(), "",
          "Interpretation: predicted pair probabilities are over-confident — pairs predicted with high probability are",
          "present in the reference less often than predicted. Probabilities are Boltzmann probabilities under the",
          "Turner 2004 model, not calibrated probabilities of being correct.", ""]
    (E / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    (E / "summary.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
