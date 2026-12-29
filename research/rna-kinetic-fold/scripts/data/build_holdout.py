"""Build the sealed hold-out RDAT sets (glycine riboswitch TECprobe-VL DMS; same-RNA DMS sets) into the benchmark
format, with the SAME curation rules as cotrans_probing_v2 (pre-registration v3-holdout). Run only after the final
pre-registration commit. Verifies checksums against data/metadata/holdout_SHA256SUMS.txt first.
Output: data/benchmarks/holdout_v1/{profiles.csv.gz, profiles_meta.csv, README.md}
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
sys.path.insert(0, str(ROOT / "scripts" / "data"))
from build_cotrans_benchmark_v2 import FOOTPRINT, SC1_LEADER, classify  # noqa: E402
from rnakf.data_processing.rdat import read_rdat  # noqa: E402

SEALED = ROOT / "data" / "raw" / "holdout_sealed"
OUT = ROOT / "data" / "benchmarks" / "holdout_v1"
GROUP = {"BSUGLY": "glycine_Bsu", "CBAG4P": "CBAG4P_Cba_DMS", "CRCBFL": "fluoride_Bce_DMS",
         "PFLZTP": "ZTP_Cbe_DMS", "SRPECLI": "SRP_Eco_DMS"}
TECPROBE = {"BSUGLY", "CBAG4P", "CRCBFL", "PFLZTP"}


def verify():
    sums = {}
    for ln in (ROOT / "data" / "metadata" / "holdout_SHA256SUMS.txt").read_text().splitlines():
        if ln.strip():
            h, name = ln.split(None, 1)
            sums[name.strip().lstrip("*").replace("\\", "/")] = h
    bad = []
    for rel, h in sums.items():
        f = SEALED / rel
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
            bad.append(rel)
    if bad:
        raise SystemExit(f"checksum mismatch / missing: {bad[:5]}")
    print(f"checksums verified: {len(sums)} files")


def design(prefix: str, method: str) -> dict:
    if prefix in TECPROBE:
        rb, readout, T = "biotin-SAv", "MaP", 120.0
    else:  # SRPECLI_DMS: roadblock not stated in RDAT (pre-registered as unknown)
        rb, readout, T = "unknown", "RT-stop", 30.0
    fm, fe = FOOTPRINT[rb]
    return {"roadblock": rb, "readout": readout, "probe_time_s": T, "F_model": fm, "F_eval": fe,
            "lm_design": "TECprobe-LM" in method}


def main():
    verify()
    OUT.mkdir(parents=True, exist_ok=True)
    meta_rows, n_val = [], 0
    files = sorted(p for p in SEALED.rglob("*.rdat"))
    with gzip.open(OUT / "profiles.csv.gz", "wt", newline="") as gz:
        w = csv.writer(gz)
        w.writerow(["profile_id", "position", "nucleotide", "reactivity"])
        for f in files:
            stem = f.stem
            prefix = stem.split("_")[0]
            r = read_rdat(f)
            c = classify(stem, r)
            # hold-out naming: "... riboswitch U81G, U179G variant" / "... delta P0 variant" / ", C69A variant"
            mv = re.search(r"((?:[ACGU]\d+[ACGU](?:,\s*)?)+|delta P\d)\s+variant", r.name)
            if mv:
                c["mutant"] = mv.group(1).strip().rstrip(",")
            d = design(prefix, c["method"])
            for row in r.rows:
                dtype = row.get("datatype") or ""
                if not dtype.startswith("REACTIVITY"):
                    continue
                rid = row.get("ID") or ""
                m = re.match(r"Length(\d+)", rid)
                L = int(m.group(1)) if m else len(r.sequence)
                seq = (row.get("sequence") or r.sequence[:L]).upper().replace("T", "U")
                status = "ok" if seq == r.sequence[:L] else "excluded_sequence_mismatch"
                quality = "ok"
                for a, b, after in c["low_quality_ranges"]:
                    if a <= L <= b or (after is not None and L > after):
                        quality = "flagged_low_by_depositor"
                vals = row.values[:L]
                pid = f"{stem}:{rid or 'full'}"
                meta_rows.append({
                    "profile_id": pid, "file": f.name, "rdat_name": r.name, "group": GROUP[prefix], "construct": prefix,
                    "length": L, "role": c["role"], "ligand": c["ligand"], "ligands": c["ligands"],
                    "mutant": c["mutant"], "ntp": c["ntp"], "method": c["method"], **d, "datatype": dtype,
                    "row_id": rid, "status": status, "quality": quality, "sequence": seq,
                    "five_prime_leader": SC1_LEADER if prefix in TECPROBE else "", "modifier": "DMS",
                    "smoothed_neighbors": "Neighboring transcript smoothing" in " ".join(r.comments),
                    "evidence": "measured chemical reactivity (indirect); sealed hold-out"})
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
    (OUT / "README.md").write_text(f"# holdout_v1\n\nBuilt from the sealed hold-out by scripts/data/build_holdout.py after "
                                   f"pre-registration v3-holdout. Profiles {len(meta_rows)}; values {n_val}.\n",
                                   encoding="utf-8")
    print(f"profiles={len(meta_rows)} values={n_val}")


if __name__ == "__main__":
    main()
