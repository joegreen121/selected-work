"""Kinetic scenario mode: simulated cotranscriptional folding with optional splicing, for exploration.

Validation status (must be shown wherever results are displayed): on the cotranscriptional probing benchmark
(E-004, reports/validation/E-004_cotrans_benchmark_v2_results.md) no kinetic predictor, including this engine and
DrTransformer, outperformed equilibrium folding of the emerged transcript. Trajectories are SIMULATED.
"""
from __future__ import annotations

import datetime as _dt
import platform
import uuid
from dataclasses import asdict, dataclass, field

import numpy as np
import RNA

from .. import __version__
from ..folding.thermo import fold_equilibrium, layout_coordinates
from ..kinetics.cotrans import KineticConfig, paired_probability, simulate
from ..kinetics.timing import Pause, TranscriptionScenario, emergence_times, summarize_times
from ..splicing.kinetics import IntronKinetics, SplicingScenario

MODEL_VERSION = "kinetic-scenario-0.2"
MAX_KINETIC_LENGTH = 400
VALIDATION_NOTE = ("Exploratory simulation. On a pre-registered benchmark of nascent-RNA SHAPE data (E-004), "
                   "kinetic predictors (this engine, DrTransformer) did not outperform equilibrium folding. "
                   "Use for scenario comparison, not as a more accurate structure prediction.")


@dataclass
class KineticRequest:
    sequence: str
    name: str = "input"
    introns: list[tuple[int, int]] = field(default_factory=list)
    intron_half_lives_min: list[float | None] = field(default_factory=list)
    intron_retention: list[float] = field(default_factory=list)
    rate_kb_min: float | None = None  # measured gene rate; None -> literature prior
    rate_sigma_ln: float | None = None
    rate_multiplier: float = 1.0
    pauses: list[tuple[int, float]] = field(default_factory=list)
    exit_offset_nt: int = 15
    min_splice_distance_nt: int = 26
    n_draws: int = 3
    seed: int = 1
    post_transcription_s: float = 60.0
    label: str = "scenario"
    kinetics_source: str | None = None  # citation/accession if the supplied kinetic values are measured
    warnings: list[str] = field(default_factory=list)


def scenarios(req: KineticRequest) -> tuple[TranscriptionScenario, SplicingScenario | None]:
    measured = req.rate_kb_min is not None
    tsc = TranscriptionScenario(
        rate_median_kb_min=req.rate_kb_min if measured else 2.5,
        rate_sigma_ln=(req.rate_sigma_ln if req.rate_sigma_ln is not None else (0.1 if measured else 0.44)),
        rate_source=((f"measured (source: {req.kinetics_source})" if req.kinetics_source else
                      "user-specified (provenance not verified)") if measured else "literature prior (Agent 02 review)"),
        exit_offset_nt=req.exit_offset_nt, global_multiplier=req.rate_multiplier,
        pauses=[Pause(p, d, "user pause") for p, d in req.pauses], label=req.label)
    ssc = None
    if req.introns:
        its = []
        for k, (a, b) in enumerate(req.introns):
            th = req.intron_half_lives_min[k] if k < len(req.intron_half_lives_min) else None
            rp = req.intron_retention[k] if k < len(req.intron_retention) else 0.0
            its.append(IntronKinetics(a, b, t_half_min=th, retention_probability=rp,
                                      source=(f"measured (source: {req.kinetics_source})" if req.kinetics_source
                                              else "user-specified (provenance not verified)") if th is not None else "prior"))
        ssc = SplicingScenario(introns=its, min_distance_nt=req.min_splice_distance_nt, label=req.label)
    return tsc, ssc


def _nan_list(a: np.ndarray) -> list:
    return [None if not np.isfinite(x) else round(float(x), 4) for x in a]


def mature_sequence(seq: str, introns) -> str:
    keep = np.ones(len(seq), bool)
    for a, b in introns:
        keep[a - 1:b] = False
    return "".join(c for c, k in zip(seq, keep) if k)


def predict_kinetic(req: KineticRequest) -> dict:
    n = len(req.sequence)
    if n > MAX_KINETIC_LENGTH:
        raise ValueError(f"kinetic scenario mode is limited to {MAX_KINETIC_LENGTH} nt (got {n})")
    tsc, ssc = scenarios(req)
    cfg = KineticConfig(post_transcription_s=req.post_transcription_s)
    draws = []
    finals = []
    for d in range(req.n_draws):
        tr = simulate(req.sequence, tsc, ssc, cfg, draw=d, seed=req.seed, n_draws_timing=req.n_draws)
        snaps = []
        for s in tr.snapshots:
            top = sorted(s.states, key=lambda x: -x[2])[:5]
            pp = paired_probability(s, n)
            snaps.append({
                "time_s": round(s.time_s, 3), "length": s.length, "event": s.event,
                "pruned_mass": round(s.pruned_mass, 4),
                "original_positions": s.original_positions,
                "paired_probability": _nan_list(pp),
                "top_states": [{"structure": st, "energy": round(e, 2), "occupancy": round(w, 4)} for st, e, w in top],
                "top_layout": layout_coordinates(top[0][0]) if top else [],
            })
        finals.append(paired_probability(tr.snapshots[-1], n))
        draws.append({"draw": d, "splice_times_s": [None if not np.isfinite(t) else round(t, 2) for t in tr.splice_times],
                      "snapshots": snaps})
    F = np.vstack(finals)
    present = np.isfinite(F).mean(axis=0)
    cnt = np.isfinite(F).sum(axis=0)
    mean_final = np.where(cnt > 0, np.where(np.isfinite(F), F, 0.0).sum(axis=0) / np.maximum(cnt, 1), np.nan)
    em = emergence_times(n, tsc, n_draws=max(50, req.n_draws), seed=req.seed)
    eq_pre = fold_equilibrium(req.sequence)
    comp = {"pre_mRNA_equilibrium_paired_probability": eq_pre["per_nucleotide"]["paired_probability"],
            "pre_mRNA_mfe": eq_pre["mfe"]}
    if req.introns:
        mat = mature_sequence(req.sequence, req.introns)
        eq_mat = fold_equilibrium(mat)
        comp.update({"mature_sequence": mat, "mature_equilibrium_paired_probability":
                     eq_mat["per_nucleotide"]["paired_probability"], "mature_mfe": eq_mat["mfe"]})
    warnings = list(req.warnings)
    if tsc.rate_source.startswith("literature"):
        warnings.append("No measured elongation rate supplied: emergence times use a literature prior "
                        "(median 2.5 kb/min, sigma_ln 0.44).")
    if ssc and any(i.t_half_min is None for i in ssc.introns):
        warnings.append("Splicing half-lives imputed from prior (median 5 min) for introns without measurements.")
    warnings.append("Absolute time scale depends on the attempt frequency k0 (2e5 /s), which is not identifiable "
                    "from available data.")
    return {
        "schema": "rnakf.kinetic/1",
        "run": {"run_id": uuid.uuid4().hex[:12],
                "timestamp_utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
                "model_version": MODEL_VERSION,
                "software": {"rnakf": __version__, "ViennaRNA": RNA.__version__, "python": platform.python_version()},
                "config": {**asdict(cfg), "n_draws": req.n_draws, "seed": req.seed},
                "kinetic_assumptions": {"transcription": tsc.describe(),
                                        "splicing": ssc.describe() if ssc else None},
                "warnings": warnings},
        "input": {"name": req.name, "sequence": req.sequence, "length": n, "introns": [list(x) for x in req.introns]},
        "evidence_class": "SIMULATED kinetic trajectory (model prediction; not an observed trajectory)",
        "ensemble_type": "kinetic (coarse-grained master equation over sampled structure states)",
        "validation_note": VALIDATION_NOTE,
        "emergence_time_s": summarize_times(em),
        "draws": draws,
        "final_mean_paired_probability": _nan_list(mean_final),
        "final_presence_fraction": [round(float(x), 3) for x in present],
        "equilibrium_comparison": comp,
    }
