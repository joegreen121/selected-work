"""AUD-007: independent recomputation of the E-011 hold-out (set A/C) pre-registered contrasts.

Written by Agent 09 BEFORE reading reports/validation/E-011_holdout_setA_results.md.
Reads only experiments/E-011_holdout_tecprobe/scores.csv and data/benchmarks/holdout_v1/*.
Independent of scripts/benchmarks/analyze_holdout_a.py (own bootstrap implementations, own seed).

Checks:
 1. Primary glycine WT contrasts: H-A P1-P0 (95% CI), H-B K-P1 (90% CI, TOST +-0.03), H1-P1, plus other predictors.
    CIs by (a) moving-block bootstrap (circular, block 30; sensitivity 10/20/50) and (b) non-overlapping blocks.
 2. Autocorrelation of per-length deltas and effective N.
 3. Multiplicity: Holm across all predictor-minus-P1 / P1-P0 contrasts on the primary series.
 4. Secondary (variants) and cross-chemistry groups: per-series estimates, so variant-level heterogeneity is visible.
 5. Pipeline re-derivation: recompute P0/P1 (ViennaRNA eq) and Spearman for glycine WT from raw profiles with
    A/C-only, F_eval=20, F_model=18, SC1 leader, 90th-percentile scaling; compare with scores.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "experiments" / "E-011_holdout_tecprobe"
H = ROOT / "data" / "benchmarks" / "holdout_v1"
rng = np.random.default_rng(7007)
NB = 5000


def mbb(v: np.ndarray, block: int, n=NB):
    """circular moving-block bootstrap of the mean"""
    m = len(v)
    k = int(np.ceil(m / block))
    ext = np.concatenate([v, v[:block]])
    starts = rng.integers(0, m, size=(n, k))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n, -1)[:, :m]
    return ext[idx].mean(axis=1)


def nob(v: np.ndarray, block: int, n=NB):
    bl = [v[i:i + block] for i in range(0, len(v), block)]
    return np.array([np.concatenate([bl[j] for j in rng.integers(0, len(bl), len(bl))]).mean() for _ in range(n)])


def acf(v, lag):
    v = v - v.mean()
    return float((v[:-lag] * v[lag:]).sum() / (v * v).sum())


def neff(v, maxlag=60):
    # Bartlett-truncated sum of autocorrelations (stop at first non-positive)
    s = 0.0
    for k in range(1, maxlag):
        r = acf(v, k)
        if r <= 0:
            break
        s += r
    return len(v) / (1 + 2 * s)


def contrast(piv, a, b, block=30):
    d = (piv[a] - piv[b]).dropna().sort_index()
    v = d.to_numpy()
    res = {"contrast": f"{a} - {b}", "n_len": len(v), "mean": v.mean(), "median": np.median(v),
           "frac_pos": (v > 0).mean(), "acf1": acf(v, 1), "acf10": acf(v, 10), "n_eff": neff(v)}
    for bsz in (10, 20, 30, 50):
        bs = mbb(v, bsz)
        res[f"mbb{bsz}_95"] = (np.percentile(bs, 2.5), np.percentile(bs, 97.5))
        res[f"mbb{bsz}_90"] = (np.percentile(bs, 5), np.percentile(bs, 95))
        # bootstrap one-sided p for mean <= 0 (or >= 0 for negative estimates): fraction on the other side of 0
        res[f"mbb{bsz}_p2"] = min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))
    bs = nob(v, 30)
    res["nob30_95"] = (np.percentile(bs, 2.5), np.percentile(bs, 97.5))
    res["nob30_90"] = (np.percentile(bs, 5), np.percentile(bs, 95))
    return res


def fmt(t):
    return f"[{t[0]:+.4f}, {t[1]:+.4f}]"


def holm(ps):
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i])
        adj[i] = min(1, run)
    return adj


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    s = pd.read_csv(E / "scores.csv")
    assert set(s["shift"]) == {0}
    print("rows", len(s), "sets/groups", s.groupby(["set", "group"]).series.nunique().to_dict())
    prim = s[(s.set == "primary") & (s.group == "glycine_Bsu")]
    assert prim.series.nunique() == 1
    piv = prim.pivot_table(index="length", columns="predictor", values="spearman")
    print("\n== Primary glycine WT: n lengths", len(piv), "range", piv.index.min(), piv.index.max())
    print("mean Spearman per predictor:\n", piv.mean().round(4).to_string())
    print("median Spearman per predictor:\n", piv.median().round(4).to_string())
    contrasts = [("P1_eq_footprint", "P0_eq_full"), ("K_kinetic", "P1_eq_footprint"), ("H1_macrostate", "P1_eq_footprint"),
                 ("K0_kinetic_dwell0", "P1_eq_footprint"), ("D1_states_boltzmann", "P1_eq_footprint"),
                 ("P4_mfe_footprint", "P1_eq_footprint"), ("P1pk_pkiss", "P1_eq_footprint"), ("Kpk_pkiss", "P1_eq_footprint"),
                 ("K_kinetic", "P0_eq_full"), ("H1_macrostate", "K_kinetic")]
    out = []
    for a, b in contrasts:
        r = contrast(piv, a, b)
        out.append(r)
        print(f"\n{r['contrast']}: mean {r['mean']:+.4f} median {r['median']:+.4f} frac>0 {r['frac_pos']:.2f} "
              f"acf1 {r['acf1']:.2f} acf10 {r['acf10']:.2f} n_eff~{r['n_eff']:.1f} (of {r['n_len']})")
        for bsz in (10, 20, 30, 50):
            print(f"   MBB{bsz:>2}: 95% {fmt(r[f'mbb{bsz}_95'])} 90% {fmt(r[f'mbb{bsz}_90'])} p2~{r[f'mbb{bsz}_p2']:.4f}")
        print(f"   NOB30: 95% {fmt(r['nob30_95'])} 90% {fmt(r['nob30_90'])}")
    k = next(r for r in out if r["contrast"] == "K_kinetic - P1_eq_footprint")
    print("\nH-B TOST (90% MBB30 CI inside (-0.03, 0.03)):", -0.03 < k["mbb30_90"][0] and k["mbb30_90"][1] < 0.03,
          "| CI entirely > +0.03 (kinetic gain by prereg):", k["mbb30_90"][0] > 0.03,
          "| 95% CI entirely > +0.03:", k["mbb30_95"][0] > 0.03)
    ps = np.array([r["mbb30_p2"] for r in out[:8]])
    print("\nHolm-adjusted (8 primary-series contrasts vs P1/P0, MBB30 two-sided bootstrap p):")
    for r, pa in zip(out[:8], holm(ps)):
        print(f"   {r['contrast']:<40} p {r['mbb30_p2']:.4f} holm {pa:.4f}")

    # Length-region split (descriptive): are differences concentrated in a length range?
    d = (piv.K_kinetic - piv.P1_eq_footprint)
    d2 = (piv.P1_eq_footprint - piv.P0_eq_full)
    bins = pd.cut(piv.index, [0, 80, 120, 160, 200, 240, 300])
    print("\nK-P1 and P1-P0 by length bin (mean, n):")
    print(pd.DataFrame({"K-P1": d.groupby(bins, observed=True).mean(), "P1-P0": d2.groupby(bins, observed=True).mean(),
                        "n": d.groupby(bins, observed=True).size(), "P1": piv.P1_eq_footprint.groupby(bins, observed=True).mean(),
                        "K": piv.K_kinetic.groupby(bins, observed=True).mean()}).round(3).to_string())

    # Secondary / cross-chemistry: per series
    print("\n== Per-series estimates (mean over lengths; MBB30 95% CI), all sets/groups")
    rows = []
    for (st, g, ser), gg in s.groupby(["set", "group", "series"]):
        pv = gg.pivot_table(index="length", columns="predictor", values="spearman").sort_index()
        mut = ser.split("|")[3]
        rec = {"set": st, "group": g, "mutant": mut, "n": len(pv), "P0": pv.P0_eq_full.mean(), "P1": pv.P1_eq_footprint.mean(),
               "K": pv.K_kinetic.mean()}
        for lab, (a, b) in {"P1-P0": ("P1_eq_footprint", "P0_eq_full"), "K-P1": ("K_kinetic", "P1_eq_footprint"),
                            "H1-P1": ("H1_macrostate", "P1_eq_footprint")}.items():
            v = (pv[a] - pv[b]).dropna().to_numpy()
            bs = mbb(v, min(30, max(5, len(v) // 3)))
            rec[lab] = v.mean()
            rec[lab + "_ci"] = fmt((np.percentile(bs, 2.5), np.percentile(bs, 97.5)))
        rows.append(rec)
    t = pd.DataFrame(rows)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(t.round(3).to_string(index=False))
    sec = t[(t.set == "secondary") & (t.group == "glycine_Bsu")]
    print("\nglycine variants (6 series): mean over series K-P1 %.4f, P1-P0 %.4f; series with K-P1>0: %d/6"
          % (sec["K-P1"].mean(), sec["P1-P0"].mean(), (sec["K-P1"] > 0).sum()))
    allgly = t[t.group == "glycine_Bsu"]
    print("glycine WT + variants (7 series): mean K-P1 %.4f (sd %.4f), P1-P0 %.4f (sd %.4f)" % (
        allgly["K-P1"].mean(), allgly["K-P1"].std(), allgly["P1-P0"].mean(), allgly["P1-P0"].std()))
    t.to_csv(Path(__file__).with_name("aud007_per_series.csv"), index=False)

    # Pipeline re-derivation for P0/P1 on glycine WT
    print("\n== Independent re-derivation of P0/P1 scores on glycine WT")
    sys.path.insert(0, str(ROOT / "src"))
    import RNA
    meta = pd.read_csv(H / "profiles_meta.csv")
    m = meta[(meta.file == "BSUGLY_DMS_0001.rdat")]
    print("BSUGLY_DMS_0001 rows", len(m), "ligand any", m.ligand.any(), "mutant", m.mutant.unique().tolist(),
          "quality", m.quality.value_counts().to_dict(), "F", m.F_model.unique().tolist(), m.F_eval.unique().tolist())
    ex = meta[(meta.construct == "BSUGLY") & (~meta.ligand) & (meta.quality == "ok")]
    print("BSUGLY no-ligand ok files/mutants:", ex.groupby("file").mutant.first().to_dict())
    prof = pd.read_csv(H / "profiles.csv.gz")
    prof = prof[prof.profile_id.isin(m.profile_id)]
    lead = m.five_prime_leader.iloc[0]
    full = max(m.sequence, key=len)

    def up(seq):
        fc = RNA.fold_compound(seq)
        _, e = fc.mfe()
        fc.exp_params_rescale(e)
        fc.pf()
        P = np.array(fc.bpp())[1:, 1:]
        P = P + P.T
        return 1 - np.clip(P.sum(axis=1), 0, 1)

    mism, cmp_rows = 0, []
    for r in m[m.quality == "ok"].itertuples():
        L = int(r.length)
        if L not in piv.index:
            continue
        g = prof[prof.profile_id == r.profile_id].set_index("position")["reactivity"]
        g = g.clip(lower=0)
        q = np.percentile(g[g > 0], 90)
        g = g / q
        win = L - 20
        idx = [i for i in g.index if 1 <= i <= win and full[i - 1] in "AC" and np.isfinite(g[i])]
        assert all(r.sequence[i - 1] in "AC" for i in idx)
        y = g.loc[idx].to_numpy()
        u0 = up(lead + full[:L])
        u1 = up(lead + full[:L - 18])
        x0 = np.array([u0[len(lead) + i - 1] for i in idx])
        x1 = np.array([u1[len(lead) + i - 1] for i in idx])
        cmp_rows.append({"L": L, "n": len(idx), "rP0": spearmanr(x0, y).statistic, "rP1": spearmanr(x1, y).statistic})
    c = pd.DataFrame(cmp_rows).set_index("L")
    j = c.join(prim[prim.predictor == "P0_eq_full"].set_index("length")[["spearman", "n_pos"]].rename(
        columns={"spearman": "sP0", "n_pos": "nP0"})).join(
        prim[prim.predictor == "P1_eq_footprint"].set_index("length")[["spearman"]].rename(columns={"spearman": "sP1"}))
    print("lengths compared", len(j), "n_pos match", int((j.n == j.nP0).sum()),
          "max|dP0|", float((j.rP0 - j.sP0).abs().max()), "max|dP1|", float((j.rP1 - j.sP1).abs().max()))
    # non-A/C share of reactivity check (sanity: DMS on G/U should be weak)
    pr = prof.merge(m[["profile_id", "length"]], on="profile_id")
    print("raw mean reactivity by nucleotide (all WT lengths):", pr.groupby("nucleotide").reactivity.mean().round(4).to_dict())


if __name__ == "__main__":
    main()
