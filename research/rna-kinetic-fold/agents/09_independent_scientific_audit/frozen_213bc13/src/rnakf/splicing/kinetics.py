"""Intron splicing as a stochastic, time-dependent state change.

Default model (Agent 03, reports/literature/splicing_kinetics_review.md):
- Splicing of intron k cannot occur until Pol II is `min_distance_nt` past its 3'SS (default 26 nt, the yeast in-cell
  estimate; sensitivity values 150 and 300 nt for mammalian estimates).
- After that, a first-order hazard k = ln2 / t_half. t_half is a user-supplied *acceptor-based* measurement when
  available, otherwise drawn from a log-normal prior (median 5 min, sigma_ln 1.15 ~ two orders of magnitude over
  +/-2 sigma) and flagged as imputed.
- Optional probability that the intron is retained/detained (never spliced within the simulated window).
- Introns are independent (known simplification; see Agent 03 Q6).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


@dataclass
class IntronKinetics:
    start: int  # 1-based first intron nucleotide (5'SS G)
    end: int  # 1-based last intron nucleotide (3'SS G)
    t_half_min: float | None = None  # measured acceptor half-life (minutes); None -> prior
    t_half_sigma_ln: float | None = None  # measurement uncertainty on log scale, if known
    retention_probability: float = 0.0
    source: str = "prior"


@dataclass
class SplicingScenario:
    introns: list[IntronKinetics] = field(default_factory=list)
    min_distance_nt: int = 26
    prior_median_min: float = 5.0
    prior_sigma_ln: float = 1.15
    rate_multiplier: float = 1.0  # scenario knob (e.g. splicing-factor knockdown)
    label: str = "default"

    def describe(self) -> dict:
        return {
            "label": self.label, "min_distance_past_3ss_nt": self.min_distance_nt,
            "prior_t_half_min": {"median": self.prior_median_min, "sigma_ln": self.prior_sigma_ln},
            "rate_multiplier": self.rate_multiplier,
            "introns": [{"start": i.start, "end": i.end, "t_half_min": i.t_half_min,
                         "t_half_status": "measured (user supplied)" if i.t_half_min is not None else "imputed from prior",
                         "retention_probability": i.retention_probability, "source": i.source}
                        for i in self.introns],
        }


def sample_splicing_times(sc: SplicingScenario, pol_arrival: np.ndarray, seed: int = 1) -> np.ndarray:
    """Splicing completion times (s) per draw and intron, shape (draws, n_introns); inf = not spliced.

    pol_arrival: (draws, n_template) Pol II arrival times from kinetics.timing.polymerase_arrival_times.
    If the licensing position lies beyond the transcribed template, licensing happens at the last position.
    """
    rng = np.random.default_rng(seed + 104729)
    D, n = pol_arrival.shape
    out = np.full((D, len(sc.introns)), np.inf)
    for k, it in enumerate(sc.introns):
        pos = min(n, it.end + sc.min_distance_nt)
        t0 = pol_arrival[:, pos - 1]
        if it.t_half_min is not None:
            s = it.t_half_sigma_ln or 0.0
            th = it.t_half_min * (np.exp(rng.normal(0, s, D)) if s > 0 else np.ones(D))
        else:
            th = rng.lognormal(math.log(sc.prior_median_min), sc.prior_sigma_ln, D)
        rate = math.log(2) / (th * 60.0) * sc.rate_multiplier
        t = t0 + rng.exponential(1.0 / rate)
        retained = rng.random(D) < it.retention_probability
        t[retained] = np.inf
        out[:, k] = t
    return out


def spliced_fraction_curve(times: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Fraction of realisations in which each intron is spliced by time t, shape (len(grid), n_introns)."""
    return (times[None, :, :] <= grid[:, None, None]).mean(axis=1)
