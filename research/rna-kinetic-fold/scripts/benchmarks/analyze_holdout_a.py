"""Hold-out set A/C analysis exactly as pre-registered (benchmark_preregistration_v3_holdout.md):
H-A: P1 - P0 > 0 (95% block-bootstrap CI > 0); H-B: K - P1 within (-0.03, 0.03) with 90% CI inside bounds;
H-C (secondary): P1pk_pkiss - P1. Units: glycine WT (primary); same-RNA DMS groups (cross-chemistry, descriptive)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "experiments" / "E-011_holdout_tecprobe"
rng = np.random.default_rng(20261016)


def boot(d: pd.Series, lengths: pd.Series, block=30, n=4000, levels=(2.5, 97.5)):
    order = np.argsort(lengths.to_numpy())
    v = d.to_numpy()[order]
    bl = [v[i:i + block] for i in range(0, len(v), block)]
    bs = [np.concatenate([bl[k] for k in rng.integers(0, len(bl), len(bl))]).mean() for _ in range(n)]
    return float(v.mean()), [float(x) for x in np.percentile(bs, levels)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    s = pd.read_csv(E / "scores.csv")
    s = s[(s["shift"] == 0)]
    out = {}
    for (st, g), gg in s.groupby(["set", "group"]):
        piv = gg.pivot_table(index=["series", "length"], columns="predictor", values="spearman")
        piv = piv.reset_index()
        res = {"n_profiles": len(piv), "mean": {c: round(float(piv[c].mean()), 4) for c in piv.columns
                                                 if c not in ("series", "length")}}
        if {"P0_eq_full", "P1_eq_footprint"} <= set(piv.columns):
            d = (piv.P1_eq_footprint - piv.P0_eq_full).dropna()
            res["HA_P1_minus_P0"] = boot(d, piv.loc[d.index, "length"])
        if {"K_kinetic", "P1_eq_footprint"} <= set(piv.columns):
            d = (piv.K_kinetic - piv.P1_eq_footprint).dropna()
            est, ci90 = boot(d, piv.loc[d.index, "length"], levels=(5, 95))
            res["HB_K_minus_P1"] = {"estimate": est, "ci90": ci90, "equivalent_within_0.03": ci90[0] > -0.03 and ci90[1] < 0.03}
        for c in ("H1_macrostate", "P1pk_pkiss", "Kpk_pkiss", "P3_drtransformer"):
            if c in piv.columns:
                d = (piv[c] - piv.P1_eq_footprint).dropna()
                if len(d) > 5:
                    res[f"{c}_minus_P1"] = boot(d, piv.loc[d.index, "length"])
        out[f"{st}|{g}"] = res
    (E / "holdout_A_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
