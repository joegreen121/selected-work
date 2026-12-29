"""Nucleotide emergence times for a nascent transcript, with uncertainty.

Model (see reports/literature/kinetic_measurements_review.md, Agent 02):
- Pol II elongation rate per realisation r ~ truncated lognormal(median, sigma_ln) on [lo, hi] kb/min. This is
  *between-gene / between-method* uncertainty: in vivo rates are measured per gene, not per nucleotide.
  A user-supplied measured rate replaces the prior (with its own uncertainty if given).
- Optional regional multipliers (e.g., slower in exons) and explicit long pauses with exponential dwell times.
  Short pauses are absorbed in the mean rate (they are part of what DRB/4sU wave assays measure).
- Exit-channel offset L: nucleotide i becomes available for folding when Pol II reaches i + L. The last L nt are
  released at termination after a 3'-end dwell.

All outputs are model-derived ("inferred" when based on a user-measured rate, "prior" when based on literature
defaults). They are never experimental observations of emergence time.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Pause:
    position: int  # 1-based template position where Pol II dwells (RNA 3' end at this position)
    mean_dwell_s: float
    label: str = "pause"


@dataclass
class TranscriptionScenario:
    rate_median_kb_min: float = 2.5
    rate_sigma_ln: float = 0.44
    rate_bounds_kb_min: tuple[float, float] = (0.3, 6.0)
    rate_source: str = "prior"  # prior | measured
    exit_offset_nt: int = 15
    pauses: list[Pause] = field(default_factory=list)
    regional_multipliers: list[tuple[int, int, float]] = field(default_factory=list)  # (start, end, factor)
    global_multiplier: float = 1.0  # e.g. slow Pol II mutant scenario
    termination_dwell_s: float = 90.0
    label: str = "default"

    def describe(self) -> dict:
        return {
            "label": self.label,
            "rate_kb_per_min": {"median": self.rate_median_kb_min, "sigma_ln": self.rate_sigma_ln,
                                "bounds": list(self.rate_bounds_kb_min), "source": self.rate_source},
            "global_multiplier": self.global_multiplier,
            "exit_channel_offset_nt": self.exit_offset_nt,
            "pauses": [{"position": p.position, "mean_dwell_s": p.mean_dwell_s, "label": p.label} for p in self.pauses],
            "regional_multipliers": [list(r) for r in self.regional_multipliers],
            "termination_dwell_s": self.termination_dwell_s,
        }


def sample_rates(sc: TranscriptionScenario, n_draws: int, rng: np.random.Generator) -> np.ndarray:
    """Gene-level elongation rates in nt/s (truncated lognormal by rejection; deterministic if sigma=0)."""
    lo, hi = sc.rate_bounds_kb_min
    if sc.rate_source.startswith(("measured", "user-specified")):
        # user/measured rates are never truncated to the literature prior's bounds (AUD-004 C1); the bounds only
        # scale with the supplied median so the uncertainty band stays centred on it
        lo, hi = sc.rate_median_kb_min / 20, sc.rate_median_kb_min * 20
    if sc.rate_sigma_ln <= 0:
        r = np.full(n_draws, sc.rate_median_kb_min)
    else:
        out: list = []
        for _ in range(200):  # bounded rejection sampling
            if len(out) >= n_draws:
                break
            x = rng.lognormal(np.log(sc.rate_median_kb_min), sc.rate_sigma_ln, size=2 * n_draws)
            out.extend(x[(x >= lo) & (x <= hi)].tolist())
        if len(out) < n_draws:
            raise ValueError(f"cannot sample elongation rates: median {sc.rate_median_kb_min} kb/min outside "
                             f"bounds {lo}-{hi}")
        r = np.array(out[:n_draws])
    return r * sc.global_multiplier * 1000.0 / 60.0


def polymerase_arrival_times(n_template: int, sc: TranscriptionScenario, n_draws: int = 200,
                             seed: int = 1) -> np.ndarray:
    """Time (s) at which Pol II's RNA 3' end reaches template position p = 1..n_template, shape (draws, n)."""
    rng = np.random.default_rng(seed)
    rates = sample_rates(sc, n_draws, rng)  # nt/s
    per_nt = np.ones(n_template)
    for a, b, f in sc.regional_multipliers:
        per_nt[a - 1:b] *= f
    step = 1.0 / (rates[:, None] * per_nt[None, :])  # seconds per nt
    dwell = np.zeros((n_draws, n_template))
    for p in sc.pauses:
        if 1 <= p.position <= n_template:
            dwell[:, p.position - 1] += rng.exponential(p.mean_dwell_s, size=n_draws)
    return np.cumsum(step + dwell, axis=1)


def emergence_times(n: int, sc: TranscriptionScenario, n_draws: int = 200, seed: int = 1) -> np.ndarray:
    """Time (s) at which RNA nucleotide i (1..n) leaves the exit channel and can pair; shape (draws, n)."""
    arr = polymerase_arrival_times(n, sc, n_draws, seed)
    L = sc.exit_offset_nt
    out = np.empty_like(arr)
    if n > L:
        out[:, : n - L] = arr[:, L:]
    rng = np.random.default_rng(seed + 7919)
    release = arr[:, -1] + (rng.exponential(sc.termination_dwell_s, size=arr.shape[0])
                            if sc.termination_dwell_s > 0 else 0.0)
    out[:, max(0, n - L):] = release[:, None]
    return out


def summarize_times(t: np.ndarray, q=(0.05, 0.5, 0.95)) -> dict:
    qs = np.quantile(t, q, axis=0)
    return {f"q{int(100 * x):02d}": np.round(v, 3).tolist() for x, v in zip(q, qs)}
