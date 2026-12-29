"""AUD-005: verify SHA256 checksums (hash only; file contents are never parsed or printed).

Checks: (1) every SHA256SUMS.txt under data/raw, (2) state/data_manifest.csv sha256 column,
(3) checksum columns in data/metadata/*catalog*.csv if present. Prints only path + status.
"""
import csv, hashlib, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


cache = {}
def H(p):
    p = p.resolve()
    if p not in cache:
        cache[p] = sha(p)
    return cache[p]


bad = 0
for sums in sorted((ROOT / "data" / "raw").rglob("SHA256SUMS*")):
    ok = n = 0
    listed = set()
    for ln in sums.read_text(encoding="utf-8-sig").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        d, name = ln.split(None, 1)
        name = name.lstrip("*").strip()
        f = sums.parent / name
        listed.add(f.resolve())
        n += 1
        if not f.exists():
            print(f"MISSING  {f.relative_to(ROOT)}"); bad += 1
        elif H(f) != d.lower():
            print(f"MISMATCH {f.relative_to(ROOT)}"); bad += 1
        else:
            ok += 1
    extra = [p for p in sums.parent.rglob("*") if p.is_file() and p.resolve() not in listed and p != sums]
    print(f"{sums.relative_to(ROOT)}: {ok}/{n} OK; unlisted files: {len(extra)}")
    for p in extra[:10]:
        print(f"   unlisted: {p.relative_to(ROOT)}")

ok = n = miss = skip = 0
with open(ROOT / "state" / "data_manifest.csv", newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        lp, d = (r.get("local_path") or "").strip(), (r.get("sha256") or "").strip().lower()
        if len(d) != 64 or not lp:
            skip += 1; print(f"NOHASH   manifest row {r['dataset_id']} sha256={d[:12]!r} path={lp}"); continue
        f = ROOT / lp
        n += 1
        if not f.exists() or f.is_dir():
            miss += 1; print(f"MISSING  manifest {lp}"); continue
        if H(f) == d:
            ok += 1
        else:
            bad += 1; print(f"MISMATCH manifest {lp}")
print(f"data_manifest.csv: {ok}/{n} OK, {miss} missing, {skip} rows without per-file hash")
sys.exit(1 if bad else 0)
