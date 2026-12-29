"""Thermodynamic (equilibrium) folding via ViennaRNA.

Everything returned here is a *model prediction* under the Turner 2004 nearest-neighbour energy model
(ViennaRNA defaults) at the requested temperature. It is not an experimental observation.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import RNA

from .structure_utils import mountain_ensemble, mountain_structure

KT_PER_KCAL = 0.0019872  # kcal/(mol K)


@dataclass
class ThermoConfig:
    temperature: float = 37.0
    dangles: int = 2
    noLP: bool = False
    bpp_cutoff: float = 1e-3
    # SHAPE pseudo-energy (Deigan et al. 2009); slope m and intercept b in kcal/mol
    shape_slope: float = 1.8
    shape_intercept: float = -0.6

    def model_details(self) -> RNA.md:
        md = RNA.md()
        md.temperature = self.temperature
        md.dangles = self.dangles
        md.noLP = int(self.noLP)
        md.uniq_ML = 1  # required for stochastic backtracking
        return md


def kT(temperature: float) -> float:
    return KT_PER_KCAL * (temperature + 273.15)


def make_fold_compound(seq: str, cfg: ThermoConfig, reactivities=None, hard_unpaired=None):
    fc = RNA.fold_compound(seq, cfg.model_details())
    if reactivities is not None:
        # ViennaRNA expects a 1-based list with index 0 ignored; missing data = -999
        vals = [-999.0] + [(-999.0 if r is None else float(r)) for r in reactivities]
        fc.sc_add_SHAPE_deigan(vals, cfg.shape_slope, cfg.shape_intercept)
    if hard_unpaired:
        for i in hard_unpaired:
            fc.hc_add_up(int(i))
    return fc


def fold_equilibrium(seq: str, cfg: ThermoConfig | None = None, reactivities=None, hard_unpaired=None) -> dict:
    """MFE, partition function, pair probabilities, MEA, centroid and per-nucleotide summaries."""
    cfg = cfg or ThermoConfig()
    n = len(seq)
    fc = make_fold_compound(seq, cfg, reactivities, hard_unpaired)
    mfe_struct, mfe = fc.mfe()
    fc.exp_params_rescale(mfe)
    pf_struct, G = fc.pf()  # pf_struct: RNAfold -p coarse pairing notation
    raw = fc.bpp()
    bpp: list[tuple[int, int, float]] = []
    P = np.zeros((n + 1, n + 1))
    for i in range(1, n + 1):
        row = raw[i]
        for j in range(i + 1, n + 1):
            p = row[j]
            if p > 0:
                P[i, j] = P[j, i] = p
                if p >= cfg.bpp_cutoff:
                    bpp.append((i, j, float(p)))
    paired = P[1:, 1:].sum(axis=1)
    paired = np.clip(paired, 0.0, 1.0)
    unpaired = 1.0 - paired
    with np.errstate(divide="ignore", invalid="ignore"):
        ent_pairs = -np.nansum(np.where(P[1:, 1:] > 0, P[1:, 1:] * np.log2(P[1:, 1:]), 0.0), axis=1)
        ent_up = -np.where(unpaired > 0, unpaired * np.log2(unpaired), 0.0)
    entropy = ent_pairs + ent_up
    mea_struct, _mea_score = fc.MEA()
    centroid_struct, centroid_dist = fc.centroid()
    mfe_prob = fc.pr_structure(mfe_struct)
    ens_div = fc.mean_bp_distance()
    return {
        "fold_compound": fc,
        "n": n,
        "mfe": {"structure": mfe_struct, "energy": round(mfe, 2), "probability": float(mfe_prob)},
        "ensemble": {
            "free_energy": round(G, 2),
            "mean_bp_distance": round(float(ens_div), 3),
            "pf_notation": pf_struct,
            "mfe_probability": float(mfe_prob),
        },
        "mea": {"structure": mea_struct, "energy": round(fc.eval_structure(mea_struct), 2),
                "probability": float(fc.pr_structure(mea_struct))},
        "centroid": {"structure": centroid_struct, "energy": round(fc.eval_structure(centroid_struct), 2),
                     "mean_distance_to_ensemble": round(float(centroid_dist), 3)},
        "bpp": bpp,
        "per_nucleotide": {
            "paired_probability": [round(float(x), 5) for x in paired],
            "unpaired_probability": [round(float(x), 5) for x in unpaired],
            "positional_entropy_bits": [round(float(x), 5) for x in entropy],
        },
        "mountain": {
            "mfe": mountain_structure(mfe_struct),
            "ensemble_expected": mountain_ensemble(n, bpp),
            "mea": mountain_structure(mea_struct),
        },
        "P": P,
    }


def sample_structures(fc, n_samples: int, seed: int) -> list[str]:
    """Equilibrium stochastic backtracking (Ding & Lawrence 2003) with a fixed RNG seed."""
    from .rng import RNG_LOCK
    with RNG_LOCK:
        RNA.init_rand(int(seed))
        s = fc.pbacktrack(int(n_samples))
        out = list(s) if not isinstance(s, str) else [s]
        # ViennaRNA can occasionally fail a backtrack for long sequences (numerical scaling; ISS-002) and return fewer
        # samples. Top up with further seeded draws so callers always get n_samples (bounded retries).
        for _ in range(5):
            if len(out) >= n_samples:
                break
            extra = fc.pbacktrack(int(n_samples - len(out)))
            out += list(extra) if not isinstance(extra, str) else [extra]
    return out[:n_samples]


def boltzmann_probability(energy: float, ensemble_G: float, temperature: float) -> float:
    return math.exp(-(energy - ensemble_G) / kT(temperature))


def evaluate_energy(seq: str, structure: str, cfg: ThermoConfig | None = None) -> float:
    cfg = cfg or ThermoConfig()
    return float(RNA.fold_compound(seq, cfg.model_details()).eval_structure(structure))


def layout_coordinates(structure: str) -> list[list[float]]:
    """2D layout (naview, falling back to simple) for display; units arbitrary."""
    try:
        coords = RNA.naview_xy_coordinates(structure)
    except Exception:  # pragma: no cover - fall back on layout failure
        coords = RNA.simple_xy_coordinates(structure)
    pts = [[float(c.X), float(c.Y)] for c in coords][: len(structure)]
    if any(math.isnan(x) or math.isnan(y) for x, y in pts):
        pts = [[float(c.X), float(c.Y)] for c in RNA.simple_xy_coordinates(structure)][: len(structure)]
    return [[round(x, 2), round(y, 2)] for x, y in pts]
