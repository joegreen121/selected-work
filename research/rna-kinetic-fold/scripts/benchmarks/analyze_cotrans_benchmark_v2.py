"""Analysis for E-004 exactly as pre-registered in reports/validation/benchmark_preregistration_v2.md.

Usage: python scripts/benchmarks/analyze_cotrans_benchmark_v2.py [experiment_dir]
Writes summary.md / summary.json / group_table.csv into the experiment directory.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CORE = ["fluoride_Bce", "ZTP_Cbe", "SRP_Eco", "CBAG4P_Cba"]
CANDIDATES = ["K_kinetic", "H1_macrostate", "K0_kinetic_dwell0", "D1_states_boltzmann", "P3_drtransformer",
              "P4_mfe_footprint", "P0_eq_full", "P1pk_pkiss", "P1pk_dp03", "P1pk_dp09", "Kpk_pkiss"]
Q2_PAIRS = {"CBAG4P_Cba": "CBAG4P", "ZTP_Cbe": "ZTPRSW", "SRP_Eco": "SRPECLI"}
MIN_EFFECT = 0.03
N_BOOT = 2000
rng = np.random.default_rng(20261016)


BASELINE = "best_eq"  # set by --baseline: best_eq | P1_eq_footprint | D1_states_boltzmann


def deltas(sc: pd.DataFrame, cand: str, metric: str, shift: int) -> pd.DataFrame:
    s = sc[sc["shift"] == shift] if "shift" in sc else sc
    k = ["series", "length"]
    if BASELINE == "best_eq":
        base = s[s.predictor.isin(["P0_eq_full", "P1_eq_footprint"])].pivot_table(index=k, values=metric,
                                                                                  columns="predictor")
        base["best_eq"] = base.max(axis=1)
    else:
        base = s[s.predictor == BASELINE].set_index(k)[[metric]].rename(columns={metric: "best_eq"})
    c = s[s.predictor == cand].set_index(k)[[metric, "group", "set", "construct"]]
    j = c.join(base["best_eq"], how="inner").dropna(subset=[metric, "best_eq"]).reset_index()
    j["delta"] = j[metric] - j["best_eq"]
    return j


def series_blocks(d: pd.DataFrame, block: int):
    bl = []
    for ser, g in d.sort_values("length").groupby("series"):
        v = g.delta.to_numpy()
        bl.append([v[i:i + block] for i in range(0, len(v), block)])
    return bl


WEIGHTING = "series"


def group_boot(d: pd.DataFrame, block: int):
    """Group estimate = mean over series of series-mean Δ (WEIGHTING=series) or profile-weighted mean
    (WEIGHTING=profile); CI by resampling blocks within each series."""
    bl = series_blocks(d, block)
    if not bl:
        return np.nan, (np.nan, np.nan), np.array([])
    w = np.array([len(np.concatenate(b)) for b in bl], float) if WEIGHTING == "profile" else np.ones(len(bl))
    est = float(np.average([np.concatenate(b).mean() for b in bl], weights=w))
    boots = np.empty(N_BOOT)
    for t in range(N_BOOT):
        ms = []
        for b in bl:
            pick = rng.integers(0, len(b), len(b))
            ms.append(np.concatenate([b[i] for i in pick]).mean())
        boots[t] = np.average(ms, weights=w)
    return est, tuple(np.percentile(boots, [2.5, 97.5])), boots


def sign_flip_p(values):
    v = np.array([x for x in values if np.isfinite(x)])
    if len(v) == 0:
        return np.nan
    obs = v.mean()
    flips = [np.mean(v * np.array(s)) for s in itertools.product([1, -1], repeat=len(v))]
    return float(np.mean([f >= obs for f in flips]))


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("exp", nargs="?", default=str(ROOT / "experiments" / "E-004_cotrans_benchmark_v2"))
    ap.add_argument("--baseline", default="best_eq", choices=["best_eq", "P1_eq_footprint", "D1_states_boltzmann"])
    ap.add_argument("--weighting", default="series", choices=["series", "profile"])
    args = ap.parse_args()
    global BASELINE, WEIGHTING
    BASELINE, WEIGHTING = args.baseline, args.weighting
    exp = Path(args.exp).resolve()
    sys.stdout.reconfigure(encoding="utf-8")
    sc = pd.read_csv(exp / "scores.csv")
    nc = pd.read_csv(exp / "noise_ceiling.csv") if (exp / "noise_ceiling.csv").exists() else pd.DataFrame()
    summary = {"prereg": "benchmark_preregistration_v2.md", "results": {}}
    L = ["# E-004 cotranscriptional probing benchmark v2 — results", "",
         "Pre-registered analysis (benchmark_preregistration_v2.md). Δ = candidate − max(eq_full, eq_footprint).",
         "Group estimate = mean of series means; 95% CI = block bootstrap within series (block 30 lengths).", ""]
    # descriptive table
    tab = sc[sc["shift"] == 0].groupby(["set", "group", "predictor"]).agg(
        spearman=("spearman", "mean"), auroc=("auroc", "mean"), n=("spearman", "count")).reset_index()
    tab.to_csv(exp / "group_table.csv", index=False)
    piv = tab.pivot_table(index=["set", "group"], columns="predictor", values="spearman").round(3)
    L += ["## Mean Spearman by group (shift 0)", "", piv.to_markdown(), ""]
    if len(nc):
        ceil = nc.groupby(["set", "group"]).split_half_spearman.mean().round(3)
        L += ["Replicate split-half noise ceiling (mean Spearman):", "", ceil.to_frame().to_markdown(), ""]
        summary["noise_ceiling"] = {f"{a}|{b}": float(v) for (a, b), v in ceil.items()}
    for metric in ("spearman", "auroc"):
        for shift in (0, 1):
            tag = f"{metric}_shift{shift}"
            summary["results"][tag] = {}
            L += [f"## Metric {metric}, SHAPE-Seq shift {shift} " + ("(primary)" if (metric, shift) == ("spearman", 0)
                                                                     else "(secondary/sensitivity)"), ""]
            for cand in CANDIDATES:
                d = deltas(sc, cand, metric, shift)
                if d.empty:
                    continue
                prim = d[d.set == "primary"]
                res = {}
                for g, dg in prim.groupby("group"):
                    est, ci, _ = group_boot(dg, 30)
                    sens = {b: group_boot(dg, b)[1] for b in (10, 20, 50)} if (metric, shift) == ("spearman", 0) else {}
                    res[g] = {"delta": est, "ci95": list(ci), "n_profiles": len(dg), "n_series": dg.series.nunique(),
                              "ci_by_block": {str(k): list(v) for k, v in sens.items()}}
                n_pass = sum(1 for g in CORE if g in res and res[g]["delta"] >= MIN_EFFECT and res[g]["ci95"][0] > 0)
                yx = res.get("yxjA_Bsu", {}).get("delta", np.nan)
                core_sign = np.sign(np.nanmean([res[g]["delta"] for g in CORE if g in res])) if res else 0
                decision = n_pass >= 3 and np.isfinite(yx) and np.sign(yx) == core_sign
                p_sf = sign_flip_p([res[g]["delta"] for g in CORE if g in res])
                # Q2 interactions (method-matched)
                q2 = {}
                for g, construct in Q2_PAIRS.items():
                    a = d[(d.set == "primary") & (d.construct == construct)]
                    b = d[(d.set == "control") & (d.construct == construct)]
                    if len(a) and len(b):
                        ea, _, ba = group_boot(a, 30)
                        eb, _, bb = group_boot(b, 30)
                        diff = ba - bb
                        q2[g] = {"interaction": ea - eb, "ci95": list(np.percentile(diff, [2.5, 97.5]))}
                yxc = d[(d.group == "yxjA_Bsu")]
                if len(yxc):
                    q2["yxjA_Bsu (descriptive)"] = {
                        "interaction": float(yxc[yxc.set == "primary"].delta.mean() - yxc[yxc.set == "control"].delta.mean()),
                        "ci95": [np.nan, np.nan]}
                n_q2 = sum(1 for g in Q2_PAIRS if g in q2 and q2[g]["ci95"][0] > 0)
                summary["results"][tag][cand] = {"by_group": res, "n_core_groups_passing": n_pass,
                                                 "decision_improvement": bool(decision), "sign_flip_p": p_sf,
                                                 "q2": q2, "q2_pairs_positive_ci": n_q2}
                L.append(f"### {cand}")
                for g, v in res.items():
                    L.append(f"- {g}: Δ {v['delta']:+.3f} (95% CI {v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}); "
                             f"{v['n_profiles']} profiles / {v['n_series']} series")
                L.append(f"- decision (≥3/4 core groups Δ≥{MIN_EFFECT} & CI>0, yxjA same sign): "
                         f"**{'IMPROVEMENT' if decision else 'no demonstrated improvement'}** ({n_pass}/4); "
                         f"sign-flip p = {p_sf:.3f} (min attainable 1/16)")
                for g, v in q2.items():
                    L.append(f"- Q2 {g}: interaction {v['interaction']:+.3f} (CI {v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f})")
                L.append("")
    # positive control
    ctrl = sc[(sc.set == "control") & (sc["shift"] == 0)]
    pc = ctrl.pivot_table(index=["series", "length"], columns="predictor", values="spearman")
    if {"P0_eq_full", "P1_eq_footprint"} <= set(pc.columns):
        diff = (pc.P0_eq_full - pc.P1_eq_footprint).dropna()
        summary["positive_control_eqfull_minus_eqfootprint_on_controls"] = float(diff.mean())
        L += [f"Positive control (controls: eq_full − eq_footprint, Spearman): {diff.mean():+.3f} "
              f"({'PASS' if diff.mean() >= 0 else 'FAIL'})", ""]
    tag = f"_{BASELINE}_{WEIGHTING}"
    L.insert(1, f"Baseline: {BASELINE}; weighting: {WEIGHTING}")
    (exp / f"summary{tag}.json").write_text(json.dumps(summary, indent=1, default=float))
    (exp / f"summary{tag}.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
