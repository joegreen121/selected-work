"""Figure 5 — section 5.9 kinetic scenarios (designed sequences; SIMULATED model behaviour, not experimental data).

Run: .env/python figures/publication/figure_05_kinetic_scenarios/generate_figure.py
Writes figure_05.svg/.png, source_data.csv, metadata.json next to this script.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
import RNA  # noqa: E402

from rnakf import __version__  # noqa: E402
from rnakf.kinetics.scenarios import build_scenarios, run  # noqa: E402

LOCAL, ALT = "#2a78d6", "#eb6834"  # categorical slots 1-2 (dataviz reference palette, light mode)
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
SHORT = {"S1_local_persists": "S1  local helix persists", "S2_local_replaced": "S2  replaced by long-range helix",
         "S3_kinetic_barrier": "S3  favoured, but kinetically delayed", "S4_transient_opening": "S4  capture via transient opening",
         "S5_coexistence": "S5  coexisting conformations", "S6_splicing_landscape": "S6  splicing enables new pairing"}


def main():
    rows, eqs = [], {}
    for sc in build_scenarios():
        r = run(sc)
        eqs[sc.key] = r["equilibrium_final_molecule"]
        for x in r["trajectory"]:
            rows.append({"scenario": sc.key, "title": sc.title, **x,
                         "eq_local_final": r["equilibrium_final_molecule"]["local"],
                         "eq_alternative_final": r["equilibrium_final_molecule"]["alternative"],
                         "sequence": sc.sequence})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "source_data.csv", index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 4.6), sharey=True)
    for ax, (key, g) in zip(axes.flat, df.groupby("scenario", sort=False)):
        g = g[g.time_s > 0]
        ax.plot(g.time_s, g["local"], color=LOCAL, lw=2, label="local structure (simulated)")
        ax.plot(g.time_s, g["alternative"], color=ALT, lw=2, label="alternative structure (simulated)")
        ax.axhline(eqs[key]["local"], color=LOCAL, lw=1, ls=(0, (3, 2)), alpha=0.9)
        ax.axhline(eqs[key]["alternative"], color=ALT, lw=1, ls=(0, (3, 2)), alpha=0.9)
        for t in g[g.event.str.startswith("splice")].time_s:
            ax.axvline(t, color=MUTED, lw=1)
            ax.text(t, 1.04, "splice", fontsize=6.5, color=MUTED, ha="center")
        end_tx = g[~g.event.str.startswith(("after", "splice"))].time_s.max()
        ax.axvspan(g.time_s.min(), end_tx, color=GRID, alpha=0.6, lw=0)
        ax.set_xscale("log")
        ax.set_ylim(-0.03, 1.1)
        ax.set_title(SHORT[key], fontsize=8, color=INK, loc="left")
        ax.grid(axis="y", color=GRID, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("time since transcription start (s, log)")
    for ax in axes[:, 0]:
        ax.set_ylabel("occupancy")
    h, lab = axes.flat[0].get_legend_handles_labels()
    h += [plt.Line2D([], [], color=MUTED, lw=1, ls=(0, (3, 2))), plt.Rectangle((0, 0), 1, 1, color=GRID)]
    lab += ["equilibrium probability, final molecule", "during transcription"]
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, fontsize=7)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(HERE / "figure_05.svg")
    fig.savefig(HERE / "figure_05.png", dpi=300)
    (HERE / "metadata.json").write_text(json.dumps({
        "figure": "figure_05_kinetic_scenarios", "rnakf": __version__, "ViennaRNA": RNA.__version__,
        "data_kind": "SIMULATED (designed sequences; model behaviour checks)", "script": "generate_figure.py",
        "engine": "rnakf.kinetics.cotrans (displacement candidates on, k0 2e5/s, chunk 2 nt, window 40 nt)",
        "transcription": "constant 50 nt/s, exit offset 0, no termination dwell"}, indent=1))
    print("saved", HERE)


if __name__ == "__main__":
    main()
