"""Export predictions to Vienna-style text, CT, FASTA, CSV tables, JSON and a zipped results bundle."""
from __future__ import annotations

import io
import json
import zipfile

from ..folding.structure_utils import pair_table


def to_vienna(res: dict) -> str:
    """RNAfold -p style text: sequence, MFE line, ensemble line, centroid and MEA lines."""
    seq = res["input"]["sequence"]
    m, e, c, mea = res["mfe"], res["ensemble"], res["centroid"], res["mea"]
    return (
        f">{res['input']['name']}\n{seq}\n"
        f"{m['structure']} ({m['energy']:6.2f})\n"
        f"{e.get('pf_notation') or '.' * len(seq)} [{e['free_energy']:6.2f}]\n"
        f"{c['structure']} {{{c['energy']:6.2f} d={c['mean_distance_to_ensemble']:.2f}}}\n"
        f"{mea['structure']} {{{mea['energy']:6.2f} MEA}}\n"
        f" frequency of mfe structure in ensemble {m['probability']:.6g}; "
        f"ensemble diversity {e['mean_bp_distance']:.2f}\n"
    )


def to_ct(seq: str, structure: str, name: str, energy: float | None = None) -> str:
    """Connectivity table (RNAstructure/mfold convention, 1-based)."""
    pt = pair_table(structure)
    n = len(seq)
    head = f"{n:5d}  ENERGY = {energy:.2f}  {name}" if energy is not None else f"{n:5d}  {name}"
    lines = [head]
    for i in range(1, n + 1):
        lines.append(f"{i:5d} {seq[i - 1]} {i - 1:5d} {(i + 1) % (n + 1):5d} {pt[i]:5d} {i:5d}")
    return "\n".join(lines) + "\n"


def to_fasta(res: dict) -> str:
    seq = res["input"]["sequence"]
    return f">{res['input']['name']}\n" + "\n".join(seq[i:i + 80] for i in range(0, len(seq), 80)) + "\n"


def nucleotide_csv(res: dict) -> str:
    seq = res["input"]["sequence"]
    pn = res["per_nucleotide"]
    pt = pair_table(res["mfe"]["structure"])
    reac = res["input"].get("reactivities") or [None] * len(seq)
    out = ["position,nucleotide,mfe_partner,paired_probability,unpaired_probability,positional_entropy_bits,"
           "mountain_mfe,mountain_ensemble_expected,input_reactivity"]
    for i in range(len(seq)):
        r = "" if reac[i] is None else reac[i]
        out.append(f"{i + 1},{seq[i]},{pt[i + 1]},{pn['paired_probability'][i]},{pn['unpaired_probability'][i]},"
                   f"{pn['positional_entropy_bits'][i]},{res['mountain']['mfe'][i]},"
                   f"{res['mountain']['ensemble_expected'][i]},{r}")
    return "\n".join(out) + "\n"


def bpp_csv(res: dict) -> str:
    return "i,j,probability\n" + "".join(f"{i},{j},{p}\n" for i, j, p in res["bpp"])


def alternatives_csv(res: dict) -> str:
    out = ["rank,structure,energy_kcal_mol,cluster_fraction,ci95_low,ci95_high,boltzmann_probability_of_centroid,"
           "bp_distance_to_mfe"]
    for a in res["alternatives"]["clusters"]:
        lo, hi = a["cluster_fraction_ci95"]
        out.append(f"{a['rank']},{a['structure']},{a['energy']},{a['cluster_fraction']},{lo},{hi},"
                   f"{a['boltzmann_probability']:.6g},{a['bp_distance_to_mfe']}")
    return "\n".join(out) + "\n"


def to_json(res: dict) -> str:
    return json.dumps(res, indent=1)


README = """rnakf results bundle
====================
run_id: {run_id}   model: {model}   generated: {ts}
evidence class: {ev}
ensemble type: {et}

All structures and probabilities in this bundle are MODEL PREDICTIONS, not experimental observations.
Files:
  prediction.json      full machine-readable result incl. run metadata and configuration
  structure.vienna     RNAfold -p style text (MFE, ensemble free energy, centroid, MEA)
  mfe.ct, mea.ct       connectivity tables
  nucleotides.csv      per-nucleotide paired/unpaired probability, entropy, mountain heights
  bpp.csv              base-pair probabilities >= cutoff ({cut})
  alternatives.csv     clustered alternative conformations with Monte Carlo fraction and 95% CI
  input.fasta          input sequence
Warnings:
{warn}
"""


def bundle_zip(res: dict, extra_files: dict[str, bytes] | None = None) -> bytes:
    seq, name = res["input"]["sequence"], res["input"]["name"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("prediction.json", to_json(res))
        if "mfe" in res:
            z.writestr("structure.vienna", to_vienna(res))
            z.writestr("mfe.ct", to_ct(seq, res["mfe"]["structure"], name, res["mfe"]["energy"]))
            z.writestr("mea.ct", to_ct(seq, res["mea"]["structure"], name, res["mea"]["energy"]))
            z.writestr("nucleotides.csv", nucleotide_csv(res))
            z.writestr("bpp.csv", bpp_csv(res))
            z.writestr("alternatives.csv", alternatives_csv(res))
            if res.get("loop_loop"):
                ll = res["loop_loop"]
                lines = ["type,i,j,length,probability"] + [
                    f"{h['type']},{h['i']},{h['j']},{h['length']},{h['probability']}" for h in ll["top_crossing_helices"]]
                z.writestr("loop_loop_helices.csv", "\n".join(lines) + "\n")
        z.writestr("input.fasta", to_fasta(res))
        run = res["run"]
        z.writestr("README.txt", README.format(
            run_id=run["run_id"], model=run["model_version"], ts=run["timestamp_utc"],
            ev=res.get("evidence_class", ""), et=res.get("ensemble_type", ""),
            cut=run["config"].get("bpp_cutoff", ""),
            warn="\n".join(f"  - {w}" for w in run["warnings"]) or "  (none)"))
        for k, v in (extra_files or {}).items():
            z.writestr(k, v)
    return buf.getvalue()
