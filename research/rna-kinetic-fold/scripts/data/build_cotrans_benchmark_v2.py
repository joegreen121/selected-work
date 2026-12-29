"""Build cotranscriptional probing benchmark v2 (amendments from AUD-001; v1 builder kept for reproducibility).

Changes vs v1 (reports/independent_audits/AUD-001_benchmark_prereg_review.md):
- F1: any non-buffer `chemical:<X>:<non-none>` counts as a ligand (catches ppGpp); NusA recorded as cofactor.
- F2: yxjA sequences end with the 19-nt ligated RT linker (CUGACUCGGGCACCAAGGA) -> trimmed; L = 135/160/220.
- F5: 'equilibrium-refolded' annotation and 'then refolded ... equilibrium' comments -> control role.
- F6: depositor 'Transcripts from X to Y and after Z ... poor quality' comments parsed for every file.
- F7/F8: per-series design fields: readout (RT-stop SHAPE-Seq vs MaP), roadblock (Gln111 / biotin-SAv / unknown),
  probe time T (30 s SHAPE-Seq, 120 s TECprobe), F_model and F_eval (Gln111 14/14, biotin-SAv 18/20),
  TECprobe-LM rows flagged (excluded from primary).
- SHAPE-Seq index alignment kept as deposited (offset question unresolved; see amendment v2, sensitivity +1).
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
OUT = ROOT / "data" / "benchmarks" / "cotrans_probing_v2"

GROUP = {"FLUORSW": "fluoride_Bce", "CRCBFL": "fluoride_Bce", "ZTPRSW": "ZTP_Cbe", "PFLZTP": "ZTP_Cbe",
         "PFLZTPS": "ZTP_Cbe", "SRPECLI": "SRP_Eco", "ECOSRP": "SRP_Eco", "SRP21CR": "SRP_Eco", "SRPU21C": "SRP_Eco",
         "CBAG4P": "CBAG4P_Cba", "YXJA135": "yxjA_Bsu", "YXJA160": "yxjA_Bsu", "YXJA220": "yxjA_Bsu"}
JUNK_LENGTHS = {"ZTPRSW": {88, 110}}
SC1_LEADER = "AUGGCCUUCGGGCCAA"
TECPROBE = {"CBAG4P", "CRCBFL", "PFLZTP", "PFLZTPS", "ECOSRP"}
YXJA_LINKER = "CUGACUCGGGCACCAAGGA"
BUFFER = {"tris-hcl", "tris-acetate", "kcl", "mgcl2", "edta", "dtt", "ntps", "bsa", "dmso", "nacl", "hepes",
          "glycerol", "kglu", "potassium glutamate", "spermidine", "tris", "heparin", "rnase inhibitor"}
FOOTPRINT = {"Gln111": (14, 14), "biotin-SAv": (18, 20), "unknown": (16, 20)}  # (F_model, F_eval)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def design(prefix: str, stem: str, method: str) -> dict:
    num = int(stem.rsplit("_", 1)[1]) if stem.rsplit("_", 1)[1].isdigit() else 0
    if prefix in TECPROBE:
        rb, readout, T = "biotin-SAv", "MaP", 120.0
    elif prefix == "FLUORSW":
        rb, readout, T = ("biotin-SAv" if num >= 21 else "Gln111"), "RT-stop", 30.0
    elif prefix in ("SRPECLI",) or prefix.startswith("YXJA"):
        rb, readout, T = "Gln111", "RT-stop", 30.0
    elif prefix == "ZTPRSW":
        rb, readout, T = "biotin-SAv", "RT-stop", 30.0
    else:  # SRP mutants: roadblock/timing not verifiable (paper not open access)
        rb, readout, T = "unknown", "RT-stop", 30.0
    lm = "TECprobe-LM" in method
    fm, fe = FOOTPRINT[rb]
    return {"roadblock": rb, "readout": readout, "probe_time_s": T, "F_model": fm, "F_eval": fe, "lm_design": lm}


def classify(stem: str, r) -> dict:
    chem = r.annotation.get("chemical", [])
    ann_text = r.annotation_raw.lower()
    text = " ".join(r.comments + [r.name]).lower() + " " + ann_text
    ligands = []
    for c in chem:
        k, _, v = c.partition(":")
        if k.strip().lower() not in BUFFER and v.strip().lower() not in ("none", "0", "0mm", "0um", ""):
            ligands.append(c)
    if re.search(r"with (10 mm|1 ?mm|250 ?um) (fluoride|naf|zmp|ppgpp)|with fluoride", text) and not ligands:
        ligands.append("text-detected")
    eq = any(s in text for s in ("equilibrium refolded", "equilibrium-refolded", "refolded at equi", "then refolded",
                                 "purified and refolded")) or "_EQR" in stem or "NTPs:none" in chem
    joined = " ".join(r.comments)
    m = re.search(r"\b(M\d\d|PK\d)\s+mutant", joined, re.I) or re.search(r"\b(M\d\d) = ", joined)
    mutant = m.group(1).upper() if m else (r.name.split("RNA ")[-1].split(", E. coli")[0]
                                           if stem.startswith(("SRP21CR", "SRPU21C")) else "wt")
    ntp = next((c.split(":")[1] for c in chem if c.startswith("NTPs:")), "")
    method = r.annotation.get("experiment", [""])[0] or "SHAPE-Seq"
    cofactor = "NusA 500 nM (Szyjka & Strobel 2023; AUD-001 S04)" if stem.startswith("CBAG4P") else ""
    low = []
    for mm in re.finditer(r"Transcripts from (\d+) to (\d+)(?: and after (\d+))?.*?poor quality", joined):
        a, b, c = int(mm.group(1)), int(mm.group(2)), mm.group(3)
        low.append((a, b, int(c) if c else None))
    return {"ligand": bool(ligands), "ligands": ";".join(ligands),
            "role": "control_equilibrium" if eq else "cotranscriptional", "mutant": mutant, "ntp": ntp,
            "method": method, "cofactor": cofactor, "low_quality_ranges": low}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta_rows, n_val = [], 0
    with gzip.open(OUT / "profiles.csv.gz", "wt", newline="") as gz:
        w = csv.writer(gz)
        w.writerow(["profile_id", "position", "nucleotide", "reactivity"])
        for f in sorted(RAW.glob("*.rdat")):
            stem, prefix = f.stem, f.stem.split("_")[0]
            r = read_rdat(f)
            c = classify(stem, r)
            d = design(prefix, stem, c["method"])
            full_seq = r.sequence
            if prefix.startswith("YXJA"):
                assert full_seq.endswith(YXJA_LINKER), stem
                full_seq = full_seq[: -len(YXJA_LINKER)]
            for row in r.rows:
                dtype = row.get("datatype") or ""
                if not dtype.startswith("REACTIVITY"):
                    continue
                rid = row.get("ID") or ""
                m = re.match(r"Length(\d+)", rid)
                L = int(m.group(1)) if m else len(full_seq)
                status = "ok"
                if L in JUNK_LENGTHS.get(prefix, set()):
                    status = "excluded_junk_by_depositor"
                seq = full_seq[:L] if prefix.startswith("YXJA") else (row.get("sequence") or full_seq[:L]).upper().replace("T", "U")
                if seq != full_seq[:L]:
                    status = "excluded_sequence_mismatch"
                quality = "ok"
                for a, b, after in c["low_quality_ranges"]:
                    if a <= L <= b or (after is not None and L > after):
                        quality = "flagged_low_by_depositor"
                vals = row.values[:L]
                pid = f"{stem}:{rid or 'full'}"
                finite = [v for v in vals if not math.isnan(v)]
                meta_rows.append({
                    "profile_id": pid, "file": f.name, "rdat_name": r.name, "file_sha256": sha256(f),
                    "group": GROUP[prefix], "construct": prefix, "length": L, "n_values": len(vals),
                    "n_finite": len(finite), "role": c["role"], "ligand": c["ligand"], "ligands": c["ligands"],
                    "cofactor": c["cofactor"], "mutant": c["mutant"], "ntp": c["ntp"], "method": c["method"], **d,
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
    with open(OUT / "profiles_meta.csv", "w", newline="") as fh:
        dw = csv.DictWriter(fh, list(meta_rows[0]))
        dw.writeheader()
        dw.writerows(meta_rows)
    ok = [m for m in meta_rows if m["status"] == "ok" and m["quality"] == "ok"]
    summ: dict = {}
    for m in ok:
        k = (m["group"], m["role"], "ligand" if m["ligand"] else "no_ligand", m["readout"], m["roadblock"])
        summ[k] = summ.get(k, 0) + 1
    lines = [f"- {' / '.join(k)}: {n}" for k, n in sorted(summ.items())]
    (OUT / "README.md").write_text(
        "# cotrans_probing_v2\n\nBuilt by `scripts/data/build_cotrans_benchmark_v2.py` (AUD-001 amendments).\n\n"
        f"Profiles parsed {len(meta_rows)}; usable (status ok, quality ok) {len(ok)}; values {n_val}.\n\n"
        + "\n".join(lines) + "\n\nMeasured BzCN reactivities as deposited (indirect evidence of flexibility).\n",
        encoding="utf-8")
    print(f"parsed={len(meta_rows)} usable={len(ok)} values={n_val}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
