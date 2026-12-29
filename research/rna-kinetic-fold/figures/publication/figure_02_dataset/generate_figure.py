"""Figure 2 — benchmark data composition. (a) cotranscriptional probing benchmark v2: usable profiles by RNA group,
role and method; (b) structure benchmark RNAs per set and length distribution. Sources: data/benchmarks/
cotrans_probing_v2/profiles_meta.csv; experiments/E-003_structure_benchmark/nucleotide_brier.csv."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GRID = "#e4e3df"
COL = {"SHAPE-Seq cotranscriptional": "#2a78d6", "TECprobe cotranscriptional": "#eb6834",
       "equilibrium-refolded control": "#1baf7a", "ligand present (excluded)": "#c3c2b7"}


def main():
    m = pd.read_csv(ROOT / "data/benchmarks/cotrans_probing_v2/profiles_meta.csv")
    m = m[(m.status == "ok") & (m.quality == "ok")]
    def cat(r):
        if r.ligand:
            return "ligand present (excluded)"
        if r.role == "control_equilibrium":
            return "equilibrium-refolded control"
        return ("TECprobe" if "TECprobe" in str(r.method) else "SHAPE-Seq") + " cotranscriptional"
    m["category"] = m.apply(cat, axis=1)
    a_df = m.groupby(["group", "category"]).size().unstack(fill_value=0)[list(COL)]
    b = pd.read_csv(ROOT / "experiments/E-003_structure_benchmark/nucleotide_brier.csv")
    a_df.to_csv(HERE / "source_data_cotrans.csv")
    b[["set", "length"]].to_csv(HERE / "source_data_structure.csv", index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.4))
    left = 0
    for c in COL:
        ax1.barh(a_df.index, a_df[c], left=left, color=COL[c], label=c, height=0.6, edgecolor="white", linewidth=1)
        left = left + a_df[c]
    ax1.set_xlabel("profiles (transcript lengths x conditions)")
    ax1.set_title("a  cotranscriptional probing (5 RNA groups)", loc="left", fontsize=8)
    for y, (g, tot) in enumerate(a_df.sum(axis=1).items()):
        ax1.text(tot + 20, y, f"{tot}", va="center", fontsize=7, color="#52514e")
    ax1.legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=2)
    sets = ["bpRNA_TS0", "bpRNA_new", "ArchiveII", "PDB_TS1", "PDB_TS2"]
    data = [b[b.set == s].length for s in sets]
    ax2.boxplot(data, orientation="horizontal", tick_labels=[f"{s} (n={len(d)})" for s, d in zip(sets, data)], widths=0.5,
                flierprops={"markersize": 2, "markerfacecolor": "#9a9893", "markeredgecolor": "#9a9893"},
                medianprops={"color": "#2a78d6"})
    ax2.set_xscale("log")
    ax2.set_xlabel("RNA length (nt, log)")
    ax2.set_title("b  reference-structure benchmarks", loc="left", fontsize=8)
    for ax in (ax1, ax2):
        ax.grid(axis="x", color=GRID, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(HERE / "figure_02.svg")
    fig.savefig(HERE / "figure_02.png", dpi=300)
    (HERE / "metadata.json").write_text(json.dumps({"figure": "figure_02", "data_kind": "dataset composition (counts)"}, indent=1))


if __name__ == "__main__":
    main()
