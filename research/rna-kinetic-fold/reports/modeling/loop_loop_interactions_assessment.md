# Loop–loop interactions (kissing loops, H-type pseudoknots): tools, model proposal, benchmark impact

Agent 04 (RNA structure and ensembles), 2026-10-16. Responds to DIRECTIVE.md §5.9, last bullet.
Sources are the S## ids in `agents/04_rna_structure_and_ensembles/sources.csv` (S21–S52 added for this report).
Scripts are in `agents/04_rna_structure_and_ensembles/pk_scripts/`, and the scan log is in `pk_scripts/outputs/`.
Labels used below:
- **VERIFIED** means executed or inspected on this machine.
- **DOCUMENTED** means taken from the cited source.
- **ASSUMED** means a modelling choice by Agent 04.

Throwaway work directory: `<home>\AppData\Local\Temp\rnakf_agent04_pk`. Nothing was installed into `.env`
or into the system.

## 1. Summary
- The ViennaRNA 2.7.2 **Python** API cannot score pseudoknots (VERIFIED):
  - `fc.eval_structure()` silently treats `[]` pairs as unpaired. The fluoride example scores −35.70 kcal/mol with and without the `[]` helix.
  - `vrna_pk_plex*` (PKplex) is not wrapped.
  - Only the helpers `ptable_pk`, `db_pk_remove` and `pt_pk_remove` exist.
  - The usable building blocks are `fc.eval_int_loop` / `fc.eval_hp_loop` (structure-independent loop energies), `RNA.duplexfold` / `duplex_subopt`, hard-constrained partition functions (opening energies) and `fc.params` (`TerminalAU` = 50 and `DuplexInit` = 410 dcal/mol).
- The **official ViennaRNA 2.7.2 Windows binaries** run here after extraction with 7-Zip from the TBI installer (sha256 recorded, S22). The installer was not run.
  - `RNAPKplex.exe` gives H-type and kissing-type single crossing helices on top of a nested structure.
  - `RNAlocmin.exe -k` has a gfold pseudoknot move set with H/K/L/M penalties, gradient descent, barrier tree and Arrhenius rates.
  - `Kinfold.exe` and `RNAup.exe` are also present.
  - All four ran (VERIFIED). The binaries are unsigned, so their trust rests on the official HTTPS source. A string scan found no network or process-spawning imports.
- No other pseudoknot tool is installable here (§2).
- **Recommendation**: a two-level model.
  - Level 1: nested ViennaRNA states.
  - Level 2: at most one or two crossing helices per state, scored with a literature penalty model.
  - **RNAPKplex-type** scoring (8.10 kcal/mol) is primary. It was the most specific in our test.
  - **pKiss** (H 9.0 / K 12.0) and **gfold/RNAlocmin** (9.6 / 12.6) are sensitivity models. **DP03/DP09** are bracketing extremes.
  - Kinetics: Arrhenius-over-saddle, with the pseudoknot initiation cost paid at the first crossing pair, as in the RNAlocmin gfold move set. This barrier treatment is ASSUMED, not measured.
- **Benchmark dependence**:
  - Fluoride (PK1, DOCUMENTED) and ZTP (H-type PK, DOCUMENTED) definitely depend on a pseudoknot.
  - yxjA (purine L2–L3 loop–loop, DOCUMENTED for the purine class) does too.
  - SRP does not (no pseudoknot in the Rfam consensus).
  - ppGpp/CBAG4P has at most one crossing pair in the Rfam consensus, so little dependence.
  - Affected nucleotides are a small fraction of each RNA (about 5–12%). Pseudoknots therefore cannot explain most of the gap between the noise ceiling (Spearman 0.84–0.89) and the best model (≤ 0.46) in E-004. They may matter disproportionately at regulatory nucleotides (§5).

## 2. Tool survey (Windows 11, no compiler / WSL / Docker)

| Tool | What it represents | Energy model / parameters | License | Usable here? | Runtime here |
|---|---|---|---|---|---|
| ViennaRNA 2.7.2 Python | nested structures only; G-quadruplex flag `md.gquad` | Turner 2004 | ViennaRNA licence (GitHub spdx NOASSERTION) | yes, but **no PK scoring** (VERIFIED) | – |
| RNAPKplex.exe 2.7.2 (S21, S22) | one crossing helix between two accessible intervals: H-type and kissing-type | nested MFE with both sites unpaired, plus interaction duplex energy, plus constant **8.10 kcal/mol** (`pk_penalty`, S21); unpaired window ≤ 30; dangles = 2 | as ViennaRNA | **yes, via subprocess** (VERIFIED) | 0.05 s (50 nt) to 0.66 s (183 nt) |
| RNAlocmin.exe `-k` (S23) | gfold genus-1 pseudoknots of types H, K, L, M; local minima; barrier tree; treekin rates | beta1 = 9.6 / 12.6 / 14.6 / 17.6 (in a multiloop 15.0 / 18.0 / 20.0 / 23.0); beta2 = 0.1 per pseudoknot base pair; beta3 = 0.1 per unpaired nt (`pknots.h`); applied over nested Turner energies | as ViennaRNA | **yes** (VERIFIED) | 0.2–0.8 s (63 nt, 300 subopts); 7.3 s (500 samples) |
| Kinfold.exe | nested kinetics only | Turner | as ViennaRNA | runs (`--version`); not needed for pseudoknots | – |
| RNAup.exe / RNAduplex / RNAplex | intermolecular hybridisation with accessibility | Turner + opening energies | as ViennaRNA | yes; equivalents also in Python (`duplexfold`, constrained pf) | – |
| pKiss / pknotsRG (S24–S27, S40) | canonical simple recursive H-type and kissing hairpins (K-type) | pkinit **9.00**, pkissinit **12.00**, npp **0.10** per unpaired base, pkmlinit **6.00** (nested pseudoknot in a pseudoknot part) (fold-grammars source); helix stacking unscaled | GPL-3 | **no** (Bellman's GAP; Linux/macOS builds; web server only) | – |
| HotKnots 2.4 (S28, S31) | heuristic; H-type, kissing hairpins and more complex types | DP03, DP09, RE, CC2006 models (values in §3) | GPL-3 | **no**: PyPI has only a C++-extension sdist and there is no compiler. Parameter files were read (VERIFIED) | – |
| Knotty (S36) | CCJ class (H, kissing hairpins, chains) | DP09-type | (GitHub, unverified) | **no**: PyPI "knotty" is an unrelated monitoring package (VERIFIED); C++ build needed | – |
| IPknot (S35) | MEA pseudoknots via integer programming over level-wise bpp | ViennaRNA/CONTRAfold bpp | GPL-3 (GitHub API) | **no**: releases are Linux x86_64 only (VERIFIED); C++17 + LP solver | – |
| ShapeKnots / ProbKnot (RNAstructure 6.6; S33, S34) | ShapeKnots: one pseudoknot per run, SHAPE-directed. ProbKnot: pairs that are mutually most probable (any crossing) | ShapeKnots P1 = **0.35**, P2 = **0.65** kcal/mol (the equation is only an image in PMC; not reproduced). ProbKnot: iterations 1, min helix 3, threshold 0 | GPL-2 | **probably yes**: Windows 64-bit CLI zip offered; download appears to need registration. Not downloaded or tested | – |
| LinearPartition | nested only | – | non-fee licence | no (C++) | – |
| Kinefold (S37, S38) | stochastic cotranscriptional kinetics **with pseudoknots and knots** (Isambert–Siggia loop entropies) | own model | not stated | **no locally** (Linux-only executable per download page); web form over http (VERIFIED reachable). Submitting sequences to a third party needs user approval | – |
| KnotFold (S39), SPOT-RNA | ML pseudoknot prediction | learned | – | no PyPI package; GPU/C++ stack not tried | – |

ProbKnot's rule (mutual maximum of P(i,j), helices ≥ 3) could be re-implemented on ViennaRNA bpp in a few lines. However, it uses the nested-model bpp, so it is a heuristic and not a pseudoknot energy model.

## 3. Penalty parameters (exact, as in the source files)

All values are in kcal/mol unless marked as a multiplier.

**Dirks–Pierce (DP03) model as implemented in HotKnots** (`pkmodelDP.dat`, `parameters_DP03.txt`):

| Parameter | Value |
|---|---|
| Ps (exterior pseudoloop) | 9.6 |
| Psm (pseudoknot inside a multiloop) | 15.0 |
| Psp (pseudoknot inside a pseudoloop) | 15.0 |
| Pb (per band) | 0.2 |
| Pup (per unpaired nt in pseudoloop) | 0.1 |
| Pps (per nested closed region) | 0.1 |
| stP (multiplier, stacks spanning a band) | 0.83 |
| intP (multiplier, interior loops spanning a band) | 0.83 |
| a / b / c (band-spanning multiloop) | 3.4 / 0.4 / 0.0 |

Sources: S28, S29.

**DP09** (Andronescu et al. 2010 re-estimate, S30; `parameters_DP09.txt`; field order checked in `src/paramsPK.cpp`):

| Parameter | Value |
|---|---|
| Ps | **−1.38** |
| Psm | 10.07 |
| Psp | 15.00 |
| Pb | 2.46 |
| Pup | 0.06 |
| Pps | 0.96 |
| stP | 0.89 |
| intP | 0.74 |
| a / b / c | 3.39 / 0.03 / 0.02 |
| a_p / b_p / c_p | 3.41 / 0.56 / 0.12 |

For an H-type pseudoknot (2 bands), the effective initiation is about 9.6 + 0.4 = 10.0 under DP03 and −1.38 + 4.92 = 3.54 under DP09, plus 83–89% stacking.

**Rivas–Eddy model in HotKnots** (`pkmodelRE.dat`, S32): Gw = 7, Gwh = 6, Q̃ = 0.2 per unpaired nt, P̃ = 0.1 per pair, g_interiorPseudo = 0.83 (multiplier), M̃ = 8.43.

**Cao & Chen 2006** loop-entropy tables are shipped in `pkmodelCC2006.dat`. They were not used here.

**Other models**:

| Model | Parameters | Source |
|---|---|---|
| pKiss | H = 9.00, K = 12.00, npp = 0.10, pkmlinit = 6.00 | S24, S25 |
| RNAPKplex | 8.10 | S21 |
| RNAlocmin gfold | 9.6 / 12.6 / 14.6 / 17.6; in a multiloop 15.0 / 18.0 / 20.0 / 23.0; 0.1 per pair; 0.1 per unpaired nt | S23 |
| ShapeKnots | P1 = 0.35, P2 = 0.65 | S33 |

Caveat (DOCUMENTED, pKiss manual S25): pseudoknot parameters "have not been measured in a wet lab". All of the above were fitted to, or chosen for, structure prediction, not kinetics. They differ widely: H-type initiation ranges from about 3.5 (DP09) to 10.0 (DP03). This spread is the dominant parameter uncertainty and must be propagated.

## 4. Recommended model

### 4a. Equilibrium (two-level)
States are (S, H), where:
- S is a nested structure (Turner 2004, ViennaRNA).
- H is a set of at most one crossing helix in v1 (two in v2), formed between unpaired nts of different loops of S.
- Types are H-type (one strand in a hairpin loop of S), K-type (both strands in two different hairpin loops) and other.

Energy:
```
E(S,H) = E_vienna(S) + ddG(H | S)

ddG_pkiss = E_stack(H) - sum_{X in hairpins hosting H} E_hp(X) + {9.00 + 3*0.10  (H, other) ; 12.00 + 4*0.10  (K)}

ddG_DP    = Pinit + nb*Pb + Pup*n_up + Pps*n_nested - sum_X E_hp(X) + stP*E_stack(H) - (1 - stP)*sum_X E_stack(stem X)
            (nb = 2 for H, 3 for K; Pinit = Ps, or Psm if the pseudoknot sits in a multiloop)

ddG_PKplex = [E_vienna(S' | both sites unpaired) - E_vienna(S)] + dG_int(H) + 8.10
```
Notes on the terms (ASSUMED):
- E_stack(H) = Σ `fc.eval_int_loop(i+k, j−k, i+k+1, j−k−1)` + `TerminalAU` at non-GC ends, divided by 100. Dangles and coaxial stacking are ignored.
- The DP form treats the hairpin stem(s) and H as the bands and n_up as the remaining hairpin-loop nts. This is an approximation of HotKnots' general recursion.
- In the PKplex form, dG_int is the duplex energy without initiation. This was inferred from RNAPKplex's verbose decomposition: for the fluoride PK1, dG_int = −11.40 for 5 bp, while our stacking sum is −9.5 and duplexfold gives −6.7 for 6 bp including `DuplexInit` 4.1. The `vrna_pk_plex` C source was not inspected, so the exact dangle treatment is unconfirmed.

Partition function: sample nested S by `fc.pbacktrack` (N ≥ 1000, `uniq_ML`). For each sample, set Z_S = 1 + Σ_H exp(−ddG(H|S)/RT), and estimate observables with weights ∝ Z_S. Within a sample, the pseudoknot-free state and each (S, H) are weighted 1/Z_S and exp(−ddG/RT)/Z_S. With ≤ 1 crossing helix this is an unbiased importance estimator for the restricted state space, because samples are drawn ∝ exp(−E(S)/RT). Per-nt P(unpaired) is used as now. Report every model and penalty value, not just one.

Cost (VERIFIED prototype `pk_two_level.py`): 0.05–1.2 s per sequence for ≤ 40 nested states (50–183 nt), all in Python.

### 4b. Kinetics (extension of `src/rnakf/kinetics/cotrans.py`)
1. **Candidates.** For each occupied nested state, propose the top k = 3 crossing helices by ddG (length ≥ 4 bp; see §5 on false positives). Both strands must have left the exit channel (existing `exit_offset_nt` logic).
2. **State strings.** Use extended dot-bracket (`[]`, read with `RNA.ptable_pk`). Energy is `E(S,H)` from 4a. **Never** pass `[]` structures to `eval_structure` or `findpath`: they are silently ignored (VERIFIED).
3. **Formation (S → S+H) and dissociation.**
   - If H's sites are unpaired in S, the saddle along the zipper path (pairs added one at a time) is
     `E_sad = E(S) + Pinit_eff + max_m [ partial stacking of the first m pairs + 0.1*m ]`. In practice this is ≈ E(S) + Pinit_eff + (first-pair cost, ≥ 0).
     The rate is `k = k0*exp(−(E_sad − E(S))/RT)`. Dissociation follows by detailed balance from the same saddle.
   - This mirrors the RNAlocmin gfold move set, where the first crossing pair pays beta1 (S23). In the RNAlocmin barrier tree the fluoride PK1 basin (−12.10) is separated from the best nested minimum (−10.90) by a printed barrier of 8.30 kcal/mol (VERIFIED, `run_rnalocmin_pk.py`).
   - Pinit_eff = f · Pinit, with f = 1 by default and f = 0.5 as a sensitivity value (ASSUMED). How much of the initiation term is a nucleation barrier, rather than a stability term, is not measured.
4. **Conflicts.** If H needs nts that are paired in S, use a two-step path: `findpath(S → S')` on nested structures (opening the conflicting pairs), then S' → S'+H. The saddle is the maximum of the two.
   - Nested moves of an (S, H) state that leave H's nts untouched get the findpath saddle plus the change in ddG(H|S).
   - Nested moves that touch H must go through the state with H dissociated.
   - This allows the competition required by §5.9: terminator invasion of a pseudoknot, as in fluoride and ZTP (S41, S43).
5. **Same k0** as nested moves (2e5 /s, not identifiable). Only orderings and regimes are interpretable.
6. **Validation targets** (literature, DOCUMENTED, S41), fluoride without NaF:
   - PK1 forms at transcript length about 58.
   - PK1 opens when the terminator nucleates at length 77.
   - With NaF, terminator nucleation is delayed to length 88. Ligand stabilisation is outside the current model.

**Literature-based vs assumed**:
- Literature-based: the penalty values in §3 (structure-fitted, not kinetic) and the Turner stacking energies.
- Assumed:
  - the decomposition formulas above;
  - the barrier placement and f;
  - the single k0;
  - the limit on the number of pseudoknot helices;
  - ignoring coaxial stacking, Mg²⁺ and non-canonical pairs. Kissing loops and the purine L2–L3 contact rely on non-canonical pairs and base quadruples (S45), which no tool here represents.

## 5. Tests on benchmark RNAs (VERIFIED; log `pk_scripts/outputs/run_pk_scan_2026-10-16.txt`)

Nested states: MFE plus subopt within 2 kcal/mol (≤ 40). RNAPKplex was run with defaults, and also with `-e 0 -s 3` to list candidates.

**Fluoride (CRCBFL, B. cereus crcB).** PK1 is nts 12–17 : 42–47, GGAGUU : GACUCC (S41). The sequence check passes.

| Model | Transcript lengths where PK1 (12–16 : 43–47) is the lowest state |
|---|---|
| RNAPKplex (default) | 50–66 nt (−14.10 vs nested −10.80 at 50–62 nt) |
| pKiss-like | 50–66 nt |
| DP09-like | 50–66 nt |
| DP03-like | never (ddG ≈ 0) |
| RNAlocmin gfold | lowest state at 63 nt: −12.10 vs −10.80 |

From 70 nt onward the nested terminator-containing structure wins in all models, and PK1 cannot be enumerated at full length. The opening energy of both sites at 82 nt is +17.3 kcal/mol. This is qualitatively consistent with the observed window, where PK1 forms around length 58 and opens when the terminator nucleates at 77 (S41). Exact length-matching depends on the exit offset and is not claimed.

Gradient descent with the gfold move set did **not** reach PK1 from nested samples. Adding the first crossing pair is uphill by about the initiation penalty. This is an explicit kinetic-barrier effect.

**ZTP (PFLZTP, 173 nt).**
- At 100 nt the pKiss-like model's best state contains GACGG (23–27) : CCGUC (89–93) inside the P3 hairpin loop, with ddG −5.0.
- This matches the Rfam RF01750 consensus pseudoknot location: J1/2 "…ACuGGCG…" with the P3 loop "GCCGacCGCC…" (S50). It is consistent with the H-type pseudoknot of S42/S43. The construct numbering differs from S43, so the mapping is approximate.
- By 120–130 nt the terminator hairpin dominates the nested states.
- RNAPKplex's full-length top hit (10–18 : 48–56) is not the native pseudoknot.

**yxjA (purine, 135 nt).**
- All models and RNAPKplex (−27.40 vs −25.40) predict a K-type kissing helix 37–42 : 63–68 (UAUGGU : ACCGUA) between the two hairpin loops. This is consistent with the purine-riboswitch L2–L3 loop–loop interaction (S45, S46).
- The native contact involves only a few Watson–Crick pairs within base quadruples. A 6-bp kissing helix is probably an overestimate of the canonical pairing. This was not checked against a yxjA reference.

**SRP (E. coli 4.5S).** No pseudoknot in Rfam RF00169 (S50). RNAPKplex (default) predicts none, which is correct. The pKiss-like and DP09-like models add 3-bp crossing helices with ddG −1.1 and −3.4 (probable false positives).

**CBAG4P (ppGpp, ykkC 2a).** Rfam RF00442 annotates one crossing pair. The described add-on helix pairs the aptamer ends and is nested (S48, S49). RNAPKplex nevertheless predicts a 9-bp pseudoknot (6–14 : 67–75) that the literature does not support, so it is a probable false positive.

**Specificity.** Two things look necessary to limit false positives:
- a minimum pseudoknot helix length of ≥ 4–5 bp;
- conservative penalties (8–10 kcal/mol).

DP09's low effective initiation and the 3-bp candidates over-predict. This is an n = 5 qualitative check, not a benchmark.

## 6. Which benchmark RNAs depend on loop–loop contacts

| RNA (benchmark id) | Loop–loop / pseudoknot contact | Evidence | Expected effect on nested predictions |
|---|---|---|---|
| Fluoride (CRCBFL, FLUORSW) | H-type PK1: P1 loop 12–17 with 42–47 | S41, S47, Rfam RF01734 (6 bp) | P1-loop and 42–47 reactivity mis-modelled in the ~58–77 nt window (longer with NaF) |
| ZTP (PFLZTP, PFLZTPS, ZTPRSW) | H-type PK J1/2 – P3 loop; disrupted by terminator invasion | S42, S43, Rfam RF01750 (5 bp) | aptamer PK nts and PK-mediated strand displacement not represented |
| yxjA purine (YXJA135/160/220) | L2–L3 kissing (loop–loop tertiary) | S45, S46 (purine class); S44 (yxjA cotranscriptional study) | loop nts appear unpaired in nested models; partly non-canonical |
| ppGpp (CBAG4P) | at most 1 crossing pair (Rfam RF00442) | S48, S49, S50 | small |
| SRP (SRPECLI, ECOSRP, SRPU21C, SRP21CR) | none in Rfam consensus | S50 | none expected |
| Hold-out (catalog metadata only; **no data values opened**) | glycine gcvT: no PK in RF00504, but a leader–linker K-turn tertiary interaction (S51); rnpB: two pseudoknots (RF00010, 8 + 4 bp); 23S rRNA: extensive long-range tertiary structure (not quantified) | S50, S51 | rnpB and 23S should depend on pseudoknots; glycine is a tertiary contact, not a loop–loop pair |

**Share of the noise-ceiling gap.** The nucleotides in these contacts are about 12 of 100–127 (fluoride), 10 of 157–173 (ZTP) and about 6–12 of 135–220 (yxjA). Even perfect handling would change only those positions, and only in some length windows. So pseudoknots plausibly explain a minor part of the E-004 gap (0.84–0.89 ceiling vs ≤ 0.46).

To test this, pre-register a benchmark-only ablation that recomputes Spearman/AUROC with and without the PK-site nucleotides masked, and compares per-length windows. It must not touch hold-out data.

## 7. Limitations and open items
- The decomposition formulas are approximations of the published grammars. They are not validated against pKiss/HotKnots outputs, because those tools cannot run here.
- RNAPKplex/RNAlocmin are external binaries (unsigned). Pin the sha256 (S22) if adopted, and keep them outside the project env with a retrieval script.
- No measured pseudoknot or kissing-loop formation rates were collected here. Barrier placement is ASSUMED, and literature rates should be sought (Agent 03/05) before any quantitative claim.
- ShapeKnots/ProbKnot (RNAstructure 6.6) would require the user to download the registered Windows CLI zip. Recommended as an external baseline if approved.
- Kinefold (cotranscriptional pseudoknot kinetics) is available only through its web server. It needs user approval to submit sequences.
