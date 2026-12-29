"""Agent 04: RNAlocmin (ViennaRNA 2.7.2 Windows build) with the gfold pseudoknot move set (-k) on the fluoride
riboswitch 1-63 transcript, with and without the literature PK1 (nts 12-16:43-47; Watters 2016 doi:10.1038/nsmb.3316).

Usage: .env\\python.exe -I agents\\04_rna_structure_and_ensembles\\pk_scripts\\run_rnalocmin_pk.py PATH\\TO\\RNAlocmin.exe OUTDIR
RNAlocmin.exe extracted (7-Zip, not installed) from the official TBI installer; OUTDIR should be a scratch directory.
gfold PK penalties in RNAlocmin source (src/RNAlocmin/pknots.h, retrieved 2026-10-16):
  beta1 = 9.6 (H) / 12.6 (K) / 14.6 (L) / 17.6 (M) kcal/mol; inside multiloop 15.0 / 18.0 / 20.0 / 23.0;
  beta2 = 0.1 per base pair forming the pseudoknot; beta3 = 0.1 per unpaired nucleotide.
"""
import os
import subprocess
import sys
import time

import RNA

exe, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
env = {**os.environ, "PATH": os.path.dirname(exe) + os.pathsep + os.environ["PATH"]}
seq = "UUAUAGGCGAUGGAGUUCGCCAUAAACGCUGCUUAGCUAAUGACUCCUACCAGUAUCACUACU"
nested = "((((.(((((......)))))))))..(((....)))".ljust(len(seq), ".")
pk = list(nested)
for k in range(5):
    pk[11 + k] = "["
    pk[46 - k] = "]"
pk = "".join(pk)
subs = [s.structure for s in RNA.fold_compound(seq).subopt(300)]


def run(name, structs, args):
    inp = os.path.join(out, name + ".in")
    with open(inp, "w") as fh:
        fh.write(seq + "\n" + "\n".join(structs) + "\n")
    t = time.time()
    with open(inp) as fh:
        r = subprocess.run([exe] + args, stdin=fh, capture_output=True, text=True, cwd=out, env=env, timeout=600)
    print(f"== {name} {' '.join(args)}  ({time.time() - t:.2f}s)")
    print("\n".join(r.stdout.splitlines()[:8]))


run("pk1_only", [pk], ["-k"])                          # is PK1 a local minimum in the gfold model? energy?
run("subopt_pk_moves", subs, ["-k", "-n", "5"])         # can gradient descent from nested states reach a PK?
run("pk1_plus_subopt", [pk] + subs, ["-k", "-n", "5", "--bartree", "--rates", "--rates-file=rates.out"])
print("nested E(ViennaRNA eval_structure) =", RNA.fold_compound(seq).eval_structure(nested))
