"""Part 2: probing-data API details, missing values, layout coordinates, AUROC scoring (Agent 04)."""
import math
import RNA
import numpy as np

print("Deigan defaults m,b:", RNA.PROBING_METHOD_DEIGAN2009_DEFAULT_m, RNA.PROBING_METHOD_DEIGAN2009_DEFAULT_b)
print("Zarringhalam defaults beta, conversion, default prob:", RNA.PROBING_METHOD_ZARRINGHALAM2012_DEFAULT_beta,
      RNA.PROBING_METHOD_ZARRINGHALAM2012_DEFAULT_conversion, RNA.PROBING_METHOD_ZARRINGHALAM2012_DEFAULT_probability)

seq = "GCGGAUUUAGCUCAGUUGGGAGAGCGCCAGACUGAAGAUCUGGAGGUCCUGUGUUCGAUCCACAGAAUUCGCACCA"  # yeast tRNA-Phe
ref = "(((((((..((((........)))).(((((.......))))).....(((((.......))))))))))))...."  # standard cloverleaf
n = len(seq)
fc = RNA.fold_compound(seq)
mfe_s, mfe_e = fc.mfe()
print("plain MFE ", mfe_s, mfe_e)

# SYNTHETIC reactivities derived from the reference cloverleaf + noise (TEST ONLY, not experimental data)
rng = np.random.default_rng(0)
react = np.where(np.array(list(ref)) == ".", rng.gamma(2.0, 0.5, n), rng.gamma(0.5, 0.1, n))
react[[0, 1, 2]] = -999.0  # mark first 3 as missing
data = [0.0] + list(react)

# --- Deigan, 1-indexed list with dummy at index 0; negative values = missing ---
fcd = RNA.fold_compound(seq)
fcd.sc_add_SHAPE_deigan(data, 1.9, -0.7)
s, e = fcd.mfe()
print("Deigan(1.9,-0.7) MFE", s, round(e, 2), "| bp-dist to ref", RNA.bp_distance(s, ref))
print("  eval_structure includes SHAPE pseudo-energies? eval(s)=", round(fcd.eval_structure(s), 2),
      " plain eval(s)=", round(RNA.fold_compound(seq).eval_structure(s), 2))

# missing-value check: data with -999 vs data with 0 at missing positions
for label, fill in (("missing=-999", -999.0), ("missing=0.0", 0.0), ("missing=NaN", float("nan"))):
    d2 = list(data); d2[1:4] = [fill] * 3
    f2 = RNA.fold_compound(seq); f2.sc_add_SHAPE_deigan(d2, 1.9, -0.7)
    print(f"  {label}: eval(ref) = {f2.eval_structure(ref):.2f}")

# --- Zarringhalam ---
fcz = RNA.fold_compound(seq)
fcz.sc_add_SHAPE_zarringhalam(data, 0.89, 0.5, "M")  # 'M' = linear mapping (see RNAfold --shapeConversion)
s, e = fcz.mfe()
print("Zarringhalam MFE", s, round(e, 2), "| bp-dist to ref", RNA.bp_distance(s, ref))

# --- 2.7 probing_data API ---
pd = RNA.probing_data_deigan(list(react), 1.9, -0.7)  # 0-based list? test below
fcp = RNA.fold_compound(seq)
print("sc_probing applied sets:", fcp.sc_probing(pd))
s, e = fcp.mfe()
print("probing_data_deigan MFE", s, round(e, 2))

# --- DMS via Eddy-style priors (Cordero/Eddy kernel density priors shipped in 2.7) ---
try:
    pdE = RNA.probing_data_eddy(list(react), RNA.probing_data_prior_probing_DMS_unpaired, RNA.probing_data_prior_probing_DMS_paired)
    fce = RNA.fold_compound(seq); fce.sc_probing(pdE); print("probing_data_eddy (DMS priors) MFE", fce.mfe())
except Exception as ex:
    print("eddy API call failed:", type(ex).__name__, ex)

# --- per-nucleotide unpaired probability from bpp, and AUROC vs reactivity ---
def p_unpaired(fc):
    fc.pf()
    P = np.array(fc.bpp())
    P = P + P.T
    return 1.0 - P[1:, 1:].sum(axis=1)

def auroc(scores, labels):
    """Mann-Whitney AUROC; labels 1 = positive. Ties get half credit."""
    scores, labels = np.asarray(scores), np.asarray(labels).astype(bool)
    pos, neg = scores[labels], scores[~labels]
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return gt / (len(pos) * len(neg))

pu = p_unpaired(RNA.fold_compound(seq))
mask = react >= 0
print("AUROC(reactivity -> predicted P(unpaired)>0.5 labels)", round(auroc(react[mask], (pu > 0.5)[mask]), 3))
print("AUROC(P(unpaired) -> reference unpaired labels)", round(auroc(pu, np.array(list(ref)) == "."), 3))
from scipy.stats import spearmanr
print("Spearman(reactivity, P(unpaired))", round(spearmanr(react[mask], pu[mask]).correlation, 3))

# --- 2D layout coordinates ---
xy = RNA.simple_xy_coordinates(ref)          # list of COORDINATE(X,Y), length n+1 (last is sentinel)
print("simple_xy n coords", len(xy), "first", (round(xy[0].X, 1), round(xy[0].Y, 1)))
nv = RNA.naview_xy_coordinates(ref)
print("naview n coords", len(nv), "first", (round(nv[0].X, 1), round(nv[0].Y, 1)))
ci = RNA.simple_circplot_coordinates(ref)
print("circular first", (round(ci[0].X, 3), round(ci[0].Y, 3)))
try:
    coords = RNA.plot_coords(ref, RNA.PLOT_TYPE_PUZZLER) if hasattr(RNA, "plot_coords") else None
    print("RNA.plot_coords available:", coords is not None)
except Exception as ex:
    print("plot_coords failed", ex)
out = r"<home>\AppData\Local\Temp\rnakf_agent04\trna.svg"
print("svg_rna_plot rc", RNA.svg_rna_plot(seq, ref, out))
print("ptable", list(RNA.ptable(ref))[:6], "| pair list from db:", [(p.i, p.j) for p in RNA.ptable_pk if False] if False else "use RNA.ptable")
# mountain plot data: height = number of enclosing pairs
h = 0; mount = []
for c in ref:
    if c == "(": h += 1; mount.append(h)
    elif c == ")": mount.append(h); h -= 1
    else: mount.append(h)
print("mountain (MFE-type) first 12", mount[:12])
