"""Optional monotone calibration of nucleotide pairing probabilities (E-006).

The map was fitted on bpRNA TR0 and selected on VL0. It improves calibration on bpRNA-like data but WORSENS it on
PDB-derived structures (reports/validation/E-006_calibration_results.md), so it is only an opt-in, labelled view.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

import os  # noqa: E402
MAP_PATH = Path(os.environ.get("RNAKF_HOME", Path(__file__).resolve().parents[3])) / "models" / "release" / "calibration_v1.json"
LABEL = ("bpRNA-calibrated pairing probability (E-006 isotonic map; corrects low values but is under-confident above ~0.2 "
         "on held-out sets and worst on crystal-structure RNAs)")


@lru_cache(maxsize=1)
def _map():
    if not MAP_PATH.exists():
        return None
    m = json.loads(MAP_PATH.read_text())["nucleotide"]
    return np.array(m["grid_p"]), np.array(m["calibrated"])


def calibrate_paired(p: list[float]) -> list[float] | None:
    mm = _map()
    if mm is None:
        return None
    return [round(float(x), 5) for x in np.interp(np.asarray(p, float), mm[0], mm[1])]
