"""End-to-end prediction: validated input -> model -> JSON-serialisable result with full run metadata."""
from __future__ import annotations

import datetime as _dt
import platform
import uuid
from collections import Counter
from dataclasses import asdict, dataclass, field

import RNA

from .. import __version__
from ..ensembles.calibration import LABEL as CAL_LABEL, calibrate_paired
from ..ensembles.clustering import cluster_samples
from ..folding.pseudoknot import DEFAULT_MIN_LEN, PKISS, pk_ensemble
from ..folding.structure_utils import bp_distance, mountain_structure
from ..folding.thermo import ThermoConfig, fold_equilibrium, layout_coordinates, sample_structures

MODEL_VERSION = "thermo-baseline-0.2"


@dataclass
class PredictionRequest:
    sequence: str
    name: str = "input"
    mode: str = "baseline"  # baseline | constrained (kinetic modes added in rnakf.kinetics)
    temperature: float = 37.0
    n_samples: int = 1000
    seed: int = 1
    max_clusters: int = 6
    reactivities: list | None = None
    reactivity_source: str | None = None  # free-text provenance of probing data
    polymerase_footprint_nt: int = 0  # 3'-most nt hidden in RNA polymerase (forced unpaired); nascent-RNA option
    loop_loop: bool = False  # approximate two-level kissing-loop / pseudoknot scoring (rnakf.folding.pseudoknot)
    exons: list[tuple[int, int]] = field(default_factory=list)
    introns: list[tuple[int, int]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _splice_site_windows(introns, n):
    """Windows conventionally spanning the 5'SS (exon -3..intron +6) and 3'SS (intron -20..exon +1)."""
    sites = []
    for k, (a, b) in enumerate(introns, 1):
        sites.append({"intron": k, "site": "5'SS", "position": a, "window": [max(1, a - 3), min(n, a + 5)]})
        sites.append({"intron": k, "site": "3'SS", "position": b, "window": [max(1, b - 19), min(n, b + 1)]})
    return sites


def predict(req: PredictionRequest) -> dict:
    if req.mode not in {"baseline", "constrained"}:
        raise ValueError(f"unknown mode {req.mode!r}")
    if req.mode == "constrained" and req.reactivities is None:
        raise ValueError("constrained mode requires probing reactivities")
    cfg = ThermoConfig(temperature=req.temperature)
    reac = req.reactivities if req.mode == "constrained" else None
    n_seq = len(req.sequence)
    hidden = list(range(max(1, n_seq - req.polymerase_footprint_nt + 1), n_seq + 1)) if req.polymerase_footprint_nt else None
    eq = fold_equilibrium(req.sequence, cfg, reac, hard_unpaired=hidden)
    fc = eq.pop("fold_compound")
    eq.pop("P")
    samples = sample_structures(fc, req.n_samples, req.seed)
    clusters = cluster_samples(samples, max_clusters=req.max_clusters)
    G = eq["ensemble"]["free_energy"]
    mfe = eq["mfe"]["structure"]

    def describe(struct):
        e = float(fc.eval_structure(struct))
        return {"structure": struct, "energy": round(e, 2),
                "boltzmann_probability": float(fc.pr_structure(struct)),
                "bp_distance_to_mfe": bp_distance(struct, mfe),
                "mountain": mountain_structure(struct)}

    alt = []
    for c in clusters:
        d = describe(c.centroid)
        d.update({"rank": c.rank, "cluster_size": c.size, "cluster_fraction": round(c.fraction, 4),
                  "cluster_fraction_ci95": [round(x, 4) for x in c.ci95],
                  "mean_within_cluster_bp_distance": c.mean_within_distance,
                  "representative": c.representative, "representative_count": c.representative_count,
                  "layout": layout_coordinates(c.centroid)})
        alt.append(d)
    counts = Counter(samples)
    top = []
    for s, k in counts.most_common(10):
        d = describe(s)
        d["sample_count"] = k
        top.append(d)
    top.sort(key=lambda d: -d["boltzmann_probability"])

    pn = eq["per_nucleotide"]
    loop_loop = None
    if req.loop_loop and eq["n"] <= 1000:
        pk = pk_ensemble(req.sequence, min(req.n_samples, 500), seed=req.seed, hard_unpaired=hidden,
                         temperature=req.temperature)
        loop_loop = {
            "method": "approximate two-level model: nested Boltzmann samples re-weighted by at most one crossing helix "
                      f"(>= {DEFAULT_MIN_LEN} bp) scored with pKiss penalties (H-type {PKISS['H']}, kissing {PKISS['K']} "
                      "kcal/mol + 0.1/unpaired); not a full pseudoknot partition function",
            "p_any_crossing_helix": round(pk["p_any_crossing_helix"], 4),
            "top_crossing_helices": [{**h, "probability": round(h["probability"], 4),
                                      "pairs": [[h["i"] + k, h["j"] - k] for k in range(h["length"])]}
                                     for h in pk["top_crossing_helices"]],
            "unpaired_probability_with_loop_loop": [round(x, 5) for x in pk["unpaired_probability"]],
            "evidence": "model prediction (approximate loop-loop energy model)",
            "interpretation": "relative score under an approximate, permissive model (random sequences often score "
                              "high); not a calibrated probability",
        }
    cal = calibrate_paired(pn["paired_probability"])
    if cal is not None:
        pn["paired_probability_calibrated_bpRNA"] = cal
    sites = _splice_site_windows(req.introns, eq["n"])
    for s in sites:
        a, b = s["window"]
        vals = pn["unpaired_probability"][a - 1:b]
        s["mean_unpaired_probability"] = round(sum(vals) / len(vals), 4)

    warnings = list(req.warnings)
    for a, b in req.introns:
        if req.sequence[a - 1:a + 1] != "GU" or req.sequence[b - 2:b] != "AG":
            warnings.append(f"Intron {a}-{b} does not follow the GU...AG consensus "
                            f"({req.sequence[a - 1:a + 1]}...{req.sequence[b - 2:b]}); check the annotation.")
    if req.polymerase_footprint_nt:
        warnings.append(f"Nascent-RNA option: the 3'-most {req.polymerase_footprint_nt} nt are treated as inside RNA "
                        "polymerase (forced unpaired). E-004/AUD-002 support a footprint of ~14-18 nt for E. coli RNAP "
                        "on TECprobe data; for Pol II ~15 nt is a literature estimate (Agent 02).")
    if eq["ensemble"]["mfe_probability"] < 0.01:
        warnings.append("MFE structure carries <1% of the equilibrium ensemble; inspect alternatives and "
                        "per-nucleotide probabilities rather than the single MFE structure")
    if req.mode == "constrained":
        n_obs = sum(r is not None for r in req.reactivities)
        if n_obs < 0.5 * eq["n"]:
            warnings.append(f"probing data cover only {n_obs}/{eq['n']} nucleotides")

    evidence = ("model prediction constrained by user-supplied probing data (Deigan pseudo-energies)"
                if req.mode == "constrained" else "model prediction (sequence + Turner 2004 energies only)")
    return {
        "schema": "rnakf.prediction/1",
        "run": {
            "run_id": uuid.uuid4().hex[:12],
            "timestamp_utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
            "model_version": MODEL_VERSION,
            "software": {"rnakf": __version__, "ViennaRNA": RNA.__version__, "python": platform.python_version()},
            "config": {**asdict(cfg), "mode": req.mode, "n_samples": req.n_samples, "seed": req.seed,
                       "max_clusters": req.max_clusters, "energy_parameters": "Turner 2004 (ViennaRNA default)"},
            "kinetic_assumptions": None,
            "experimental_constraints": (
                {"type": "SHAPE-like reactivities", "method": "Deigan 2009 pseudo-energy",
                 "slope": cfg.shape_slope, "intercept": cfg.shape_intercept,
                 "source": req.reactivity_source or "user supplied (provenance not stated)"}
                if req.mode == "constrained" else None),
            "warnings": warnings,
            "polymerase_footprint_nt": req.polymerase_footprint_nt,
            "calibration_view": CAL_LABEL if cal is not None else None,
        },
        "input": {"name": req.name, "sequence": req.sequence, "length": eq["n"],
                  "exons": [list(x) for x in req.exons], "introns": [list(x) for x in req.introns],
                  "reactivities": req.reactivities if req.mode == "constrained" else None},
        "evidence_class": evidence,
        "ensemble_type": "thermodynamic (equilibrium Boltzmann ensemble)",
        **{k: eq[k] for k in ("mfe", "ensemble", "mea", "centroid", "per_nucleotide", "mountain")},
        "bpp": [[i, j, round(p, 5)] for i, j, p in eq["bpp"]],
        "layout": {"mfe": layout_coordinates(mfe), "mea": layout_coordinates(eq["mea"]["structure"]),
                   "centroid": layout_coordinates(eq["centroid"]["structure"])},
        "alternatives": {
            "method": "Sfold-style clustering of equilibrium stochastic samples (Ding et al. 2005). Cluster fractions are "
                      "Monte Carlo estimates of probability mass under the energy model; the 95% intervals reflect "
                      "sampling error only (not energy-model error), and cluster boundaries can vary with the seed; "
                      "cluster fraction = Monte Carlo estimate of ensemble probability mass",
            "n_samples": len(samples),
            "clusters": alt,
            "unclustered_fraction": round(1 - sum(a["cluster_fraction"] for a in alt), 4),
            "most_frequent_structures": top,
        },
        "splice_sites": sites,
        "loop_loop": loop_loop,
    }

