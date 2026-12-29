"""Figure 7 — computational runtime and scaling (single process, i9-10885H, Windows 11).
Measures: equilibrium pipeline (predict(): MFE + partition function + 500 samples + clustering + layouts) vs length;
kinetic engine (simulate(), constant rate, one realisation) vs length. Random sequences (seed 1)."""
import json
import platform
import random
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from rnakf.kinetics.cotrans import KineticConfig, simulate
from rnakf.kinetics.timing import TranscriptionScenario
from rnakf.prediction.pipeline import PredictionRequest, predict

HERE = Path(__file__).resolve().parent


def rseq(n, k):
    random.seed(1000 * n + k)
    return "".join(random.choice("ACGU") for _ in range(n))


def main():
    rows = []
    for n in (50, 100, 200, 400, 800, 1600, 3000):
        for k in range(2 if n >= 1600 else 3):
            t = time.perf_counter()
            predict(PredictionRequest(sequence=rseq(n, k), n_samples=min(500, 1_500_000 // n)))
            rows.append({"component": "equilibrium pipeline", "length": n, "seconds": time.perf_counter() - t})
    for n in (50, 100, 200, 300, 400):
        for k in range(2):
            t = time.perf_counter()
            simulate(rseq(n, k), TranscriptionScenario(rate_sigma_ln=0), None, KineticConfig(post_transcription_s=10))
            rows.append({"component": "kinetic engine (one realisation)", "length": n, "seconds": time.perf_counter() - t})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "source_data.csv", index=False)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for (comp, g), c in zip(df.groupby("component", sort=False), ("#2a78d6", "#eb6834")):
        m = g.groupby("length").seconds.median()
        ax.plot(m.index, m.values, "-o", color=c, lw=2, ms=4, label=comp)
        ax.scatter(g.length, g.seconds, color=c, s=8, alpha=0.4)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("RNA length (nt)")
    ax.set_ylabel("wall time (s, single process)")
    ax.grid(color="#e4e3df", lw=0.6, which="both")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(HERE / "figure_07.svg")
    fig.savefig(HERE / "figure_07.png", dpi=300)
    (HERE / "metadata.json").write_text(json.dumps({"figure": "figure_07", "machine": platform.processor(),
                                                    "python": platform.python_version(), "data_kind": "runtime measurements"}, indent=1))
    print(df.groupby(["component", "length"]).seconds.median().round(2).to_string())


if __name__ == "__main__":
    main()
