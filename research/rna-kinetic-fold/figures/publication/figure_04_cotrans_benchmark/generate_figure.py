"""Figure 4 — cotranscriptional probing benchmark (E-007, engine v0.2, pre-registration v3-dev): mean Spearman per
RNA group and predictor, and contrasts vs P1 (footprint equilibrium) with block-bootstrap 95% CIs.
Source: experiments/E-007_v3dev/{scores.csv, summary_P1_eq_footprint_profile.json, noise_ceiling.csv}."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
E = ROOT / "experiments" / "E-007_v3dev"
PRED = [("P0_eq_full", "equilibrium, full length", "#9a9893"), ("P1_eq_footprint", "equilibrium, footprint-truncated", "#2a78d6"),
        ("K_kinetic", "kinetic engine (v0.2)", "#eb6834"), ("H1_macrostate", "kinetic macrostates (H1, post hoc)", "#1baf7a"),
        ("P3_drtransformer", "DrTransformer (<=150 nt)", "#6250d6")]
GROUPS = ["fluoride_Bce", "ZTP_Cbe", "SRP_Eco", "CBAG4P_Cba"]
GRID, MUTED = "#e4e3df", "#52514e"


def main():
    s = pd.read_csv(E / "scores.csv")
    s = s[(s["shift"] == 0) & (s.set == "primary")]
    m = s.groupby(["group", "predictor"]).spearman.mean().unstack()
    nc = pd.read_csv(E / "noise_ceiling.csv")
    ceil = nc[nc.set == "primary"].groupby("group").split_half_spearman.mean()
    summ = json.loads((E / "summary_P1_eq_footprint_profile.json").read_text())["results"]["spearman_shift0"]
    rows = []
    for g in GROUPS:
        for p, lab, _ in PRED:
            d = summ.get(p, {}).get("by_group", {}).get(g) if p != "P1_eq_footprint" else {"delta": 0, "ci95": [0, 0]}
            rows.append({"group": g, "predictor": p, "mean_spearman": m.loc[g].get(p), "noise_ceiling": ceil.get(g),
                         "delta_vs_P1": d["delta"] if d else None, "ci_lo": d["ci95"][0] if d else None,
                         "ci_hi": d["ci95"][1] if d else None})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "source_data.csv", index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.3))
    w = 0.16
    for k, (p, lab, c) in enumerate(PRED):
        d = df[df.predictor == p]
        a.bar([x + (k - 2) * w for x in range(len(GROUPS))], d.mean_spearman.fillna(0), w * 0.9, color=c, label=lab)
    for x, g in enumerate(GROUPS):
        if g in ceil:
            a.hlines(ceil[g], x - 0.45, x + 0.45, color="#0b0b0b", lw=1.2, linestyles=(0, (2, 1)))
    a.set_xticks(range(len(GROUPS)))
    a.set_xticklabels([g.replace("_", "\n") for g in GROUPS], fontsize=7)
    a.set_ylabel("mean Spearman (unpaired vs reactivity)")
    a.set_ylim(0, 1)
    a.grid(axis="y", color=GRID, lw=0.6)
    for k, (p, lab, c) in enumerate([x for x in PRED if x[0] not in ("P1_eq_footprint",)]):
        d = df[(df.predictor == p) & df.delta_vs_P1.notna()]
        y = [GROUPS.index(g) + (k - 1.5) * 0.18 for g in d.group]
        b.errorbar(d.delta_vs_P1, y, xerr=[d.delta_vs_P1 - d.ci_lo, d.ci_hi - d.delta_vs_P1], fmt="o", ms=4, color=c,
                   capsize=2, lw=1.2)
    b.axvline(0, color=MUTED, lw=1)
    b.axvspan(-0.03, 0.03, color=GRID, alpha=0.5, lw=0)
    b.set_yticks(range(len(GROUPS)))
    b.set_yticklabels(GROUPS, fontsize=7)
    b.invert_yaxis()
    b.set_xlabel("difference vs footprint equilibrium (Spearman, 95% CI)")
    b.xaxis.set_major_locator(plt.MaxNLocator(5))
    for ax in (a, b):
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    h, l = a.get_legend_handles_labels()
    h.append(plt.Line2D([], [], color="#0b0b0b", lw=1.2, ls=(0, (2, 1))))
    l.append("replicate noise ceiling")
    h.append(plt.Rectangle((0, 0), 1, 1, color=GRID))
    l.append("|Δ| < 0.03 (pre-registered minimum effect)")
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=7)
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(HERE / "figure_04.svg")
    fig.savefig(HERE / "figure_04.png", dpi=300)
    (HERE / "metadata.json").write_text(json.dumps({"figure": "figure_04", "source": "experiments/E-007_v3dev",
                                                    "prereg": "reports/validation/benchmark_preregistration_v3_dev.md",
                                                    "data_kind": "measured reactivities vs model predictions"}, indent=1))


if __name__ == "__main__":
    main()
