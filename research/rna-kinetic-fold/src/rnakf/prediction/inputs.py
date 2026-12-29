"""Input parsing and validation (sequences, FASTA, annotations, probing reactivities)."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

VALID = set("ACGU")
MAX_LENGTH = 3000  # partition function + sampling stay interactive below this on a laptop


class InputError(ValueError):
    """Raised for user-correctable input problems; message is shown to the user."""


@dataclass
class SequenceRecord:
    name: str
    sequence: str
    warnings: list[str] = field(default_factory=list)


def clean_sequence(raw: str, name: str = "input", max_length: int = MAX_LENGTH) -> SequenceRecord:
    """Normalise to uppercase RNA. T->U is converted with a warning; other characters are rejected."""
    seq = re.sub(r"\s+", "", raw).upper()
    warnings: list[str] = []
    if not seq:
        raise InputError(f"{name}: sequence is empty")
    if "T" in seq:
        seq = seq.replace("T", "U")
        warnings.append("DNA input detected: T converted to U")
    bad = sorted(set(seq) - VALID)
    if bad:
        pos = next(i for i, c in enumerate(seq, 1) if c not in VALID)
        raise InputError(
            f"{name}: invalid character(s) {''.join(bad)!r} (first at position {pos}); "
            "only A, C, G, U/T are supported (no IUPAC ambiguity codes)"
        )
    if len(seq) > max_length:
        raise InputError(f"{name}: length {len(seq)} exceeds the limit of {max_length} nt")
    if len(seq) < 5:
        warnings.append("very short sequence: no base pairs can form with hairpin loops >= 3 nt")
    return SequenceRecord(name=name, sequence=seq, warnings=warnings)


def parse_fasta(text: str, max_records: int = 20, max_length: int = MAX_LENGTH) -> list[SequenceRecord]:
    """Parse FASTA (or a bare sequence) into validated records."""
    text = text.strip()
    if not text:
        raise InputError("no sequence provided")
    if not text.startswith(">"):
        return [clean_sequence(text, "input", max_length)]
    records: list[SequenceRecord] = []
    name, chunks = None, []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(">"):
            if name is not None:
                records.append(clean_sequence("".join(chunks), name, max_length))
            raw_name = line[1:].strip().split()[0] if line[1:].strip() else f"seq{len(records) + 1}"
            # printable characters only (no control chars / newlines that could inject records into exports)
            name = "".join(ch for ch in raw_name if ch.isprintable())[:80] or f"seq{len(records) + 1}"
            chunks = []
        elif line and not line.startswith(";"):
            chunks.append(line)
    if name is not None:
        records.append(clean_sequence("".join(chunks), name, max_length))
    if len(records) > max_records:
        raise InputError(f"too many records ({len(records)}); the limit is {max_records}")
    return records


def parse_reactivities(text: str, length: int) -> list[float | None]:
    """Parse per-nucleotide probing reactivities.

    Accepts one value per nucleotide (whitespace/comma separated), or 'position value' lines (1-based).
    Missing values: NA, nan, -999, or omitted positions. Returns list of length `length`.
    """
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip() and not ln.startswith("#")]
    out: list[float | None] = [None] * length

    def val(tok: str) -> float | None:
        if tok.upper() in {"NA", "NAN", "NONE", ""}:
            return None
        try:
            v = float(tok)
        except ValueError as e:
            raise InputError(f"reactivity value {tok!r} is not a number") from e
        if math.isnan(v) or v <= -900:
            return None
        if math.isinf(v):
            raise InputError(f"reactivity value {tok!r} is not finite")
        return v

    if lines and all(len(re.split(r"[,\s]+", ln)) == 2 for ln in lines) and len(lines) != 1:
        for ln in lines:
            p, v = re.split(r"[,\s]+", ln)
            try:
                i = int(p)
            except ValueError as e:
                raise InputError(f"reactivity position {p!r} is not an integer") from e
            if not 1 <= i <= length:
                raise InputError(f"reactivity position {i} outside 1..{length}")
            out[i - 1] = val(v)
        return out
    toks = [t for t in re.split(r"[,\s]+", " ".join(lines)) if t]
    if len(toks) != length:
        raise InputError(f"got {len(toks)} reactivity values for a sequence of length {length}")
    return [val(t) for t in toks]


def parse_intervals(text: str, length: int, label: str = "interval") -> list[tuple[int, int]]:
    """Parse '1-50, 120-200' style 1-based inclusive intervals."""
    out = []
    for part in re.split(r"[,;\s]+", text.strip()):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)\s*[-.:]+\s*(\d+)", part)
        if not m:
            raise InputError(f"cannot parse {label} {part!r}; use start-end (1-based, inclusive)")
        a, b = int(m.group(1)), int(m.group(2))
        if not 1 <= a <= b <= length:
            raise InputError(f"{label} {a}-{b} outside 1..{length} or reversed")
        out.append((a, b))
    out.sort()
    for (a1, b1), (a2, b2) in zip(out, out[1:]):
        if a2 <= b1:
            raise InputError(f"{label}s {a1}-{b1} and {a2}-{b2} overlap")
    return out
