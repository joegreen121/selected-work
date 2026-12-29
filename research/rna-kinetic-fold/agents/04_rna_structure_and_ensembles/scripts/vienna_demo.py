"""Verified ViennaRNA 2.7.2 Python API demonstrations (Agent 04)."""
import math, time
import RNA

print("ViennaRNA", RNA.__version__)
seq = "GGGAAAUCCCGCUUCGGCGGGAUUUCCCAAAGGGAUCCGCAAGGCGUUUU"  # 50 nt toy
print("seq", seq, len(seq))

# --- 1. MFE ---
md = RNA.md()            # model details; defaults: T=37, dangles=2
print("md.temperature", md.temperature, "md.dangles", md.dangles)
fc = RNA.fold_compound(seq, md)
mfe_s, mfe_e = fc.mfe()
print("MFE", mfe_s, round(mfe_e, 2))

# --- 2. Energy of an arbitrary structure ---
print("eval_structure(MFE)", round(fc.eval_structure(mfe_s), 2))
alt = "((((....))))" + "." * (len(seq) - 12)
print("eval_structure(alt)", alt, round(fc.eval_structure(alt), 2))
print("RNA.energy_of_struct-free one-liner:", round(RNA.fold_compound(seq).eval_structure(mfe_s), 2))

# --- 3. Partition function, bpp ---
fc.exp_params_rescale(mfe_e)  # avoid overflow for long seqs
pf_s, G = fc.pf()
print("pf structure", pf_s, "ensemble G", round(G, 3))
print("P(MFE)", round(fc.pr_structure(mfe_s), 4))
bpp = fc.bpp()   # tuple of tuples, 1-indexed, upper triangle (i<j)
n = len(seq)
punp = [1.0 - sum(bpp[min(i, j)][max(i, j)] for j in range(1, n + 1) if j != i) for i in range(1, n + 1)]
print("P(unpaired) first 10", [round(x, 3) for x in punp[:10]])
top = sorted(((bpp[i][j], i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1)), reverse=True)[:5]
print("top bpp", [(i, j, round(p, 3)) for p, i, j in top])
pl = fc.plist_from_probs(0.1)
print("plist (p>0.1) count", len(pl), "first", (pl[0].i, pl[0].j, round(pl[0].p, 3)))

# --- 4. MEA / centroid / ensemble defect / entropy ---
mea_s, mea = fc.MEA()          # gamma=1 default; fc.MEA(gamma)
print("MEA", mea_s, round(mea, 3))
mea_s2, _ = fc.MEA(2.0)
print("MEA gamma=2", mea_s2)
cen_s, cen_d = fc.centroid()
print("centroid", cen_s, "mean dist to ensemble", round(cen_d, 3))
print("ensemble_defect(MFE)", round(fc.ensemble_defect(mfe_s), 4))
print("mean_bp_distance", round(fc.mean_bp_distance(), 3))
ent = fc.positional_entropy()
print("positional entropy[1..5]", [round(x, 3) for x in list(ent)[1:6]])

# --- 5. Stochastic sampling with probabilities ---
RNA.cvar.uniq_ML = 1  # recommended before pbacktrack (needed for some modes)
md_s = RNA.md(); md_s.uniq_ML = 1
fcs = RNA.fold_compound(seq, md_s)
s0, e0 = fcs.mfe(); fcs.exp_params_rescale(e0); fcs.pf()
RNA.init_rand(42)
samples = fcs.pbacktrack(1000)
from collections import Counter
cnt = Counter(samples)
kT = (md_s.temperature + 273.15) * 1.98717 / 1000.0
print("1000 samples, distinct:", len(cnt))
for s, c in cnt.most_common(4):
    e = fcs.eval_structure(s)
    print(f"  {s} freq={c/1000:.3f} P_boltz={fcs.pr_structure(s):.3f} E={e:.2f}")
nr = fcs.pbacktrack(5, RNA.PBACKTRACK_NON_REDUNDANT)
print("non-redundant 5:", [(s, round(fcs.pr_structure(s), 4)) for s in nr])

# --- 6. Suboptimals ---
subs = fc.subopt(200)  # within 2.00 kcal/mol (units: dcal)
print("subopt within 2 kcal/mol:", len(subs))
for s in subs[:3]:
    print("  ", s.structure, round(s.energy, 2))
zk = fc.subopt_zuker()  # NOTE: prints one "[ERROR] Added N bps" line per structure to stderr in 2.7.2 (harmless debug output)
print("zuker subopt count", len(zk))

# --- 7. Temperature ---
for T in (25, 37, 55):
    mdT = RNA.md(); mdT.temperature = T
    s, e = RNA.fold_compound(seq, mdT).mfe()
    print(f"T={T}", s, round(e, 2))

# --- 8. SHAPE soft constraints ---
# synthetic reactivities: high on positions predicted unpaired in MFE (TEST DATA, NOT EXPERIMENTAL)
react = [0.9 if c == "." else 0.05 for c in mfe_s]
react[20] = -999  # missing value convention: negative => ignored
data = [0.0] + react   # 1-indexed list, index 0 dummy
fcd = RNA.fold_compound(seq)
fcd.sc_add_SHAPE_deigan(data, 1.8, -0.6)   # m, b (kcal/mol), Deigan 2009 defaults
print("SHAPE Deigan MFE", fcd.mfe())
fcz = RNA.fold_compound(seq)
fcz.sc_add_SHAPE_zarringhalam(data, 0.5, 0.5, "O")  # beta, x-shift, normalization ('O' = none? see docs)
print("SHAPE Zarringhalam MFE", fcz.mfe())
fcz.pf(); print("Zarringhalam pf ok, P(unpaired pos1)", round(1 - sum(fcz.bpp()[1][j] for j in range(2, n + 1)), 3))
# generic soft constraint: per-nt unpaired bonus (kcal/mol, negative favours unpaired)
fcu = RNA.fold_compound(seq)
for i in range(1, 6):
    fcu.sc_add_up(i, -1.0)
print("sc_add_up MFE", fcu.mfe())
# hard constraint example
fch = RNA.fold_compound(seq)
fch.hc_add_from_db("x" * 5 + "." * (n - 5))   # first 5 forced unpaired
print("hard constraint MFE", fch.mfe())

# --- 9. Local folding (RNAplfold) & accessibility (RNAup-like) ---
long = seq * 4
W, L, u = 80, 40, 10
mdl = RNA.md(); mdl.window_size = W; mdl.max_bp_span = L
t = time.time()
up = RNA.pfl_fold_up(long, u, W, L)   # up[i][k]: P(stretch of length k ending at i unpaired)
print("pfl_fold_up shape", len(up), len(up[1]), "P(pos 10 unpaired, u=1)", round(up[10][1], 3), f"{time.time()-t:.3f}s")
plf = RNA.pfl_fold(long, W, L, 0.01)
print("pfl_fold plist entries", len(plf))
# fold_compound window API
fcw = RNA.fold_compound(long, mdl, RNA.OPTION_WINDOW)
acc = {}
def cb(v, v_size, i, maxsize, what, data):
    if what & RNA.PROBS_WINDOW_UP:
        data[i] = v[1] if v_size >= 1 else None
fcw.probs_window(1, RNA.PROBS_WINDOW_UP, cb, acc)
print("probs_window UP pos10", round(acc[10], 3))
# Opening energy for a site (RNAup-style): -kT ln P_unpaired
p = up[30][10]
print("opening energy for 10-nt ending at 30:", round(-kT * math.log(p), 3), "kcal/mol")

# --- 10. 2D layout coordinates ---
xy = RNA.simple_xy_coordinates(mfe_s)
print("simple_xy first 3", [(round(c.X, 2), round(c.Y, 2)) for c in list(xy)[:3]])
nv = RNA.naview_xy_coordinates(mfe_s)
print("naview first 3", [(round(c.X, 2), round(c.Y, 2)) for c in list(nv)[:3]])
RNA.svg_rna_plot(seq, mfe_s, r"<home>\AppData\Local\Temp\rnakf_agent04\demo.svg")
print("svg written")

# --- 11. Parameter sets ---
RNA.params_load_RNA_Andronescu2007()
print("Andronescu2007, fold_compound(seq) WITHOUT md (can be stale, see notes)", RNA.fold_compound(seq).mfe())
print("Andronescu2007, fold_compound(seq, RNA.md())", RNA.fold_compound(seq, RNA.md()).mfe())
RNA.params_load_RNA_Turner2004()
print("Turner2004 restored, without md (can be stale)", RNA.fold_compound(seq).mfe())
print("Turner2004 restored, with RNA.md()", RNA.fold_compound(seq, RNA.md()).mfe())

# --- 12. Cotranscriptional-ish: prefix folding ---
for L_ in (20, 30, 40, 50):
    print("prefix", L_, RNA.fold_compound(seq[:L_], RNA.md()).mfe()[0])

# --- 13. CoFold-like distance scaling: see cofold_like.py ---
