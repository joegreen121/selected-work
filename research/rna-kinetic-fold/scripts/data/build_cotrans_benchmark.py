"""Build the cotranscriptional probing benchmark (v1) from RMDB RDAT files in data/raw/rmdb_cotrans.

Output: data/benchmarks/cotrans_probing_v1/{profiles.csv.gz, profiles_meta.csv, README.md}
- profiles.csv.gz : one row per (profile_id, position) with the measured reactivity (raw values from RMDB; no
  renormalisation here). Positions are 1-based in the nascent transcript of length `length`.
- profiles_meta.csv: one row per profile (file x length) with provenance and curation labels.

Curation rules (documented in reports/validation/benchmark_preregistration_v1.md):
- group = independent RNA (sequence-identity groups); used for grouped / leave-one-RNA-out evaluation.
- ligand present (NaF / ZMP > 0) -> condition 'ligand' (excluded from the primary analysis: the energy model has
  no ligand term).
- 'NTPs:none' TECprobe runs and equilibrium-refolded entries -> role 'control_equilibrium'.
- ZTPRSW lengths 88 and 110 flagged junk by depositors -> excluded.
- All values are MEASURED reactivities (indirect evidence of unpairedness), never base-pair labels.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rnakf.data_processing.rdat import read_rdat  # noqa: E402

RAW = ROOT / "data" / "raw" / "rmdb_cotrans"
OUT = ROOT / "data" / "benchmarks" / "cotrans_probing_v1"

GROUP = {"FLUORSW": "fluoride_Bce", "CRCBFL": "fluoride_Bce", "ZTPRSW": "ZTP_Cbe", "PFLZTP": "ZTP_Cbe",
         "PFLZTPS": "ZTP_Cbe", "SRPECLI": "SRP_Eco", "ECOSRP": "SRP_Eco", "SRP21CR": "SRP_Eco", "SRPU21C": "SRP_Eco",
         "CBAG4P": "CBAG4P_Cba", "YXJA135": "yxjA_Bsu", "YXJA160": "yxjA_Bsu", "YXJA220": "yxjA_Bsu"}
JUNK_LENGTHS = {"ZTPRSW": {88, 110}}
# TECprobe constructs carry a 5' SC1 leader hairpin that is present in the transcript but trimmed from the RDAT
# sequence (masked by primer). Models must fold it; it is never scored.
SC1_LEADER = "AUGGCCUUCGGGCCAA"
TECPROBE = {"CBAG4P", "CRCBFL", "PFLZTP", "PFLZTPS", "ECOSRP"}
LOW_QUALITY = {"CBAG4P": lambda L: 141 <= L <= 168 or L > 172}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def classify(stem: str, r) -> dict:
    chem = r.annotation.get("chemical", [])
    text = " ".join(r.comments + [r.name]).lower()
    ligand = any(re.match(r"(NaF|ZMP):(?!none)", c) for c in chem) or bool(
        re.search(r"with (10 mm|1 ?mm) (fluoride|naf|zmp)|with fluoride|with 1mm zmp", text))
    if re.search(r"(without|0 mm) (fluoride|naf|zmp)", text) and not any(re.match(r"(NaF|ZMP):(?!none)", c) for c in chem):
        ligand = False
    eq = ("equilibrium refolded" in text or "refolded at equi" in text or "_EQR" in stem or "NTPs:none" in chem)
    mutant = None
    joined = " ".join(r.comments)
    m = re.search(r"\b(M\d\d|PK\d)\s+mutant", joined, re.I) or re.search(r"\b(M\d\d) = ", joined)
    if m:
        mutant = m.group(1).upper()
    elif stem.startswith(("SRP21CR", "SRPU21C")):
        mutant = r.name.split("RNA ")[-1].split(", E. coli")[0]
    ntp = next((c.split(":")[1] for c in chem if c.startswith("NTPs:")), "")
    method = r.annotation.get("experiment", [""])[0] or "SHAPE-Seq"
    return {"ligand": ligand, "role": "control_equilibrium" if eq else "cotranscriptional",
            "mutant": mutant or "wt", "ntp": ntp, "method": method}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta_rows, n_val = [], 0
    with gzip.open(OUT / "profiles.csv.gz", "wt", newline="") as gz:
        w = csv.writer(gz)
        w.writerow(["profile_id", "position", "nucleotide", "reactivity"])
        for f in sorted(RAW.glob("*.rdat")):
            stem = f.stem
            prefix = stem.split("_")[0]
            r = read_rdat(f)
            c = classify(stem, r)
            for row in r.rows:
                dtype = row.get("datatype") or ""
                if not dtype.startswith("REACTIVITY"):
                    continue
                rid = row.get("ID") or ""
                m = re.match(r"Length(\d+)", rid)
                L = int(m.group(1)) if m else len(r.sequence)
                status = "ok"
                if L in JUNK_LENGTHS.get(prefix, set()):
                    status = "excluded_junk_by_depositor"
                seq = (row.get("sequence") or r.sequence[:L]).upper().replace("T", "U")
                if seq != r.sequence[:L]:
                    status = "excluded_sequence_mismatch"
                quality = "flagged_low_by_depositor" if LOW_QUALITY.get(prefix, lambda _L: False)(L) else "ok"
                vals = row.values[:L]
                pid = f"{stem}:{rid or 'full'}"
                finite = [v for v in vals if not math.isnan(v)]
                meta_rows.append({
                    "profile_id": pid, "file": f.name, "rdat_name": r.name, "file_sha256": sha256(f), "rmdb_entry": prefix + "_BZCN"
                    if "BZCN" in stem else stem.rsplit("_", 1)[0], "group": GROUP[prefix], "construct": prefix,
                    "length": L, "n_values": len(vals), "n_finite": len(finite), "role": c["role"],
                    "ligand": c["ligand"], "mutant": c["mutant"], "ntp": c["ntp"], "method": c["method"],
                    "datatype": dtype, "row_id": rid, "status": status, "quality": quality, "sequence": seq,
                    "five_prime_leader": SC1_LEADER if prefix in TECPROBE else "",
                    "smoothed_neighbors": "Neighboring transcript smoothing" in " ".join(r.comments),
                    "source_url": f"https://github.com/DasLab/rmdb.github.io/releases (entry {stem})",
                    "evidence": "measured chemical reactivity (indirect)",
                })
                if status != "ok":
                    continue
                for i, v in enumerate(vals, 1):
                    if not math.isnan(v):
                        w.writerow([pid, i, seq[i - 1], f"{v:.5g}"])
                        n_val += 1
    keys = list(meta_rows[0])
    with open(OUT / "profiles_meta.csv", "w", newline="") as fh:
        dw = csv.DictWriter(fh, keys)
        dw.writeheader()
        dw.writerows(meta_rows)
    ok = [m for m in meta_rows if m["status"] == "ok"]
    summary = {}
    for m in ok:
        k = (m["group"], m["role"], "ligand" if m["ligand"] else "no_ligand")
        summary[k] = summary.get(k, 0) + 1
    lines = [f"- {g} / {role} / {lig}: {n} profiles" for (g, role, lig), n in sorted(summary.items())]
    (OUT / "README.md").write_text(
        "# cotrans_probing_v1\n\nBuilt by `scripts/data/build_cotrans_benchmark.py` from RMDB RDAT files "
        "(CC0; see state/data_manifest.csv for retrieval metadata and checksums).\n\n"
        f"Profiles: {len(meta_rows)} parsed, {len(ok)} usable; reactivity values: {n_val}.\n\n"
        + "\n".join(lines) + "\n\nAll values are measured chemical reactivities (BzCN SHAPE), raw as deposited "
        "(rho for SHAPE-Seq; background-subtracted or 2-8% normalised for TECprobe). They are indirect evidence of "
        "nucleotide flexibility, not base-pair labels.\n", encoding="utf-8")
    print(f"profiles parsed={len(meta_rows)} usable={len(ok)} values={n_val}")
    for ln in lines:
        print(ln)


if __name__ == "__main__":
    main()
