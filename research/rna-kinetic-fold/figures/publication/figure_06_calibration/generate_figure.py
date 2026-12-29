"""Figure 6 — calibration of base-pair probabilities (E-006): reliability diagrams (raw Turner-model Boltzmann
probability vs bpRNA-fitted isotonic map) on family-held-out bpRNA-new and on PDB-derived sets.
Source: experiments/E-006_calibration/reliability_tables.csv."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RAW, CAL, GRID, MUTED = "#2a78d6", "#eb6834", "#e4e3df", "#52514e"


def main():
    r = pd.read_csv(ROOT / "experiments/E-006_calibration/reliability_tables.csv")
    r = r[r.level == "pair"].copy()
    r["panel"] = r.set.replace({"PDB_TS1": "PDB_TS1+TS2", "PDB_TS2": "PDB_TS1+TS2"})
    agg = r.groupby(["panel", "kind", "bin"]).apply(lambda g: pd.Series({
        "mean_p": (g.mean_p * g.n).sum() / g.n.sum(), "observed": (g.observed * g.n).sum() / g.n.sum(), "n": g.n.sum()})).reset_index()
    agg.to_csv(HERE / "source_data.csv", index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
    panels = ["bpRNA_new", "ArchiveII", "PDB_TS1+TS2"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=True)
    for ax, pn in zip(axes, panels):
        ax.plot([0, 1], [0, 1], color=MUTED, lw=1, ls=(0, (3, 2)))
        for kind, c, lab in (("raw", RAW, "Turner-model probability"), ("calibrated", CAL, "bpRNA-calibrated")):
            d = agg[(agg.panel == pn) & (agg.kind == kind)].sort_values("mean_p")
            ax.plot(d.mean_p, d.observed, "-o", color=c, lw=2, ms=4, label=lab)
        n_pairs = int(agg[(agg.panel == pn) & (agg.kind == "raw")].n.sum())
        ax.set_title(f"{pn}  ({n_pairs:,} candidate pairs)", loc="left", fontsize=8)
        ax.set_xlabel("predicted pair probability")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.grid(color=GRID, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("fraction in reference structure")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h + [plt.Line2D([], [], color=MUTED, ls=(0, (3, 2)))], l + ["perfect calibration"], loc="lower center",
               ncol=3, frameon=False, fontsize=7)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(HERE / "figure_06.svg")
    fig.savefig(HERE / "figure_06.png", dpi=300)
    (HERE / "metadata.json").write_text(json.dumps({"figure": "figure_06", "source": "experiments/E-006_calibration",
                                                    "fit": "bpRNA TR0 (isotonic), selected on VL0"}, indent=1))


if __name__ == "__main__":
    main()
