"""Agent 04: scan benchmark (non-hold-out) RNAs for loop-loop helices with RNAPKplex and the two-level prototype.

Usage:
  .env\\python.exe -I agents\\04_rna_structure_and_ensembles\\pk_scripts\\run_pk_scan.py [PATH_TO_RNAPKplex.exe]

RNAPKplex.exe (ViennaRNA 2.7.2 Windows build) was extracted with 7-Zip from the official TBI installer
Install-ViennaRNA-2.7.2_64bit.exe (sha256 139fea84...7fd3f) into a throwaway directory; it is NOT installed
and not part of the project. If no path is given, the RNAPKplex part is skipped.
Sequences: data/benchmarks/cotrans_probing_v2/profiles_meta.csv (benchmark, not hold-out).
"""
import os
import subprocess
import sys
import time

import pandas as pd
import RNA

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pk_two_level import best_pk_states, pk_dotbracket  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PKPLEX = sys.argv[1] if len(sys.argv) > 1 else None


def rnapkplex(seq, penalty=8.10, subopt=0.0):
    if not PKPLEX:
        return None, None
    t = time.time()
    r = subprocess.run([PKPLEX, "-v", "-e", str(penalty), "-s", str(subopt)], input=f">q\n{seq}\n",
                       capture_output=True, text=True, timeout=600,
                       env={**os.environ, "PATH": os.path.dirname(PKPLEX) + os.pathsep + os.environ["PATH"]})
    lines = [ln for ln in r.stdout.splitlines() if ln[:1] in "(.[" and ":" in ln]
    return lines, time.time() - t


def nested_states(seq, delta=2.0, cap=40):
    fc = RNA.fold_compound(seq)
    mfe_db, mfe = fc.mfe()
    md = RNA.md()
    md.uniq_ML = 1
    fc2 = RNA.fold_compound(seq, md)
    sub = fc2.subopt(int(delta * 100))
    dbs = [s.structure for s in sorted(sub, key=lambda s: s.energy)][:cap]
    if mfe_db not in dbs:
        dbs.insert(0, mfe_db)
    return dbs, mfe


def report(name, seq, known=None, delta=2.0):
    t0 = time.time()
    dbs, mfe = nested_states(seq, delta)
    res = best_pk_states(seq, dbs)
    t_tl = time.time() - t0
    print(f"\n### {name}  n={len(seq)}  nested MFE={mfe:.2f}  nested states={len(dbs)}  two-level time={t_tl:.2f}s")
    for m, rows in res.items():
        best = rows[0]
        bestpk = next(r for r in rows if r[3] is not None) if any(r[3] for r in rows) else None
        tag = "PK-containing" if best[3] else "nested"
        print(f"  [{m}] best overall: {tag} E={best[0]:.2f}")
        if bestpk:
            e, en, d, h, db = bestpk
            hit = ""
            if known:
                (a1, a2), (b1, b2) = known
                ov5 = set(range(h.i, h.i + h.L)) & set(range(a1, a2 + 1))
                ov3 = set(range(h.j - h.L + 1, h.j + 1)) & set(range(b1, b2 + 1))
                hit = f" overlaps-known={'YES' if ov5 and ov3 else 'no'}"
            print(f"     best PK state: E={e:.2f} (nested {en:.2f} + ddG {d:.2f}) {h.kind}-type "
                  f"{h.i}-{h.i + h.L - 1}:{h.j - h.L + 1}-{h.j}{hit}")
            print(f"     {pk_dotbracket(db, h)}")
        if known:
            kn = [r for r in rows if r[3] is not None and
                  set(range(r[3].i, r[3].i + r[3].L)) & set(range(known[0][0], known[0][1] + 1)) and
                  set(range(r[3].j - r[3].L + 1, r[3].j + 1)) & set(range(known[1][0], known[1][1] + 1))]
            if kn:
                e, en, d, h, db = kn[0]
                rank = rows.index(kn[0]) + 1
                print(f"     known-PK best: E={e:.2f} (nested {en:.2f} + ddG {d:.2f}) rank {rank}/{len(rows)} "
                      f"dE vs best={e - best[0]:+.2f}")
            else:
                print("     known PK helix not enumerable on these nested states (strands paired or same loop)")
    hits, t = rnapkplex(seq)
    if hits is not None:
        print(f"  [RNAPKplex -e 8.10] {t:.2f}s top: {hits[0] if hits else 'none'}")
        hits0, _ = rnapkplex(seq, penalty=0.0, subopt=3.0)
        for ln in hits0[:3]:
            print(f"  [RNAPKplex -e 0 -s 3] {ln}")


meta = pd.read_csv(os.path.join(ROOT, "data", "benchmarks", "cotrans_probing_v2", "profiles_meta.csv"))
full = meta.sort_values("length").groupby("construct").tail(1).set_index("construct")["sequence"].to_dict()

# Fluoride (B. cereus crcB): PK1 nts 12-17 : 42-47 (Watters et al. 2016, doi:10.1038/nsmb.3316);
# benchmark sequence numbering starts at the same 5' end (checked: nts 12-17 = GGAGUU, 42-47 = GACUCC).
fl = full["CRCBFL"]
assert fl[11:17] == "GGAGUU" and fl[41:47] == "GACUCC"
for L in (50, 58, 62, 66, 70, 77, 82, 100, len(fl)):
    report(f"fluoride CRCBFL 1-{L}", fl[:L], known=((12, 17), (42, 47)))

for c in ("PFLZTP", "CBAG4P", "YXJA135", "SRPECLI"):
    report(f"{c} full", full[c])
