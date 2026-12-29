import time, RNA
from rnakf.kinetics.scenarios import build_scenarios, run, equilibrium_signature
from rnakf.folding.structure_utils import pairs_from_db
for sc in build_scenarios():
    # sanity: signatures are valid complementary pairs
    bad = [(i, j) for i, j in sc.local + sc.alternative if (sc.sequence[i-1], sc.sequence[j-1]) not in {("G","C"),("C","G"),("A","U"),("U","A"),("G","U"),("U","G")}]
    t = time.time(); r = run(sc)
    tr = r["trajectory"]
    pick = [tr[0], tr[len(tr)//4], tr[len(tr)//2], tr[3*len(tr)//4], tr[-2], tr[-1]]
    print(f"\n{sc.key} len={len(sc.sequence)} {time.time()-t:.1f}s badpairs={bad[:3]} mfe={RNA.fold(sc.sequence)[0]}")
    for x in pick: print(f"   t={x['time_s']:8.2f} L={x['length']:3d} local={x['local']:.2f} alt={x['alternative']:.2f}  {x['event']}")
    print("   equilibrium(final molecule):", {k: round(v,2) for k,v in r['equilibrium_final_molecule'].items()}, "splice", r["splice_times_s"])
