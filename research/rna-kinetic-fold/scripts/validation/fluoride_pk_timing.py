"""Fluoride riboswitch (B. cereus crcB) pseudoknot PK1 (nts 12-16 : 43-47; Watters et al. 2016, doi:10.1038/nsmb.3316)
as a function of transcript length: simulated cotranscriptional (rnakf engine v0.2 + fast loop-loop dressing) and
equilibrium (two-level pseudoknot ensemble), versus the reported experimental window (PK1 forms ~58 nt; opened by the
terminator ~77 nt; lengths = RNA 3' end position; from Agent 04 assessment and the cited paper).

Run: .env/python scripts/validation/fluoride_pk_timing.py  -> experiments/E-010_fluoride_pk_timing/
This is a qualitative timing check against literature-reported lengths; no parameters are fitted.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rnakf.folding.pseudoknot import crossing_helix_probability, pk_ensemble  # noqa: E402
from rnakf.kinetics.cotrans import KineticConfig, _propagate, grow  # noqa: E402

SEQ = "UUAUAGGCGAUGGAGUUCGCCAUAAACGCUGCUUAGCUAAUGACUCCUACCAGUAUCACUACUGGUAGGAGUCUAUUUUUUUAGGAGGAAGGAUCUAUGA"
R5, R3 = (12, 16), (43, 47)
F = 14  # E. coli RNAP footprint (AUD-002: 14-18 on TECprobe; Gln111 SHAPE-Seq optimum smaller)
V = 15.0  # nt/s (AUD-001 verified in vitro rate)
OUT = ROOT / "experiments" / "E-010_fluoride_pk_timing"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for model in ("pkiss", "dp03", "dp09"):
        cfg = KineticConfig()
        rec = {}

        def cb(m, states, p, E, model=model):
            L = m + F
            q = _propagate(states, p, E, cfg, 30.0)  # 30-s halt before probing (SHAPE-Seq design)
            rec[L] = float(sum(w * crossing_helix_probability(E.seq, s, R5, R3, model) for s, w in zip(states, q) if w > 0))

        times = np.arange(1, len(SEQ) + 1) / V
        grow(SEQ, times, cfg, cb, start_len=20)
        for L in range(34, len(SEQ) + 1, 2):
            m = L - F
            eq = pk_ensemble(SEQ[:m], 400, model=model)
            p_eq = sum(h["probability"] for h in eq["top_crossing_helices"]
                       if sum(1 for k in range(h["length"]) if R5[0] <= h["i"] + k <= R5[1] and R3[0] <= h["j"] - k <= R3[1]) >= 3)
            rows.append({"model": model, "transcript_length": L, "p_pk1_kinetic": rec.get(L, np.nan), "p_pk1_equilibrium": p_eq})
        print(model, "done", flush=True)
    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "pk1_vs_length.csv", index=False)
    summ = {}
    for model, g in df.groupby("model"):
        for col in ("p_pk1_kinetic", "p_pk1_equilibrium"):
            on = g[g[col] >= 0.5].transcript_length
            summ[f"{model}:{col}"] = {"first_length_p>=0.5": int(on.min()) if len(on) else None,
                                      "last_length_p>=0.5": int(on.max()) if len(on) else None}
    summ["literature"] = {"forms_near": 58, "opened_near": 77, "source": "Watters et al. 2016 doi:10.1038/nsmb.3316 (via Agent 04)"}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
