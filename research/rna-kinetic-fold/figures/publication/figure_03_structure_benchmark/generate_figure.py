"""Figure 3 — structure benchmark (E-003): F1 (canonical reference) by test set and predictor, with paired
differences vs MFE and 95% bootstrap CIs. Source: experiments/E-003_structure_benchmark/{scores.csv, summary.json}."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
E = ROOT / "experiments" / "E-003_structure_benchmark"
COL = {"mfe": "#2a78d6", "mea": "#eb6834", "centroid": "#1baf7a", "cluster1": "#eda100",
       "ORACLE_best_of_top3_clusters": "#6250d6"}
LAB = {"mfe": "MFE", "mea": "MEA", "centroid": "centroid", "cluster1": "top cluster centroid",
       "ORACLE_best_of_top3_clusters": "best of top-3 clusters (oracle)"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
SETS = ["bpRNA_TS0", "bpRNA_new", "ArchiveII", "PDB_TS1", "PDB_TS2"]


def main():
    s = pd.read_csv(E / "scores.csv")
    s = s[s.ref == "canonical"]
    summ = json.loads((E / "summary.json").read_text())
    t = s.groupby(["set", "predictor"]).f1.mean().unstack()
    n = s.groupby("set").id.nunique()
    rows = []
    for st in SETS:
        for pr in COL:
            d = summ["diffs"][st].get(pr) if pr != "mfe" else {"diff": 0.0, "ci95": [0.0, 0.0]}
            rows.append({"set": st, "predictor": pr, "mean_f1": t.loc[st, pr], "diff_vs_mfe": d["diff"],
                         "ci_lo": d["ci95"][0], "ci_hi": d["ci95"][1], "n_rnas": int(n[st])})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "source_data.csv", index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw={"width_ratios": [1.1, 1]})
    w = 0.16
    for k, pr in enumerate(COL):
        d = df[df.predictor == pr]
        a.bar([x + (k - 2) * w for x in range(len(SETS))], d.mean_f1, w * 0.9, color=COL[pr], label=LAB[pr])
    a.set_xticks(range(len(SETS)))
    a.set_xticklabels([x.replace("_", "\n") + f"\n(n={n[x]})" for x in SETS], fontsize=7)
    a.set_ylabel("mean base-pair F1")
    a.set_ylim(0, 1)
    a.grid(axis="y", color=GRID, lw=0.6)
    for k, pr in enumerate([p for p in COL if p != "mfe"]):
        d = df[df.predictor == pr]
        y = [i + (k - 1.5) * 0.18 for i in range(len(SETS))]
        b.errorbar(d.diff_vs_mfe, y, xerr=[d.diff_vs_mfe - d.ci_lo, d.ci_hi - d.diff_vs_mfe], fmt="o", ms=4,
                   color=COL[pr], capsize=2, lw=1.2)
    b.axvline(0, color=MUTED, lw=1)
    b.set_yticks(range(len(SETS)))
    b.set_yticklabels(SETS, fontsize=7)
    b.invert_yaxis()
    b.set_xlabel("F1 difference vs MFE (95% CI)")
    b.grid(axis="x", color=GRID, lw=0.6)
    for ax in (a, b):
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    fig.legend(*a.get_legend_handles_labels(), loc="lower center", ncol=5, frameon=False, fontsize=7)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(HERE / "figure_03.svg")
    fig.savefig(HERE / "figure_03.png", dpi=300)
    (HERE / "metadata.json").write_text(json.dumps({"figure": "figure_03", "source": str(E.relative_to(ROOT)),
                                                    "data_kind": "model predictions scored against reference structures"}, indent=1))


if __name__ == "__main__":
    main()
