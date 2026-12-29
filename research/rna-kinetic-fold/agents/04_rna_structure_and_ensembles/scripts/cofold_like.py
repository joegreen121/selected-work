"""CoFold-like distance scaling implemented as a ViennaRNA generic soft constraint.

Reimplements lib/fold.c::separationModifier from the CoFold source (derived from ViennaRNA 2.0.4):
    s(d)  = alpha*exp(-d/tau) + 1 - alpha,   d = j - i
    E' = s*E      if E <= 0
    E' = (2-s)*E  if E > 0
applied to the loop energy of every loop CLOSED by pair (i,j): hairpin, interior/stack/bulge,
and the multiloop closing term (closing stem + MLclosing). Not applied to exterior loop terms
or to multiloop branch (inner stem) terms.
"""
import math, sys, time
import RNA

ALPHA, TAU = 0.5, 640.0


def make_cofold_fc(seq, alpha=ALPHA, tau=TAU, md=None, with_pf=True):
    md = md or RNA.md()
    fc = RNA.fold_compound(seq, md)
    fc_plain = RNA.fold_compound(seq, md)  # separate object: evaluating loops on fc itself would recurse into the callback
    P = fc_plain.params
    S = fc_plain.sequence_encoding2  # 0..n+1 encoded, S[0]=n
    pair = md.pair
    kT = (md.temperature + 273.15) * 1.98717 * md.betaScale  # cal/mol; Vienna energies are in dcal (10 cal)/mol
    n = len(seq)
    dangles = md.dangles

    def scale(d, e):
        s = alpha * math.exp(-d / tau) + 1.0 - alpha
        return int((s if e <= 0 else (2.0 - s)) * e)  # C int truncation, as CoFold

    def ml_closing(i, j):
        # closing pair (i,j) seen from inside the multiloop = reversed pair (j,i), as in CoFold fold.c
        tt = pair[S[j]][S[i]]
        if dangles == 2:
            e = RNA.E_MLstem(tt, S[j - 1], S[i + 1], P)
        elif dangles == 0:
            e = RNA.E_MLstem(tt, -1, -1, P)
        else:
            raise NotImplementedError("CoFold-like scaling implemented for dangles 0 and 2 only")
        return e + P.MLclosing  # E_MLstem already includes TerminalAU

    def delta(i, j, k, l, d):
        if d == RNA.DECOMP_PAIR_HP:
            e = fc_plain.eval_hp_loop(i, j)
        elif d == RNA.DECOMP_PAIR_IL:
            e = fc_plain.eval_int_loop(i, j, k, l)
        elif d == RNA.DECOMP_PAIR_ML:
            e = ml_closing(i, j)
        else:
            return 0
        return scale(j - i, e) - e

    def f_cb(i, j, k, l, d, data):
        return delta(i, j, k, l, d)

    def exp_cb(i, j, k, l, d, data):
        de = delta(i, j, k, l, d)
        return math.exp(-10.0 * de / kT) if de else 1.0

    fc.sc_add_f(f_cb)
    if with_pf:
        fc.sc_add_exp_f(exp_cb)
    return fc, delta


def cofold_energy_of(seq, structure, alpha=ALPHA, tau=TAU):
    """Independent evaluator: sum scaled loop energies by explicit loop decomposition."""
    fc = RNA.fold_compound(seq)
    base = fc.eval_structure(structure)
    pt = RNA.ptable(structure)
    _, delta = make_cofold_fc(seq, alpha, tau, with_pf=False)
    tot = 0
    n = len(seq)
    for i in range(1, n + 1):
        j = pt[i]
        if j <= i:
            continue
        # find inner pairs of loop closed by (i,j)
        inner = []
        k = i + 1
        while k < j:
            if pt[k] > k:
                inner.append((k, pt[k])); k = pt[k] + 1
            else:
                k += 1
        if not inner:
            tot += delta(i, j, 0, 0, RNA.DECOMP_PAIR_HP)
        elif len(inner) == 1:
            tot += delta(i, j, inner[0][0], inner[0][1], RNA.DECOMP_PAIR_IL)
        else:
            tot += delta(i, j, 0, 0, RNA.DECOMP_PAIR_ML)
    return base + tot / 100.0


if __name__ == "__main__":
    tests = {
        "toy50": "GGGAAAUCCCGCUUCGGCGGGAUUUCCCAAAGGGAUCCGCAAGGCGUUUU",
        "ABCD": "GGAACCGUCUCCCUCUGCCAAAAGGUAGAGGGAGAUGGAGCAUCUCUCUCUACGAAGCAGAGAGAGACGAAGG",
        "tRNAphe": "GCGGAUUUAGCUCAGUUGGGAGAGCGCCAGACUGAAGAUCUGGAGGUCCUGUGUUCGAUCCACAGAAUUCGCACCA",
    }
    import random
    random.seed(7)
    tests["rand400"] = "".join(random.choice("ACGU") for _ in range(400))
    tests["rand1000"] = "".join(random.choice("ACGU") for _ in range(1000))
    for name, seq in tests.items():
        t0 = time.time(); s0, e0 = RNA.fold_compound(seq).mfe(); t_plain = time.time() - t0
        t0 = time.time(); fc, _ = make_cofold_fc(seq); s1, e1 = fc.mfe(); t_cf = time.time() - t0
        ev = cofold_energy_of(seq, s1)
        print(f"{name} n={len(seq)}")
        print(f"  RNAfold MFE  {e0:8.2f} ({t_plain:.2f}s)" + (f"  {s0}" if len(seq) <= 80 else ""))
        print(f"  CoFold-like  {e1:8.2f} ({t_cf:.2f}s)" + (f"  {s1}" if len(seq) <= 80 else ""))
        print(f"  independent re-evaluation of CoFold-like structure: {ev:.2f}  (match={abs(ev-e1)<0.011})")
        print(f"  bp distance RNAfold vs CoFold-like: {RNA.bp_distance(s0, s1)}")
        if len(seq) <= 400:
            fc.exp_params_rescale(e1); t0 = time.time(); fc.pf(); print(f"  CoFold-like pf ok ({time.time()-t0:.2f}s), MEA: {fc.MEA()[0] if len(seq)<=80 else '...'}")
