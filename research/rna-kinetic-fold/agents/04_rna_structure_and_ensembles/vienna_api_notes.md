# ViennaRNA 2.7.2 Python API — verified notes (Agent 04)

Date: 2026-10-16. Environment: `<repo>\.env\python.exe` (Python 3.11.17, conda-forge build,
Windows 11), `import RNA; RNA.__version__ == "2.7.2"` (pip wheel `ViennaRNA==2.7.2`).

All outputs below are **real outputs** produced by the scripts in `agents/04_rna_structure_and_ensembles/scripts/`
(`vienna_demo.py`, `vienna_demo2.py`, `cofold_like.py`), run on 2026-10-16. Sequences are toy/test sequences;
**all "SHAPE reactivities" here are synthetic test data, not experimental measurements.**

Conventions that bit us (verified):
- Energies returned to Python are kcal/mol floats; internal soft-constraint callbacks use **integer dcal/mol** (1/100 kcal).
- `bpp()` returns a tuple of tuples, **1-indexed**, upper triangle only (`bpp[i][j]`, i<j); row/col 0 are dummies.
- SHAPE/probing vectors are **1-indexed** (element 0 is a dummy). Passing a 0-based list silently shifts data by one
  (verified: same data gave -56.84 vs -61.09 kcal/mol for 0- vs 1-based input to `probing_data_deigan`).
- **Missing reactivity: use a negative value (e.g. -999).** Verified: -999 contributes no pseudo-energy; 0.0 gives a
  pairing bonus; **NaN is NOT treated as missing** (produced a different, undefined-looking energy). Sanitize NaN -> -999.
- **Parameter-set caching:** after `RNA.params_load_RNA_*()`, `RNA.fold_compound(seq)` *without* an explicit model-details
  object can still use the previous parameter set. Isolated reproduction (fresh process):
  ```
  default -26.10 ; params_load_RNA_Andronescu2007() ; fold_compound(seq).mfe() -> -26.10 (STALE)
  fold_compound(seq, RNA.md()).mfe() -> -26.04 (Andronescu applied) ; fold_compound(seq) again -> -26.04
  ```
  Rule: **always build `md = RNA.md()` after changing parameters/global settings and pass it explicitly.**
- `fc.subopt_zuker()` prints one `[ERROR]   Added N bps` line per structure to stderr in 2.7.2 (debug noise; results fine).
- The pip wheel ships **no command-line programs** (no RNAfold.exe, RNAplfold, Kinfold, RNAup) — only the Python module.
- `RNA.plot_layout(...)` returns an opaque SWIG object with no x/y accessors from Python; use
  `RNA.simple_xy_coordinates`, `RNA.naview_xy_coordinates`, `RNA.simple_circplot_coordinates` instead.
- Generic soft-constraint callbacks must take exactly 6 arguments `(i, j, k, l, d, data)` and must **not** evaluate
  energies on the same fold_compound (recursion -> `RuntimeError`); use a second plain fold_compound.
- RNAup's interaction (`pf_unstru`/`pf_interact`) is not exposed in the Python API; accessibility is available via
  `RNA.pfl_fold_up` / `fc.probs_window`.

---

## 1. MFE, model details, energy of a given structure

```python
import RNA
seq = "GGGAAAUCCCGCUUCGGCGGGAUUUCCCAAAGGGAUCCGCAAGGCGUUUU"
md = RNA.md()                      # temperature=37, dangles=2 by default
fc = RNA.fold_compound(seq, md)
mfe_s, mfe_e = fc.mfe()
fc.eval_structure(mfe_s)           # free energy of any dot-bracket structure (kcal/mol)
fc.eval_structure("((((....))))" + "."*38)
```
Output:
```
md.temperature 37.0 md.dangles 2
MFE ((((((((((((....)))))))))))).........(((...))).... -26.1
eval_structure(MFE) -26.1
eval_structure(alt) ((((....))))...................................... -0.3
```
Per-loop decomposition: `fc.eval_structure_verbose(s)`, `fc.eval_loop_pt(i, RNA.ptable(s))` (dcal/mol int),
`fc.eval_hp_loop(i,j)`, `fc.eval_int_loop(i,j,k,l)` (dcal/mol int).

## 2. Partition function, base-pair probabilities, per-nt unpaired probability

```python
fc.exp_params_rescale(mfe_e)       # avoids overflow on long sequences
pf_s, G = fc.pf()                  # pf_s = pseudo dot-bracket (,{}|), G = ensemble free energy
fc.pr_structure(mfe_s)             # Boltzmann probability of one structure
bpp = fc.bpp()                     # 1-indexed upper triangle
n = len(seq)
punp = [1 - sum(bpp[min(i,j)][max(i,j)] for j in range(1, n+1) if j != i) for i in range(1, n+1)]
pl = fc.plist_from_probs(0.1)      # list of (i, j, p) objects with p > 0.1
# numpy version:  P = np.array(fc.bpp()); P = P + P.T; punp = 1 - P[1:,1:].sum(1)
```
Output:
```
pf structure ((((((((((((....))))))))))))...,,{,,{(,,..})})}}}, ensemble G -27.121
P(MFE) 0.1909
P(unpaired) first 10 [0.002, 0.0, 0.0, 0.001, 0.003, 0.002, 0.001, 0.0, 0.0, 0.0]
top bpp [(9, 20, 1.0), (8, 21, 1.0), (3, 26, 1.0), (10, 19, 1.0), (2, 27, 1.0)]
plist (p>0.1) count 26 first (1, 28, 0.998)
```

## 3. MEA, centroid, ensemble defect, entropy

```python
mea_s, mea = fc.MEA()          # gamma = 1; fc.MEA(gamma) for other gamma (needs fc.pf() first)
cen_s, cen_d = fc.centroid()   # centroid + mean bp distance to ensemble
fc.ensemble_defect(mfe_s)      # normalized ensemble defect (0..1)
fc.mean_bp_distance()
fc.positional_entropy()        # 1-indexed list of Shannon entropies
```
Output:
```
MEA ((((((((((((....))))))))))))........((....))...... 41.552
MEA gamma=2 ((((((((((((....))))))))))))....((((((....)).)))).
centroid ((((((((((((....))))))))))))........((....))...... mean dist to ensemble 4.608
ensemble_defect(MFE) 0.1984
mean_bp_distance 6.598
positional entropy[1..5] [0.017, 0.001, 0.001, 0.01, 0.028]
```

## 4. Stochastic (Boltzmann) sampling with probabilities

```python
md = RNA.md(); md.uniq_ML = 1          # required for stochastic backtracking
fc = RNA.fold_compound(seq, md)
s, e = fc.mfe(); fc.exp_params_rescale(e); fc.pf()
RNA.init_rand(42)                       # reproducible seed
samples = fc.pbacktrack(1000)           # list of dot-brackets (with replacement)
fc.pr_structure(s)                      # exact Boltzmann probability of each sample
nr = fc.pbacktrack(5, RNA.PBACKTRACK_NON_REDUNDANT)   # distinct samples
```
Output (frequency in 1000 samples vs exact Boltzmann probability):
```
1000 samples, distinct: 105
  ((((((((((((....)))))))))))).........(((...))).... freq=0.189 P_boltz=0.191 E=-26.10
  ((((((((((((....))))))))))))...(((((((....)).))))) freq=0.128 P_boltz=0.138 E=-25.90
  ((((((((((((....))))))))))))....((((((....)).)))). freq=0.117 P_boltz=0.117 E=-25.80
  ((((((((((((....)))))))))))).....((..(((...)))..)) freq=0.079 P_boltz=0.072 E=-25.50
non-redundant 5: [('...(((((((....)).)))))', 0.138), ('...(((...)))....', 0.1909), ... ]   (truncated here)
```

## 5. Suboptimal structures

```python
subs = fc.subopt(200)          # all structures within 2.00 kcal/mol (delta in dcal/mol); s.structure, s.energy
zk = fc.subopt_zuker()         # Zuker suboptimals (stderr debug noise, see above)
```
Output:
```
subopt within 2 kcal/mol: 15
   ((((((((((((....)))))))))))).........(((...))).... -26.1
   ((((((((((((....))))))))))))...(((((((....)).))))) -25.9
   ((((((((((((....))))))))))))....((((((....)).)))). -25.8
zuker subopt count 285
```

## 6. Temperature

```python
md = RNA.md(); md.temperature = 25      # degrees C; set BEFORE creating the fold_compound
RNA.fold_compound(seq, md).mfe()
```
Output:
```
T=25 ((((((((((((....))))))))))))...(((((((....)).))))) -33.15
T=37 ((((((((((((....)))))))))))).........(((...))).... -26.1
T=55 ((((((((((((....)))))))))))).........(((...))).... -17.35
```
Also available: `fc.heat_capacity(Tmin, Tmax, Tincrement)` (verified returns list of results).

## 7. SHAPE / probing soft constraints

Defaults exposed as constants (verified):
```
Deigan defaults m,b: 1.8 -0.6
Zarringhalam defaults beta, conversion, default prob: 0.89 Os1.6i-2.29 0.5
```
```python
data = [0.0] + reactivities                 # 1-indexed; negative = missing
fc = RNA.fold_compound(seq)
fc.sc_add_SHAPE_deigan(data, 1.8, -0.6)     # m, b (kcal/mol); dG(i) = m*ln(r+1)+b on stacked nts
fc = RNA.fold_compound(seq)
fc.sc_add_SHAPE_zarringhalam(data, 0.89, 0.5, "M")   # beta, default prob, conversion string
# new 2.7 interface (same data convention):
fc = RNA.fold_compound(seq); fc.sc_probing(RNA.probing_data_deigan(data, 1.9, -0.7))
# Eddy-style likelihood with built-in DMS priors:
pd = RNA.probing_data_eddy(data, 37.0, RNA.PROBING_STRATEGY_EDDY_OPTIONS_DEFAULT,
                           list(RNA.probing_data_prior_probing_DMS_unpaired),
                           list(RNA.probing_data_prior_probing_DMS_paired))
fc = RNA.fold_compound(seq); fc.sc_probing(pd)
# generic per-nt unpaired bonus/penalty (kcal/mol):  fc.sc_add_up(i, -1.0)
# hard constraints: fc.hc_add_from_db("xxxxx......")   ('x' = must be unpaired)
```
Output (yeast tRNA-Phe, synthetic reactivities generated from the cloverleaf + noise):
```
plain MFE  (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... -22.40
Deigan(1.9,-0.7) MFE (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... -61.09 | bp-dist to ref 0
  eval_structure includes SHAPE pseudo-energies? eval(s)= -61.09  plain eval(s)= -22.4
  missing=-999: eval(ref) = -61.09
  missing=0.0: eval(ref) = -64.59
  missing=NaN: eval(ref) = -52.59
Zarringhalam MFE ... -11.69 | bp-dist to ref 0
probing_data_deigan MFE ... -56.84     (0-based input -> data shifted; use 1-based)
Eddy DMS-prior MFE ... -53.42 bp-dist 0
```
Important: once soft constraints are added, `mfe()` energies and `eval_structure()` **include pseudo-energies**;
report thermodynamic energies by re-evaluating on a plain fold_compound. The `pf()`/`bpp()` of a constrained
fold_compound gives the probing-constrained ensemble.

## 8. Local folding (RNAplfold) and accessibility (RNAup-style opening energy)

```python
up  = RNA.pfl_fold_up(seq, ulength=10, window_size=80, max_bp_span=40)  # up[i][u]: P(seq[i-u+1..i] unpaired)
plf = RNA.pfl_fold(seq, 80, 40, 0.01)                                   # local bp probabilities (plist)
md = RNA.md(); md.window_size = 80; md.max_bp_span = 40
fcw = RNA.fold_compound(seq, md, RNA.OPTION_WINDOW)
acc = {}
def cb(v, v_size, i, maxsize, what, data):
    if what & RNA.PROBS_WINDOW_UP:
        data[i] = v[1]           # u = 1
fcw.probs_window(1, RNA.PROBS_WINDOW_UP, cb, acc)
kT = (37 + 273.15) * 1.98717 / 1000                    # kcal/mol
dG_open = -kT * math.log(up[30][10])                    # opening energy of 10 nt ending at 30
```
Output (200 nt = toy sequence x4):
```
pfl_fold_up shape 201 11 P(pos 10 unpaired, u=1) 0.017 0.033s
pfl_fold plist entries 313
probs_window UP pos10 0.017
opening energy for 10-nt ending at 30: 6.054 kcal/mol
```

## 9. 2D layout coordinates and plots

```python
xy = RNA.simple_xy_coordinates(s)       # list of COORDINATE (.X, .Y), length n+1 (last = sentinel)
nv = RNA.naview_xy_coordinates(s)       # NAView layout (same format)
ci = RNA.simple_circplot_coordinates(s) # unit-circle layout
RNA.svg_rna_plot(seq, s, "out.svg")     # returns 1 on success
RNA.ptable(s)                           # pair table, ptable[0] = n, ptable[i] = partner or 0
```
Output:
```
simple_xy first 3 [(100.0, 100.0), (115.0, 100.0), (130.0, 100.0)]
naview first 3 [(58.15, 98.51), (43.5, 95.3), (28.85, 92.09)]
simple_xy n coords 77 first (100.0, 100.0)     (tRNA, n=76)
naview n coords 77 first (126.9, 222.4)
circular first (0.0, -1.0)
svg_rna_plot rc 1
```
Mountain plot: height h(i) = number of pairs enclosing/at i (simple loop over dot-bracket; see vienna_demo2.py);
ensemble mountain: m(k) = sum_{i<=k<j} P_ij (from `bpp()`); `RNA.dist_mountain` exists for distances.

## 10. Parameter sets

```python
RNA.params_load_RNA_Turner2004()     # default; also _Turner1999, _Andronescu2007, _Langdon2018, DNA_Mathews*
RNA.params_load("file.par")          # ViennaRNA-format parameter file
md = RNA.md(); fc = RNA.fold_compound(seq, md)   # pass a NEW md after loading (cache issue, see top)
```
Output: Andronescu2007 MFE -26.04 (`((((((((((((....))))))))))))........((....))......`), Turner2004 -26.10;
Turner1999 -31.70 (verified MLclosing parameter changes 930 -> 440 -> 340 dcal/mol).

## 11. Kinetic / landscape utilities in the Python API

```python
fc.path_findpath_saddle(s1, s2)   # saddle energy of direct refolding path (dcal/mol int)
fc.path_findpath(s1, s2, width=10)# list of path steps (.s, .en)
fc.neighbors(pt), fc.eval_move(s, i, j)   # move-set primitives (gradient walks, custom Kinfold-like sims)
```
Output: `findpath saddle (kcal/mol) -21.6`, `path steps 11 max E -21.6`.

## 12. Prefix (cotranscriptional snapshot) folding

```python
for L in (20, 30, 40, 50): RNA.fold_compound(seq[:L], RNA.md()).mfe()
```
Output:
```
prefix 20 ........((((....))))
prefix 30 ((((((((((((....))))))))))))..
prefix 40 ((((((((((((....))))))))))))............
prefix 50 ((((((((((((....)))))))))))).........(((...)))....
```
(Equilibrium prefix folding only — no kinetics; DrTransformer is the kinetic counterpart.)

## 13. CoFold-like distance scaling (generic soft-constraint callback)

See `scripts/cofold_like.py` (full code) and findings.md §3. Core:
```python
fc.sc_add_f(f_cb)        # f_cb(i,j,k,l,d,data) -> int dcal/mol added to loop closed by (i,j)
fc.sc_add_exp_f(exp_cb)  # Boltzmann factor version for pf(): exp(-10*delta/kT_cal)
# d in {RNA.DECOMP_PAIR_HP, RNA.DECOMP_PAIR_IL, RNA.DECOMP_PAIR_ML}; loop energies from a 2nd plain fold_compound;
# ML closing term: RNA.E_MLstem(pair[S[j]][S[i]], S[j-1], S[i+1], P) + P.MLclosing
```
Output:
```
toy50  RNAfold -26.10 (0.00s) | CoFold-like -25.65 (0.05s) | independent re-eval -25.65 match=True | bp dist 0
ABCD   RNAfold -42.60 | CoFold-like -41.72 (0.15s) | match=True | bp dist 0
tRNAphe RNAfold -22.40 | CoFold-like -21.06 (0.23s) | match=True | bp dist 0
rand400 RNAfold -105.00 (0.16s) | CoFold-like -94.76 (12.01s) | match=True | bp dist 113 ; pf 65.8 s
rand1000 RNAfold -297.00 (1.14s) | CoFold-like -251.47 (115.95s) | match=True | bp dist 391
```
Python callbacks make this ~75-100x slower than plain MFE; acceptable for benchmarking <= ~1-2 kb, not for
transcriptome scale (would need a C-level callback or precomputed per-pair approximation).
