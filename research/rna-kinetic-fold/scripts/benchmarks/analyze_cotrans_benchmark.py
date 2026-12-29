"""Statistical analysis for E-002 exactly as pre-registered (reports/validation/benchmark_preregistration_v1.md).

Usage: python scripts/benchmarks/analyze_cotrans_benchmark.py [scores.csv]
Writes experiments/E-002_cotrans_benchmark/{summary.json, summary.md, group_table.csv, loro.csv}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments" / "E-002_cotrans_benchmark"
DEFAULT = {"F": 14, "v": 25.0, "dwell": 5.0}
METRICS = ["spearman", "auroc"]
N_BOOT = 2000
BLOCK = 10
rng = np.random.default_rng(20261016)


def select(sc, predictor, F, v=None, dwell=None):
    m = (sc.predictor == predictor) & (sc.F == F)
    if v is not None:
        m &= (sc.v == v) & (sc.dwell == dwell)
    return sc[m]


def paired(sc, a: pd.DataFrame, b: pd.DataFrame, metric):
    k = ["condition", "length"]
    j = a[k + ["group", "set", metric]].merge(b[k + [metric]], on=k, suffixes=("_a", "_b")).dropna()
    j["delta"] = j[f"{metric}_a"] - j[f"{metric}_b"]
    return j


def blocks(df):
    """Moving blocks of BLOCK consecutive lengths within each condition."""
    out = []
    for _, g in df.sort_values("length").groupby("condition"):
        idx = g.index.to_numpy()
        for s in range(0, len(idx), BLOCK):
            out.append(idx[s:s + BLOCK])
    return out


def block_boot_mean(df, col):
    bl = blocks(df)
    if not bl:
        return (np.nan, np.nan, np.nan)
    vals = df[col]
    sums = np.array([vals.loc[b].sum() for b in bl])
    ns = np.array([len(b) for b in bl])
    est = sums.sum() / ns.sum()
    boots = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(bl), len(bl))
        boots.append(sums[pick].sum() / ns[pick].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return (float(est), float(lo), float(hi)), np.array(boots)


def group_table(sc, metric, params):
    kin = select(sc, "kinetic", params["F"], params["v"], params["dwell"])
    eqf = select(sc, "eq_footprint", params["F_eq"])
    rows = []
    for st in ("primary", "control", "secondary"):
        for pred_name, df in (("kinetic", kin), ("eq_footprint", eqf), ("eq_full", select(sc, "eq_full", 14)),
                              ("mfe_footprint", select(sc, "mfe_footprint", params["F_eq"]))):
            for g, d in df[df.set == st].groupby("group"):
                rows.append({"set": st, "group": g, "predictor": pred_name, "metric": metric,
                             "mean": d[metric].mean(), "n_profiles": int(d[metric].notna().sum()),
                             "n_conditions": d.condition.nunique()})
    return pd.DataFrame(rows)


def delta_by_group(sc, metric, params, st):
    kin = select(sc, "kinetic", params["F"], params["v"], params["dwell"])
    eqf = select(sc, "eq_footprint", params["F_eq"])
    j = paired(sc, kin[kin.set == st], eqf[eqf.set == st], metric)
    res, boots = {}, {}
    for g, d in j.groupby("group"):
        d = d.reset_index(drop=True)
        (est, lo, hi), b = block_boot_mean(d, "delta")
        res[g] = {"delta": est, "ci95": [lo, hi], "n_profiles": len(d)}
        boots[g] = b
    return res, boots


def loro(sc, metric):
    """Leave-one-RNA-group-out tuning on the primary set (kinetic: F, v, dwell; equilibrium: F)."""
    prim = sc[sc.set == "primary"]
    groups = sorted(prim.group.unique())
    out = []
    for held in groups:
        train = prim[prim.group != held]
        kin_tr = train[train.predictor == "kinetic"].groupby(["group", "F", "v", "dwell"])[metric].mean()
        kin_best = kin_tr.groupby(["F", "v", "dwell"]).mean().idxmax()
        eq_tr = train[train.predictor == "eq_footprint"].groupby(["group", "F"])[metric].mean()
        eq_best = eq_tr.groupby("F").mean().idxmax()
        params = {"F": kin_best[0], "v": kin_best[1], "dwell": kin_best[2], "F_eq": eq_best}
        test = prim[prim.group == held]
        kin = select(test, "kinetic", params["F"], params["v"], params["dwell"])
        eqf = select(test, "eq_footprint", params["F_eq"])
        j = paired(test, kin, eqf, metric).reset_index(drop=True)
        (est, lo, hi), _ = block_boot_mean(j, "delta") if len(j) else ((np.nan,) * 3, None)
        out.append({"held_out": held, "metric": metric, **{k: float(v) for k, v in params.items()},
                    "kinetic_mean": float(kin[metric].mean()), "eq_mean": float(eqf[metric].mean()),
                    "delta": est, "ci_lo": lo, "ci_hi": hi, "n_profiles": len(j)})
    return pd.DataFrame(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    path = (Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else EXP / "scores.csv")
    sc = pd.read_csv(path)
    global EXP
    EXP = path.parent
    params = {**DEFAULT, "F_eq": DEFAULT["F"]}
    summary = {"scores_file": str(path.relative_to(ROOT)), "default_params": params, "metrics": {}}
    tables = []
    lines = ["# E-002 cotranscriptional probing benchmark — results", "",
             "Analysis exactly as pre-registered (reports/validation/benchmark_preregistration_v1.md).",
             "Δ = kinetic − equilibrium(footprint); CIs: moving-block bootstrap over transcript lengths (block 10).", ""]
    for metric in METRICS:
        gt = group_table(sc, metric, params)
        tables.append(gt)
        prim, _ = delta_by_group(sc, metric, params, "primary")
        ctrl, _ = delta_by_group(sc, metric, params, "control")
        inter = {}
        for g in ctrl:
            if g in prim:
                inter[g] = prim[g]["delta"] - ctrl[g]["delta"]
        n_pos_ci = sum(1 for v in prim.values() if v["ci95"][0] > 0)
        n_inter = sum(1 for v in inter.values() if v > 0)
        decision = (n_pos_ci >= 4) and (n_inter >= 3)
        lr = loro(sc, metric)
        lr.to_csv(EXP / f"loro_{metric}.csv", index=False)
        summary["metrics"][metric] = {
            "primary_delta_by_group": prim, "control_delta_by_group": ctrl,
            "interaction_cotrans_minus_control": inter,
            "groups_with_positive_CI": n_pos_ci, "groups_with_positive_interaction": n_inter,
            "prereg_decision_improvement": bool(decision),
            "loro": lr.to_dict(orient="records"),
        }
        lines += [f"## Metric: {metric}", "", "| set | group | kinetic | eq_footprint | eq_full | mfe_footprint | n profiles |",
                  "|---|---|---|---|---|---|---|"]
        piv = gt.pivot_table(index=["set", "group"], columns="predictor", values="mean")
        npro = gt[gt.predictor == "kinetic"].set_index(["set", "group"]).n_profiles
        for (st, g), r in piv.iterrows():
            lines.append(f"| {st} | {g} | " + " | ".join(f"{r.get(c, np.nan):.3f}" for c in
                         ("kinetic", "eq_footprint", "eq_full", "mfe_footprint")) + f" | {npro.get((st, g), 0)} |")
        lines += ["", "Primary Δ (kinetic − eq_footprint) per group:", ""]
        for g, v in prim.items():
            lines.append(f"- {g}: {v['delta']:+.3f} (95% CI {v['ci95'][0]:+.3f} to {v['ci95'][1]:+.3f}; n={v['n_profiles']})")
        lines += ["", "Control (equilibrium-refolded) Δ per group:", ""]
        for g, v in ctrl.items():
            lines.append(f"- {g}: {v['delta']:+.3f} (95% CI {v['ci95'][0]:+.3f} to {v['ci95'][1]:+.3f}; n={v['n_profiles']}); "
                         f"interaction (cotrans − control) = {inter.get(g, float('nan')):+.3f}")
        lines += ["", f"Pre-registered decision (≥4/5 groups CI>0 AND ≥3/4 positive interactions): "
                      f"**{'improvement' if decision else 'no demonstrated improvement'}** "
                      f"({n_pos_ci}/5 groups with CI>0; {n_inter}/{len(inter)} positive interactions)", "",
                  "Leave-one-RNA-out tuned (secondary):", "", "| held out | F | v | dwell | F_eq | kinetic | eq | Δ (95% CI) |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in lr.itertuples():
            lines.append(f"| {r.held_out} | {r.F:g} | {r.v:g} | {r.dwell:g} | {r.F_eq:g} | {r.kinetic_mean:.3f} | "
                         f"{r.eq_mean:.3f} | {r.delta:+.3f} ({r.ci_lo:+.3f}, {r.ci_hi:+.3f}) |")
        lines.append("")
    pd.concat(tables).to_csv(EXP / "group_table.csv", index=False)
    (EXP / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    (EXP / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
