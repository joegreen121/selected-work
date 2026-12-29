"""Agent 04 prototype: two-level loop-loop (pseudoknot / kissing-hairpin) scoring on top of nested ViennaRNA states.

NOT part of the engine. Exploratory, approximate. Every penalty value below is copied from a cited source file;
the *decomposition* used to apply them to a nested state + one crossing helix is an approximation by Agent 04
(see reports/modeling/loop_loop_interactions_assessment.md section 4).

Level 1: nested structure S (ViennaRNA Turner 2004, eval_structure).
Level 2: one extra helix H whose strands lie in unpaired regions of S that belong to different loops of S
         (so H crosses >= 1 pair of S). Classified as
           H-type : exactly one strand of H lies in a hairpin loop of S, the other in an enclosing/sibling loop
           K-type : both strands lie in two different hairpin loops (kissing loops)
           other  : remaining loop-loop pairings (e.g. interior/multiloop to outside) - scored like H-type
E(S + H) = E(S) + ddG(H | S, model).

Models (kcal/mol):
  pkiss : pKiss / fold-grammars defaults  pkinit=9.00 (H), pkissinit=12.00 (K), npp=0.10 per explicitly
          unpaired base (3 for H, 4 for K), nested PK in a PK loop +6.00 (pkmlinit; not used here).
          Source: github.com/jlab/fold-grammars Extensions/rnaoptions_defaults.hh, Extensions/pknot_extras.hh,
          Algebras/MFE/alg_pknot_mfe.gap (retrieved 2026-10-16); manual: BiBiServ pKiss.
          Helix stacking unscaled.
  dp03  : Dirks & Pierce 2003 (doi:10.1002/jcc.10296) as implemented in HotKnots 2.4 file pkmodelDP.dat /
          parameters_DP03.txt: Ps=9.6 (exterior), Psm=15.0 (inside multiloop), Psp=15.0, Pb=0.2 per band,
          Pup=0.1 per unpaired nt in pseudoloop, Pps=0.1 per nested closed region, stP=intP=0.83 (multiplier
          for stacks / interior loops spanning a band).
  dp09  : Andronescu, Pop & Condon 2010 (doi:10.1261/rna.1689910) re-estimated DP parameters as shipped in
          HotKnots 2.4 parameters_DP09.txt: Ps=-1.38, Psm=10.07, Psp=15.00, Pb=2.46, Pup=0.06, Pps=0.96,
          stP=0.89, intP=0.74.  (Order of fields verified against HotKnots src/paramsPK.cpp.)
"""
from __future__ import annotations

from dataclasses import dataclass

import RNA

PKISS = dict(H=9.00, K=12.00, npp=0.10)
DP = {
    "dp03": dict(Ps=9.6, Psm=15.0, Psp=15.0, Pb=0.2, Pup=0.1, Pps=0.1, stP=0.83, intP=0.83),
    "dp09": dict(Ps=-1.38, Psm=10.07, Psp=15.00, Pb=2.46, Pup=0.06, Pps=0.96, stP=0.89, intP=0.74),
}
CANON = {"AU", "UA", "GC", "CG", "GU", "UG"}


@dataclass
class PKHelix:
    i: int  # 5' strand start (1-based), pairs (i+k, j-k), k < L
    j: int
    L: int
    kind: str  # H / K / other
    loop5: tuple  # closing pair of loop containing 5' strand ((0,0) = exterior)
    loop3: tuple


def loop_of(pt, k):
    """Closing pair (p,q) of the loop that contains unpaired position k; (0,0) for the exterior loop."""
    n = pt[0]
    p = k - 1
    while p >= 1:
        q = pt[p]
        if q > p and q > k:  # p opens a pair enclosing k
            return (p, q)
        if q and q < p:  # p closes a pair -> jump over it
            p = q - 1
        else:
            p -= 1
    return (0, 0)


def is_hairpin(pt, cp):
    p, q = cp
    return p > 0 and all(pt[x] == 0 for x in range(p + 1, q))


def enumerate_pk_helices(seq, db, min_len=3, max_len=12, min_loop_gap=3):
    """Maximal crossing helices between unpaired nts of different loops of nested structure db."""
    pt = RNA.ptable(db)
    n = len(seq)
    unp = [False] + [pt[k] == 0 for k in range(1, n + 1)]
    lp = {k: loop_of(pt, k) for k in range(1, n + 1) if unp[k]}
    out = []
    seen = set()
    for i in range(1, n + 1):
        if not unp[i]:
            continue
        for j in range(n, i + min_loop_gap, -1):
            if not unp[j] or (i, j) in seen or seq[i - 1] + seq[j - 1] not in CANON:
                continue
            if lp[i] == lp[j]:
                continue  # same loop -> would be a nested pair, handled by the nested model
            # do not start inside an extendable helix (maximality)
            if i > 1 and j < n and unp[i - 1] and unp[j + 1] and seq[i - 2] + seq[j] in CANON \
                    and lp[i - 1] == lp[i] and lp[j + 1] == lp[j]:
                continue
            L = 0
            while (i + L < j - L - min_loop_gap and unp[i + L] and unp[j - L]
                   and seq[i + L - 1] + seq[j - L - 1] in CANON
                   and lp[i + L] == lp[i] and lp[j - L] == lp[j] and L < max_len):
                seen.add((i + L, j - L))
                L += 1
            if L >= min_len:
                h5, h3 = is_hairpin(pt, lp[i]), is_hairpin(pt, lp[j])
                kind = "K" if (h5 and h3) else ("H" if (h5 or h3) else "other")
                out.append(PKHelix(i, j, L, kind, lp[i], lp[j]))
    return out


def helix_energy(fc, i, j, L):
    """Stacking + terminal AU/GU penalties of helix (i+k, j-k), kcal/mol. Turner 2004 via ViennaRNA."""
    e = sum(fc.eval_int_loop(i + k, j - k, i + k + 1, j - k - 1) for k in range(L - 1))
    P = fc.params
    for a, b in ((i, j), (i + L - 1, j - L + 1)):
        if fc.sequence[a - 1] + fc.sequence[b - 1] not in ("GC", "CG"):
            e += P.TerminalAU
    return e / 100.0


def stem_stack_energy(fc, pt, cp):
    """Stacking energy of the contiguous stem ending at hairpin closing pair cp (walk outward)."""
    p, q = cp
    e = 0
    while p > 1 and pt[p - 1] == q + 1:
        e += fc.eval_int_loop(p - 1, q + 1, p, q)
        p, q = p - 1, q + 1
    return e / 100.0


def ddg(fc, seq, db, h: PKHelix, model: str):
    """Free-energy change (kcal/mol) of adding PK helix h to nested structure db (approximate decomposition)."""
    pt = RNA.ptable(db)
    eh = helix_energy(fc, h.i, h.j, h.L)
    hp_loops = [cp for cp in (h.loop5, h.loop3) if is_hairpin(pt, cp)]
    d_hp = -sum(fc.eval_hp_loop(*cp) / 100.0 for cp in hp_loops)  # hairpin loops become pseudoloops
    if model == "pkiss":
        init = PKISS["K"] + 4 * PKISS["npp"] if h.kind == "K" else PKISS["H"] + 3 * PKISS["npp"]
        return eh + d_hp + init
    p = DP[model]
    nb = 3 if h.kind == "K" else 2
    # parent loop of the pseudoknot: loop that encloses the hairpin stem(s); multiloop -> Psm
    outer = h.loop3 if h.loop5 in hp_loops else h.loop5
    if h.kind == "K":
        outer = loop_of(pt, hp_loops[0][0]) if hp_loops[0][0] > 1 else (0, 0)
    is_ml = outer != (0, 0) and sum(1 for x in range(outer[0] + 1, outer[1]) if pt[x] > x) >= 2
    init = p["Psm"] if is_ml else p["Ps"]
    # unpaired nts left in the hairpin loop(s) after placing the PK strand (pseudoloop interior)
    in_h = set(range(h.i, h.i + h.L)) | set(range(h.j - h.L + 1, h.j + 1))
    n_up = sum(1 for cp in hp_loops for x in range(cp[0] + 1, cp[1]) if x not in in_h)
    stems = sum(stem_stack_energy(fc, pt, cp) for cp in hp_loops)
    return (init + nb * p["Pb"] + p["Pup"] * n_up + d_hp
            + p["stP"] * eh - (1 - p["stP"]) * stems)


def best_pk_states(seq, nested_states, models=("pkiss", "dp03", "dp09"), min_len=3):
    """For each model: list of (E_total, E_nested, ddG, helix, nested_db) sorted by E_total."""
    fc = RNA.fold_compound(seq)
    res = {m: [] for m in models}
    for db in nested_states:
        en = fc.eval_structure(db)
        for m in models:
            res[m].append((en, en, 0.0, None, db))
        for h in enumerate_pk_helices(seq, db, min_len=min_len):
            for m in models:
                d = ddg(fc, seq, db, h, m)
                res[m].append((en + d, en, d, h, db))
    for m in models:
        res[m].sort(key=lambda t: t[0])
    return res


def pk_dotbracket(db, h: PKHelix | None):
    s = list(db)
    if h:
        for k in range(h.L):
            s[h.i + k - 1] = "["
            s[h.j - k - 1] = "]"
    return "".join(s)
