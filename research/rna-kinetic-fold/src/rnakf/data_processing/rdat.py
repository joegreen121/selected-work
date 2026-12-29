"""Minimal, dependency-free reader for RMDB RDAT files (v0.3/0.4) as used by cotranscriptional probing entries.

Only parses; never executes content. Values are returned as floats (NaN for non-numeric / missing tokens).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RdatRow:
    index: int
    annotations: dict[str, list[str]]
    values: list[float]

    def get(self, key: str, default: str | None = None) -> str | None:
        v = self.annotations.get(key)
        return v[0] if v else default


@dataclass
class Rdat:
    path: str
    name: str
    sequence: str
    structure: str
    offset: int
    seqpos: list[int]
    annotation: dict[str, list[str]]
    comments: list[str]
    annotation_raw: str = ""
    rows: list[RdatRow] = field(default_factory=list)


def _kv(tokens: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for t in tokens:
        if ":" in t:
            k, v = t.split(":", 1)
            out.setdefault(k.strip(), []).append(v.strip())
    return out


def _num(tok: str) -> float:
    try:
        v = float(tok)
    except ValueError:
        return math.nan
    return v


def read_rdat(path: str | Path) -> Rdat:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    name = sequence = structure = ""
    offset = 0
    seqpos: list[int] = []
    annotation: dict[str, list[str]] = {}
    comments: list[str] = []
    annotation_raw = ""
    ann_rows: dict[int, dict[str, list[str]]] = {}
    data_rows: dict[int, list[float]] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.rstrip("\n").split("\t")
        key = parts[0].strip()
        rest = [p for p in parts[1:] if p.strip() != ""]
        if key == "NAME":
            name = " ".join(rest)
        elif key == "SEQUENCE":
            sequence = "".join(rest).strip().upper().replace("T", "U")
        elif key == "STRUCTURE":
            structure = "".join(rest).strip()
        elif key == "OFFSET":
            offset = int(rest[0]) if rest else 0
        elif key == "SEQPOS":
            seqpos = [int(re.sub(r"^[A-Za-z]", "", t)) for t in rest]
        elif key == "ANNOTATION":
            annotation_raw = " ".join(rest)
            annotation = _kv(re.split(r"\s+", annotation_raw))
        elif key.startswith("COMMENT"):
            comments.append(line[len("COMMENT"):].strip())
        elif key.startswith("DATA_ANNOTATION:") or key.startswith("ANNOTATION_DATA:"):
            ann_rows[int(key.split(":")[1])] = _kv(rest)
        elif key.startswith("DATA:") or key.startswith("REACTIVITY:"):
            data_rows[int(key.split(":")[1])] = [_num(t) for t in rest]
    rows = [RdatRow(k, ann_rows.get(k, {}), data_rows[k]) for k in sorted(data_rows)]
    return Rdat(str(path), name, sequence, structure, offset, seqpos, annotation, comments, annotation_raw, rows)
