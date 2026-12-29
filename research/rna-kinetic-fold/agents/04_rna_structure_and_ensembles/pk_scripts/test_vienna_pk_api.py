"""Agent 04 - what the ViennaRNA 2.7.2 *Python* API can and cannot do for loop-loop / pseudoknot (PK) pairs.

Run:  .env\\python.exe -I agents\\04_rna_structure_and_ensembles\\pk_scripts\\test_vienna_pk_api.py
Read-only: imports RNA from the project env, installs nothing, writes nothing.
"""
import RNA

print("ViennaRNA", RNA.__version__)

# 1. Is PKplex (vrna_pk_plex*) wrapped?  -> look for any symbol containing 'pk_plex' / 'pkplex'
syms = [s for s in dir(RNA) if "plex" in s.lower() or "pk" in s.lower()]
print("PK/plex symbols in Python API:", syms)
print("  vrna_pk_plex exposed:", any("pk_plex" in s.lower() or "pkplex" in s.lower() for s in syms))

# 2. Does eval_structure understand '[]' crossing pairs?  (B. cereus crcB fluoride riboswitch, 82 nt,
#    PK1 = nts 12-17 : 42-47 per Watters et al. 2016, doi:10.1038/nsmb.3316)
seq = "UUAUAGGCGAUGGAGUUCGCCAUAAACGCUGCUUAGCUAAUGACUCCUACCAGUAUCACUACUGGUAGGAGUCUAUUUUUUU"
fc = RNA.fold_compound(seq)
nested, e_mfe = fc.mfe()
pk = list(nested)
for k in range(4):  # an arbitrary crossing helix 13-16 : 31-34 (RNAPKplex candidate)
    pk[12 + k] = "["
    pk[33 - k] = "]"
pk = "".join(pk)
print("nested :", nested, round(e_mfe, 2))
print("with []:", pk, round(fc.eval_structure(pk), 2))
print("  -> eval_structure ignores '[]' (pairs scored as unpaired):", abs(fc.eval_structure(pk) - e_mfe) < 1e-6)
print("ptable_pk recognises [] :", RNA.ptable_pk(pk)[13], "(partner of nt 13)")
print("ptable    ignores    [] :", RNA.ptable(pk)[13])
print("db_pk_remove            :", RNA.db_pk_remove(pk) == nested)

# 3. Building blocks that DO work for scoring a crossing helix outside the nested DP:
#    - stacking of any helix via fc.eval_int_loop(i,j,i+1,j-1) (structure-independent loop evaluation)
#    - terminal AU/GU penalty and duplex initiation from fc.params
#    - RNA.duplexfold / duplex_subopt (RNAduplex-like hybridisation of two segments; includes DuplexInit)
P = fc.params
print("TerminalAU (dcal/mol):", P.TerminalAU, " DuplexInit (dcal/mol):", P.DuplexInit)
i, j, L = 12, 47, 6  # PK1 helix G12-C47 ... U17-G42
stack = sum(fc.eval_int_loop(i + k, j - k, i + k + 1, j - k - 1) for k in range(L - 1))
print("PK1 helix 12-17:42-47 stacking sum (kcal/mol):", stack / 100)
d = RNA.duplexfold(seq[i - 1:i - 1 + L], seq[j - L:j])
print("duplexfold of the two PK1 segments:", d.structure, d.energy, "(includes DuplexInit + dangles)")

# 4. Accessibility (opening energy) of a segment, i.e. what RNAup/RNAPKplex add: dG_open = G(segment unpaired) - G
fc.exp_params_rescale(e_mfe)
g_all = fc.pf()[1]
fc2 = RNA.fold_compound(seq)
fc2.hc_add_up(12, RNA.CONSTRAINT_CONTEXT_ALL_LOOPS)
for p in range(12, 18):
    fc2.hc_add_up(p, RNA.CONSTRAINT_CONTEXT_ALL_LOOPS)
for p in range(42, 48):
    fc2.hc_add_up(p, RNA.CONSTRAINT_CONTEXT_ALL_LOOPS)
fc2.exp_params_rescale(e_mfe)
g_u = fc2.pf()[1]
print("opening energy of 12-17 & 42-47 (ensemble, kcal/mol):", round(g_u - g_all, 2))

# 5. Other non-nested features present in the Python API
print("G-quadruplex model flag md.gquad available:", hasattr(RNA.md(), "gquad"))
