"""E-005 (engine v0.2) sensitivity summary: K (and D1) from each sensitivity run vs P1 from E-007 (same windows)."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
base = pd.read_csv(ROOT / "experiments/E-007_v3dev/scores.csv")
base = base[(base["shift"] == 0) & (base.set == "primary")]
p1 = base[base.predictor == "P1_eq_footprint"][["series", "group", "length", "spearman"]].rename(columns={"spearman": "P1"})
ref = base[base.predictor == "K_kinetic"][["series", "length", "spearman"]].rename(columns={"spearman": "K_default"})
rows = []
for d in sorted((ROOT / "experiments/E-005_sensitivity_v02").iterdir()):
    f = d / "scores.csv"
    if not f.exists():
        continue
    s = pd.read_csv(f)
    s = s[(s["shift"] == 0) & (s.set == "primary")]
    for pred in sorted(set(s.predictor) - {"P0_eq_full", "P1_eq_footprint", "P4_mfe_footprint"}):
        m = s[s.predictor == pred][["series", "length", "spearman"]].merge(p1, on=["series", "length"]).merge(
            ref, on=["series", "length"], how="left")
        for g, gg in m.groupby("group"):
            rows.append({"run": d.name, "predictor": pred, "group": g, "n": len(gg),
                         "delta_vs_P1": round((gg.spearman - gg.P1).mean(), 4),
                         "delta_vs_K_default": round((gg.spearman - gg.K_default).mean(), 4)})
out = pd.DataFrame(rows)
out.to_csv(ROOT / "experiments/E-005_sensitivity_v02/summary.csv", index=False)
sys.stdout.reconfigure(encoding="utf-8")
print(out.pivot_table(index=["run", "predictor"], columns="group", values="delta_vs_P1").round(3).to_string())
