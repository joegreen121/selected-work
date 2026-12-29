"""Cotranscriptional + splicing-aware kinetic folding on a coarse-grained structure graph.

Design (DrTransformer-inspired; Badelt, Lorenz & Hofacker 2023, Bioinformatics 39:btad034):
- The RNA is a *changing* molecule: nucleotides emerge over time (rnakf.kinetics.timing) and introns may be
  removed (rnakf.splicing.kinetics). Unlike DrTransformer, sequence deletion (splicing) is a first-class event.
- A population (occupancy vector) is kept over a small set of secondary structures. After each change of the
  molecule, candidate structures are generated from each occupied structure:
    (a) the structure itself (new nts unpaired),
    (b) its constrained extension (existing pairs kept, new pairs allowed: MFE under hard constraints),
    (c) for each helix touching the most recent region, the structure with that helix opened and re-folded,
    (d) the unconstrained MFE of the current molecule (global target).
- Transition rates between structures use an Arrhenius law over the findpath saddle (Flamm et al. 2001):
  k_ij = k0 * exp(-(E_saddle(i,j) - E_i) / RT), only between structures within `max_bp_distance`.
- Occupancies evolve by the master equation p(t+dt) = expm(K dt) p over the interval between molecule changes.
- States below `prune_threshold` are removed (mass renormalised; removed mass is reported).

Everything produced here is a *simulated kinetic ensemble*: a model prediction, not an observation. The absolute
time scale depends on k0, which is not identifiable from the available data (see model specification); results are
reported for a documented default and with k0 sensitivity analyses.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import RNA
from scipy.linalg import expm

from ..folding.structure_utils import pairs_from_db
from .timing import TranscriptionScenario, emergence_times, polymerase_arrival_times
from ..splicing.kinetics import SplicingScenario, sample_splicing_times

KCAL_R = 0.0019872


@dataclass
class KineticConfig:
    temperature: float = 37.0
    k0: float = 2e5  # s^-1, DrTransformer default attempt frequency (assumption; see spec)
    chunk_nt: int = 5  # molecule updates are applied in chunks of emerging nucleotides
    window_nt: int = 40  # "recent region": helices with a nucleotide in the last window_nt may be re-folded
    max_states: int = 24
    prune_threshold: float = 0.01
    max_bp_distance: int = 30
    findpath_width: int = 4
    post_transcription_s: float = 60.0  # relaxation simulated after release/last event
    max_span: int = 0  # 0 = unlimited base-pair span


@dataclass
class Snapshot:
    time_s: float
    length: int  # current molecule length
    original_positions: list[int]  # 1-based positions in the full pre-mRNA for each current nt
    states: list[tuple[str, float, float]]  # (structure, energy, occupancy)
    event: str
    pruned_mass: float = 0.0


@dataclass
class Trajectory:
    snapshots: list[Snapshot] = field(default_factory=list)
    splice_times: list[float] = field(default_factory=list)


class _Energy:
    """Caches ViennaRNA fold compounds / energies for the current molecule sequence."""

    def __init__(self, seq: str, cfg: KineticConfig):
        md = RNA.md()
        md.temperature = cfg.temperature
        if cfg.max_span:
            md.max_bp_span = cfg.max_span
        self.md = md
        self.seq = seq
        self.fc = RNA.fold_compound(seq, md)
        self.cfg = cfg
        self._e: dict[str, float] = {}
        self._s: dict[tuple[str, str], float] = {}

    def energy(self, s: str) -> float:
        if s not in self._e:
            self._e[s] = float(self.fc.eval_structure(s))
        return self._e[s]

    def saddle(self, a: str, b: str) -> float:
        key = (a, b) if a < b else (b, a)
        if key not in self._s:
            self._s[key] = self.fc.path_findpath_saddle(a, b, self.cfg.findpath_width) / 100.0
        return self._s[key]

    def constrained_mfe(self, constraint: str) -> str:
        fc = RNA.fold_compound(self.seq, self.md)
        fc.hc_add_from_db(constraint, RNA.CONSTRAINT_DB_DEFAULT | RNA.CONSTRAINT_DB_ENFORCE_BP)
        s, _ = fc.mfe()
        return s

    def mfe(self) -> str:
        return self.fc.mfe()[0]


def _helices(db: str) -> list[list[tuple[int, int]]]:
    """Group pairs into helices (stacked runs)."""
    pairs = sorted(pairs_from_db(db))
    pset = set(pairs)
    seen, out = set(), []
    for p in pairs:
        if p in seen:
            continue
        h = [p]
        seen.add(p)
        i, j = p
        while (i + 1, j - 1) in pset:
            i, j = i + 1, j - 1
            h.append((i, j))
            seen.add((i, j))
        out.append(h)
    return out


def _db_without(db: str, remove: set[tuple[int, int]]) -> str:
    s = list(db)
    for i, j in remove:
        s[i - 1] = s[j - 1] = "."
    return "".join(s)


def _as_constraint(db: str) -> str:
    """Existing pairs enforced; unpaired positions left unconstrained ('.')."""
    return db


def candidates(db: str, E: _Energy, cfg: KineticConfig, recent_from: int) -> set[str]:
    n = len(E.seq)
    out = {db}
    try:
        out.add(E.constrained_mfe(_as_constraint(db)))
    except Exception:  # infeasible constraint (should not happen for valid structures)
        pass
    for h in _helices(db):
        if any(i >= recent_from or j >= recent_from for i, j in h) or max(j for _, j in h) >= n - cfg.window_nt:
            opened = _db_without(db, set(h))
            try:
                out.add(E.constrained_mfe(opened))
            except Exception:
                pass
            out.add(opened)
    return out


def _propagate(states: list[str], p: np.ndarray, E: _Energy, cfg: KineticConfig, dt: float) -> np.ndarray:
    if dt <= 0 or len(states) < 2:
        return p
    RT = KCAL_R * (cfg.temperature + 273.15)
    en = np.array([E.energy(s) for s in states])
    m = len(states)
    K = np.zeros((m, m))
    for a in range(m):
        for b in range(a + 1, m):
            if RNA.bp_distance(states[a], states[b]) > cfg.max_bp_distance:
                continue
            sd = max(E.saddle(states[a], states[b]), en[a], en[b])
            K[b, a] = cfg.k0 * math.exp(-(sd - en[a]) / RT)
            K[a, b] = cfg.k0 * math.exp(-(sd - en[b]) / RT)
    K -= np.diag(K.sum(axis=0))
    # Stiff systems: scale-safe matrix exponential; clip tiny negatives from round-off.
    q = expm(K * dt) @ p
    q = np.clip(q, 0, None)
    return q / q.sum()


def _prune(states, p, cfg: KineticConfig):
    order = np.argsort(-p)
    keep = [i for i in order[: cfg.max_states] if p[i] >= cfg.prune_threshold] or [order[0]]
    lost = float(1 - p[keep].sum())
    q = p[keep] / p[keep].sum()
    return [states[i] for i in keep], q, lost


def _splice(states: list[str], positions: list[int], intron: tuple[int, int]):
    """Remove an intron from each structure: pairs involving intron nts are broken, exon-exon pairs are kept."""
    a, b = intron
    keep_idx = [k for k, pos in enumerate(positions) if not (a <= pos <= b)]
    remap = {old + 1: new + 1 for new, old in enumerate(keep_idx)}
    new_states = []
    for s in states:
        pairs = [(remap[i], remap[j]) for i, j in pairs_from_db(s) if i in remap and j in remap]
        t = ["."] * len(keep_idx)
        for i, j in pairs:
            t[i - 1], t[j - 1] = "(", ")"
        new_states.append("".join(t))
    return new_states, [positions[k] for k in keep_idx]


def simulate(seq: str, tsc: TranscriptionScenario, ssc: SplicingScenario | None, cfg: KineticConfig,
             draw: int = 0, seed: int = 1, n_draws_timing: int = 1) -> Trajectory:
    """Simulate one realisation (timing draw `draw`) of cotranscriptional folding with splicing."""
    n = len(seq)
    em = emergence_times(n, tsc, n_draws=max(n_draws_timing, draw + 1), seed=seed)[draw]
    arr = polymerase_arrival_times(n, tsc, n_draws=max(n_draws_timing, draw + 1), seed=seed)
    introns: list[tuple[int, int]] = []
    spl = []
    if ssc and ssc.introns:
        st = sample_splicing_times(ssc, arr, seed=seed)[draw]
        for it, t in zip(ssc.introns, st):
            introns.append((it.start, it.end))
            spl.append(t)
    # Events: emergence checkpoints every chunk_nt (and at the end), splicing events
    events: list[tuple[float, str, object]] = []
    first = min(n, max(cfg.chunk_nt, 8))
    for L in list(range(first, n, cfg.chunk_nt)) + [n]:
        events.append((float(em[L - 1]), "extend", L))
    for k, t in enumerate(spl):
        if math.isfinite(t):
            events.append((float(t), "splice", k))
    events.sort(key=lambda e: (e[0], 0 if e[1] == "extend" else 1))

    positions: list[int] = []  # original positions currently present
    emerged = 0
    spliced: set[int] = set()
    states: list[str] = []
    p = np.zeros(0)
    t_now = 0.0
    traj = Trajectory(splice_times=[float(x) for x in spl])
    E = None
    for t_ev, kind, arg in events:
        if E is not None and states:
            p = _propagate(states, p, E, cfg, t_ev - t_now)
        t_now = t_ev
        if kind == "extend":
            L = int(arg)
            new_pos = [q for q in range(emerged + 1, L + 1) if not any(a <= q <= b for k, (a, b) in enumerate(introns) if k in spliced)]
            pad = len(new_pos)
            positions = positions + new_pos
            emerged = L
            states = [s + "." * pad for s in states] if states else ["." * len(positions)]
            if not len(p):
                p = np.array([1.0])
            recent_from = len(positions) - pad - cfg.window_nt
            label = f"length {L}"
        else:
            k = int(arg)
            a, b = introns[k]
            if b > emerged:  # cannot splice before 3'SS emerged (licensing ensures this; guard anyway)
                continue
            states, positions = _splice(states, positions, (a, b))
            spliced.add(k)
            recent_from = 0
            label = f"splice intron {k + 1} ({a}-{b})"
        cur_seq = "".join(seq[q - 1] for q in positions)
        E = _Energy(cur_seq, cfg)
        # merge duplicates
        agg: dict[str, float] = {}
        for s, w in zip(states, p):
            agg[s] = agg.get(s, 0.0) + float(w)
        cand = set(agg)
        for s in list(agg):
            cand |= candidates(s, E, cfg, max(1, recent_from))
        cand.add(E.mfe())
        states = list(cand)
        p = np.array([agg.get(s, 0.0) for s in states])
        # brief equilibration among candidates (new states start empty; mass flows by the rates)
        p = _propagate(states, p, E, cfg, 0.0)
        states, p, lost = _prune(states, p, cfg) if len(states) > 1 else (states, p, 0.0)
        # keep candidate set alive for the next interval: re-add zero-occupancy candidates (bounded)
        cands_extra = [s for s in cand if s not in states][: max(0, cfg.max_states - len(states))]
        states = states + cands_extra
        p = np.concatenate([p, np.zeros(len(cands_extra))])
        traj.snapshots.append(Snapshot(t_now, len(positions), list(positions),
                                       [(s, E.energy(s), float(w)) for s, w in zip(states, p) if w > 0], label, lost))
    # post-transcriptional relaxation (and any remaining splicing beyond the simulated window is not applied)
    if E is not None and cfg.post_transcription_s > 0:
        p = _propagate(states, p, E, cfg, cfg.post_transcription_s)
        states, p, lost = _prune(states, p, cfg)
        t_now += cfg.post_transcription_s
        traj.snapshots.append(Snapshot(t_now, len(positions), list(positions),
                                       [(s, E.energy(s), float(w)) for s, w in zip(states, p)],
                                       f"after {cfg.post_transcription_s:g} s relaxation", lost))
    return traj


def _refresh(states: list[str], p: np.ndarray, E: _Energy, cfg: KineticConfig, recent_from: int):
    """Merge duplicates, add candidates for the new molecule, prune; returns (states, p, pruned_mass)."""
    agg: dict[str, float] = {}
    for s, w in zip(states, p):
        agg[s] = agg.get(s, 0.0) + float(w)
    cand = set(agg)
    for s in list(agg):
        cand |= candidates(s, E, cfg, max(1, recent_from))
    cand.add(E.mfe())
    occupied = [s for s in agg if agg[s] > 0]
    extra = sorted((s for s in cand if s not in agg), key=E.energy)[: max(0, cfg.max_states - len(occupied))]
    states = occupied + extra
    p = np.array([agg.get(s, 0.0) for s in states])
    lost = 0.0
    if len(occupied) > cfg.max_states:
        keep = np.argsort(-p)[: cfg.max_states]
        lost = float(1 - p[keep].sum())
        states = [states[i] for i in keep]
        p = p[keep] / p[keep].sum()
    return states, p, lost


def grow(seq: str, times: np.ndarray, cfg: KineticConfig, on_length, start_len: int = 8) -> float:
    """Cotranscriptional growth without splicing, nucleotide by nucleotide.

    times[m-1] = time (s) at which the foldable molecule reaches length m. After each extension the callback
    `on_length(m, states, p, E)` is invoked (states over seq[:m]). Returns total pruned mass.
    Between extensions the occupied states and their candidates evolve by the master equation; states falling
    below cfg.prune_threshold are dropped at the next refresh.
    """
    n = len(seq)
    states, p, E, t_now, lost_total = [], np.zeros(0), None, 0.0, 0.0
    for m in range(min(start_len, n), n + 1):
        t = float(times[m - 1])
        if E is not None and len(states) > 1:
            p = _propagate(states, p, E, cfg, t - t_now)
            mask = p >= cfg.prune_threshold
            lost_total += float(p[~mask].sum())
            states = [s for s, k in zip(states, mask) if k]
            p = p[mask] / p[mask].sum()
        t_now = t
        add = m - (len(states[0]) if states else 0)
        states = [s + "." * add for s in states] if states else ["." * m]
        if not len(p):
            p = np.array([1.0])
        E = _Energy(seq[:m], cfg)
        states, p, lost = _refresh(states, p, E, cfg, m - add - cfg.window_nt)
        lost_total += lost
        on_length(m, states, p, E)
    return lost_total


def unpaired_after_dwell(states: list[str], p: np.ndarray, E: _Energy, cfg: KineticConfig, dwell_s: float) -> np.ndarray:
    """Per-position unpaired probability of the population after relaxing for dwell_s at fixed length."""
    q = _propagate(states, p, E, cfg, dwell_s) if dwell_s > 0 else p
    acc = np.zeros(len(states[0]))
    for s, w in zip(states, q):
        acc += w * np.array([c == "." for c in s], dtype=float)
    return acc


def core_helices(db: str, min_helix: int = 3) -> str:
    """Dot-bracket keeping only helices with >= min_helix stacked pairs (the slow, barrier-dominated part)."""
    keep: set[tuple[int, int]] = set()
    for h in _helices(db):
        if len(h) >= min_helix:
            keep |= set(h)
    s = ["."] * len(db)
    for i, j in keep:
        s[i - 1], s[j - 1] = "(", ")"
    return "".join(s)


def unpaired_macrostate(states: list[str], p: np.ndarray, E: _Energy, cfg: KineticConfig, dwell_s: float,
                        min_helix: int = 3, cache: dict | None = None) -> np.ndarray:
    """H1 hybrid: kinetic occupancies over macrostates defined by their core helices; within each macrostate the
    remaining nucleotides are at local equilibrium (partition function with the core helices enforced).

    Rationale: helix opening dominates barriers (slow), while loop/short-helix rearrangements are fast; this is a
    separation-of-time-scales approximation (cf. macrostate/basin treatments in BarMap/Treekin). Model prediction.
    """
    q = _propagate(states, p, E, cfg, dwell_s) if dwell_s > 0 else p
    cache = {} if cache is None else cache
    mix: dict[str, float] = {}
    for s, w in zip(states, q):
        if w <= 0:
            continue
        c = core_helices(s, min_helix)
        mix[c] = mix.get(c, 0.0) + float(w)
    out = np.zeros(len(E.seq))
    for c, w in mix.items():
        key = (E.seq, c)
        if key not in cache:
            fc = RNA.fold_compound(E.seq, E.md)
            if "(" in c:
                fc.hc_add_from_db(c, RNA.CONSTRAINT_DB_DEFAULT | RNA.CONSTRAINT_DB_ENFORCE_BP)
            _, mfe = fc.mfe()
            fc.exp_params_rescale(mfe)
            fc.pf()
            bpp = fc.bpp()
            n = len(E.seq)
            paired = np.zeros(n)
            for i in range(1, n + 1):
                row = bpp[i]
                for j in range(i + 1, n + 1):
                    if row[j] > 0:
                        paired[i - 1] += row[j]
                        paired[j - 1] += row[j]
            cache[key] = 1 - np.clip(paired, 0, 1)
        out += w * cache[key]
    return out / sum(mix.values())


def paired_probability(snap: Snapshot, n_full: int) -> np.ndarray:
    """Per original-position paired probability (NaN where the nt is absent: not yet made or spliced out)."""
    out = np.full(n_full, np.nan)
    present = np.array(snap.original_positions) - 1
    acc = np.zeros(len(present))
    for s, _e, w in snap.states:
        acc += w * np.array([c != "." for c in s], dtype=float)
    out[present] = acc
    return out
