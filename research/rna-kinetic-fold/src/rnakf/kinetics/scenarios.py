"""Designed in-silico scenarios for section 5.9 (reversible opening, competition, barriers, coexistence, splicing).

These are MODEL-BEHAVIOUR checks on designed sequences: they verify that the engine can represent each qualitative
regime required by the directive. They are not experimental validation and are labelled as such everywhere.
Each scenario defines a sequence, kinetic settings, and two signature pair sets ("local" and "alternative"); the
harness reports the simulated occupancy of states containing each signature over time, plus the equilibrium
probability of each signature for comparison (thermodynamic favourability vs kinetic accessibility).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import RNA

from ..folding.structure_utils import pairs_from_db
from .cotrans import KineticConfig, simulate
from .timing import Pause, TranscriptionScenario
from ..splicing.kinetics import IntronKinetics, SplicingScenario


def rc(s: str) -> str:
    return s[::-1].translate(str.maketrans("ACGU", "UGCA"))


def helix_pairs(i5: int, j3: int, n: int) -> list[tuple[int, int]]:
    """n stacked pairs (i5, j3), (i5+1, j3-1), ... (1-based)."""
    return [(i5 + k, j3 - k) for k in range(n)]


@dataclass
class Scenario:
    key: str
    title: str
    expectation: str
    sequence: str
    local: list[tuple[int, int]]
    alternative: list[tuple[int, int]]
    rate_nt_s: float = 50.0
    post_s: float = 60.0
    pauses: list[tuple[int, float]] = field(default_factory=list)
    introns: list[tuple[int, int, float]] = field(default_factory=list)  # start, end, t_half_min
    k0: float = 2e5


def _region(sig: list[tuple[int, int]]):
    """Signature -> (5' nucleotides, 3' partner region). Matching is register-independent: a structure carries the
    signature if >= 60 % of the 5' nucleotides pair anywhere inside the partner region (robust to slippage)."""
    return sorted({i for i, _ in sig}), (min(j for _, j in sig), max(j for _, j in sig))


def _carries(pairs, five, region, frac: float = 0.6) -> bool:
    partner = {}
    for i, j in pairs:
        partner[i], partner[j] = j, i
    return sum(1 for i in five if region[0] <= partner.get(i, -1) <= region[1]) >= frac * len(five)


def _occ(snap, sig: list[tuple[int, int]], frac: float = 0.6) -> float:
    """Simulated occupancy of states carrying the signature (signature in original pre-mRNA coordinates)."""
    five, region = _region(sig)
    inv = {k + 1: p for k, p in enumerate(snap.original_positions)}
    return sum(w for s, _e, w in snap.states
               if _carries({(inv[i], inv[j]) for i, j in pairs_from_db(s)}, five, region, frac))


def equilibrium_signature(seq: str, sig) -> float:
    """Equilibrium probability (1000 Boltzmann samples) that a structure carries the signature."""
    md = RNA.md()
    md.uniq_ML = 1
    fc = RNA.fold_compound(seq, md)
    _, e = fc.mfe()
    fc.exp_params_rescale(e)
    fc.pf()
    RNA.init_rand(1)
    samples = fc.pbacktrack(1000)
    five, region = _region(sig)
    return sum(_carries(pairs_from_db(s), five, region) for s in samples) / len(samples)


def run(sc: Scenario, cfg: KineticConfig | None = None) -> dict:
    cfg = cfg or KineticConfig(chunk_nt=2, post_transcription_s=sc.post_s, k0=sc.k0, window_nt=40)
    tsc = TranscriptionScenario(rate_median_kb_min=sc.rate_nt_s * 60 / 1000, rate_sigma_ln=0, exit_offset_nt=0,
                                termination_dwell_s=0, pauses=[Pause(p, d) for p, d in sc.pauses])
    ssc = None
    if sc.introns:
        ssc = SplicingScenario(introns=[IntronKinetics(a, b, t_half_min=t) for a, b, t in sc.introns], min_distance_nt=0)
    tr = simulate(sc.sequence, tsc, ssc, cfg)
    rows = [{"time_s": s.time_s, "length": s.length, "event": s.event, "local": _occ(s, sc.local),
             "alternative": _occ(s, sc.alternative)} for s in tr.snapshots]
    final_seq = "".join(sc.sequence[p - 1] for p in tr.snapshots[-1].original_positions)
    remap = {p: k + 1 for k, p in enumerate(tr.snapshots[-1].original_positions)}
    eq = {}
    for name, sig in (("local", sc.local), ("alternative", sc.alternative)):
        s2 = [(remap[i], remap[j]) for i, j in sig if i in remap and j in remap]
        eq[name] = equilibrium_signature(final_seq, s2) if len(s2) >= 0.6 * len(sig) else 0.0
    return {"key": sc.key, "title": sc.title, "expectation": sc.expectation, "trajectory": rows,
            "equilibrium_final_molecule": eq, "splice_times_s": tr.splice_times, "n_snapshots": len(rows)}


def build_scenarios() -> list[Scenario]:
    S = []
    # S1: strong local GC hairpin; a short, weak complement appears later -> local helix persists.
    a = "GGGCGCGG"
    s1 = a + "GAAA" + rc(a) + "A" * 30 + rc(a)[:4]
    S.append(Scenario("S1_local_persists", "Local helix remains stable despite later transcription",
                      "local ~1 throughout; alternative ~0 kinetically and at equilibrium",
                      s1, helix_pairs(1, 20, 8), helix_pairs(5, len(s1), 4)))
    # S2: weak AU local hairpin; strong GC long-range partner appears ~30 nt later -> rapid replacement.
    x = "GCGCAUAUG"
    s2 = x + "GAAA" + "CAUAU" + "A" * 25 + rc(x)
    S.append(Scenario("S2_local_replaced", "Local helix replaced by a competing long-range interaction",
                      "local forms first, then alternative takes over within seconds after its partner emerges",
                      s2, helix_pairs(5, 18, 5), helix_pairs(1, len(s2), 9)))
    # S3: local hairpin contains G-U wobbles; the downstream partner is the perfect Watson-Crick complement of the
    # same strand (more stable) but offers no toehold: switching requires breaking the local helix from inside.
    core = "GGACGCUGGCAG"  # non-repetitive: avoids register slippage between the competing partners
    partner = list(rc(core))
    for i in (0, 4, 8):  # core G at these indices pairs with U (wobble) in the local partner
        assert core[i] == "G"
        partner[len(core) - 1 - i] = "U"
    s3 = core + "GAAA" + "".join(partner) + "A" * 30 + rc(core)
    S.append(Scenario("S3_kinetic_barrier", "Thermodynamically favourable alternative fails to form (barrier)",
                      "local persists over the simulated window although alternative dominates at equilibrium",
                      s3, helix_pairs(1, 2 * len(core) + 4, len(core)), helix_pairs(1, len(s3), len(core))))
    # S4: moderate local hairpin with a 3' single-stranded toehold-binding region; the new sequence binds the
    # toehold then invades one arm (displacement through partially opened intermediates).
    arm = "GCAUCG"
    toe = "AUCCA"
    s4 = arm + "GAAA" + rc(arm) + toe + "A" * 50 + rc(rc(arm) + toe)  # hairpin far outside the recent window
    j_alt = len(s4)
    S.append(Scenario("S4_transient_opening", "Transient opening lets a competing structure nucleate and stabilise",
                      "alternative (toehold + arm) captures the arm via partial opening; faster than without toehold",
                      s4, helix_pairs(1, 16, 6), helix_pairs(11, j_alt, 11)))
    # S5: bistable switch: middle segment pairs with 5' or 3' copy; similar energies, moderate barrier.
    p = "CGAUCGG"
    s5 = p + "GAAA" + rc(p) + "GAAA" + p
    S.append(Scenario("S5_coexistence", "Two conformations coexist with time-dependent probabilities",
                      "hairpin-1 first; occupancy shifts toward a mixed ensemble over time",
                      s5, helix_pairs(1, 18, 7), helix_pairs(12, 29, 7), post_s=600.0))
    # S6: exon1 segment pairs with an intronic complement (local, early); exon2 contains a second complement.
    A = "GGCAGCGG"
    intron = "GUAAGU" + "GAAA" + rc(A) + "A" * 12 + "UUUCAG"
    s6 = "AA" + A + intron + "A" * 6 + rc(A) + "AA"
    i_start, i_end = 11, 10 + len(intron)
    j_ex2 = len(s6) - 2
    S.append(Scenario("S6_splicing_landscape", "Splicing changes the landscape and permits a new interaction",
                      "exon1-intron helix before splicing; exon1-exon2 helix after intron removal",
                      s6, helix_pairs(3, i_start + 6 + 4 + 8 - 1, 8), helix_pairs(3, j_ex2, 8),
                      introns=[(i_start, i_end, 0.05)], post_s=60.0))
    return S
