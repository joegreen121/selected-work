"""Figure 1 — rnakf architecture and validation workflow (schematic; no data)."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, MUTED = "#0b0b0b", "#52514e"
FILL = {"in": "#e8f1fb", "model": "#fdeee6", "sim": "#e7f6ef", "val": "#f2efe4", "out": "#efedfb"}
EDGE = {"in": "#2a78d6", "model": "#eb6834", "sim": "#1baf7a", "val": "#8a6d00", "out": "#6250d6"}
NL = "\n"

BOXES = {
    "inp": ("in", 0.00, 0.50, 0.19, 0.36, NL.join(["Inputs", "sequence / FASTA", "exon-intron annotation",
                                                   "measured or prior", "kinetics", "probing reactivities"])),
    "eq": ("model", 0.24, 0.66, 0.24, 0.24, NL.join(["Equilibrium ensemble", "ViennaRNA 2.7.2 (Turner 2004)",
                                                     "MFE, pair probabilities,", "MEA, centroid"])),
    "alt": ("model", 0.24, 0.32, 0.24, 0.24, NL.join(["Alternatives, loop-loop", "Sfold-style clustering;",
                                                      "approximate crossing", "helices (pKiss penalties)"])),
    "tim": ("sim", 0.53, 0.66, 0.24, 0.24, NL.join(["Timing and processing", "Pol II emergence times",
                                                    "(rate, pauses, footprint);", "splicing hazards"])),
    "kin": ("sim", 0.53, 0.32, 0.24, 0.24, NL.join(["Kinetic engine", "master equation over",
                                                    "structure states; findpath", "barriers; displacement"])),
    "out": ("out", 0.82, 0.40, 0.18, 0.42, NL.join(["Outputs", "2D, mountain, dot plots", "alternatives",
                                                    "trajectories", "Vienna, CT, CSV, JSON", "run metadata"])),
    "val": ("val", 0.24, 0.00, 0.53, 0.22, NL.join([
        "Validation (pre-registered; independent audits)",
        "E-003 reference structures | E-004/E-007 nascent SHAPE",
        "E-005 sensitivity | E-006 calibration | E-010 pseudoknot timing",
        "sealed hold-out and human slow Pol II test (pending)"])),
}
# explicit edge-to-edge arrows (x1, y1, x2, y2)
ARROWS = [(0.19, 0.78, 0.24, 0.78), (0.36, 0.66, 0.36, 0.56), (0.65, 0.66, 0.65, 0.56), (0.48, 0.70, 0.53, 0.52),
          (0.48, 0.80, 0.53, 0.80), (0.77, 0.44, 0.82, 0.50), (0.77, 0.80, 0.82, 0.74), (0.36, 0.32, 0.36, 0.22),
          (0.65, 0.32, 0.65, 0.22)]


def main():
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0, 1.04)
    ax.axis("off")
    for kind, x, y, w, h, txt in BOXES.values():
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.015",
                                    fc=FILL[kind], ec=EDGE[kind], lw=1.2))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=6.2, color=INK, linespacing=1.35)
    for x1, y1, x2, y2 in ARROWS:
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, color=MUTED, lw=1.0,
                                     shrinkA=1, shrinkB=1))
    ax.text(0.0, 1.03, "model prediction (orange) · simulation (green) · validation against measured data (brown)",
            fontsize=6.5, color=MUTED, va="top")
    fig.savefig(HERE / "figure_01.svg", bbox_inches="tight")
    fig.savefig(HERE / "figure_01.png", dpi=300, bbox_inches="tight")
    (HERE / "metadata.json").write_text(json.dumps({"figure": "figure_01", "data_kind": "schematic"}, indent=1))


if __name__ == "__main__":
    main()
