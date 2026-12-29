"""Reader for RNA Framework RC (RNA Count) binary files (rf-count output).

Current layout (RNA Framework documentation, rf-count page, retrieved 2026-10-16; all little-endian):
per transcript: uint32 len_id (incl. NULL) | char[len_id] id (NULL-terminated) | uint32 len_seq |
uint8[(len_seq+1)//2] 4-bit sequence (A,C,G,T,N = 0..4, high nybble first) | uint32[len_seq] counts (RT-stops or
mutations) | uint32[len_seq] coverage | uint64 reads mapped to transcript;
EOF block: uint64 total reads | uint16 version | char[7] "[eofrc]".

Legacy files (e.g. GEO GSE95567, 2017) end with the 7-byte marker "[efrtc]". Their exact per-transcript layout is not
documented; the reader tries the candidate layouts (with/without the per-transcript read count, with/without an
8-byte total before the marker) and accepts only a layout that consumes the file exactly.
Parsing only; never executes content.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

EOF_MARKER = b"[eofrc]"
LEGACY_MARKER = b"[efrtc]"
EOF_SIZE = 8 + 2 + 7
BASES = "ACGTN"


@dataclass
class RcEntry:
    transcript_id: str
    sequence: str  # RNA alphabet (T -> U)
    counts: np.ndarray
    coverage: np.ndarray
    reads: int


def _decode_seq(buf: bytes, n: int) -> str:
    out = []
    for b in buf:
        hi, lo = (b >> 4) & 0xF, b & 0xF
        out.append(BASES[hi] if hi < 5 else "N")
        out.append(BASES[lo] if lo < 5 else "N")
    return "".join(out[:n]).replace("T", "U")


def _parse_entries(data: bytes, end: int, per_tx_reads: bool) -> list[RcEntry]:
    pos, entries = 0, []
    while pos < end:
        (lid,) = struct.unpack_from("<I", data, pos)
        pos += 4
        if lid == 0 or lid > 10_000 or pos + lid > end:
            raise ValueError("implausible transcript id length")
        tid = data[pos:pos + lid].rstrip(b"\x00").decode("utf-8", "replace")
        pos += lid
        (n,) = struct.unpack_from("<I", data, pos)
        pos += 4
        nb = (n + 1) // 2
        if pos + nb + 8 * n > end:
            raise ValueError("entry exceeds file")
        seq = _decode_seq(data[pos:pos + nb], n)
        pos += nb
        counts = np.frombuffer(data, dtype="<u4", count=n, offset=pos).astype(np.int64)
        pos += 4 * n
        cov = np.frombuffer(data, dtype="<u4", count=n, offset=pos).astype(np.int64)
        pos += 4 * n
        reads = -1
        if per_tx_reads:
            if pos + 8 > end:
                raise ValueError("missing per-transcript read count")
            (reads,) = struct.unpack_from("<Q", data, pos)
            pos += 8
        entries.append(RcEntry(tid, seq, counts, cov, int(reads)))
    if pos != end:
        raise ValueError(f"trailing bytes ({end - pos})")
    return entries


def read_rc(path: str | Path) -> tuple[list[RcEntry], dict]:
    data = Path(path).read_bytes()
    if len(data) >= EOF_SIZE and data[-7:] == EOF_MARKER:
        total_reads, version = struct.unpack_from("<QH", data, len(data) - EOF_SIZE)
        return _parse_entries(data, len(data) - EOF_SIZE, True), {"total_reads": int(total_reads),
                                                                  "version": int(version), "layout": "current"}
    if len(data) >= 7 and data[-7:] == LEGACY_MARKER:
        errors = []
        # (False, 8) first: established unambiguously on the multi-transcript GSE95567 Mature.rc file
        for per_tx, tail in ((False, 8), (True, 0), (False, 0), (True, 8)):
            end = len(data) - 7 - tail
            try:
                ents = _parse_entries(data, end, per_tx)
            except (ValueError, struct.error) as e:
                errors.append(str(e))
                continue
            total = struct.unpack_from("<Q", data, end)[0] if tail == 8 else -1
            return ents, {"total_reads": int(total), "version": 0,
                          "layout": f"legacy(per_tx_reads={per_tx}, eof_total={tail == 8})"}
        raise ValueError(f"{path}: legacy RC file did not match any candidate layout: {errors}")
    raise ValueError(f"{path}: missing RC EOF marker")


def write_rc(path: str | Path, entries: list[RcEntry], total_reads: int = 0, version: int = 1) -> None:
    """Writer used for round-trip tests (synthetic data only)."""
    out = bytearray()
    code = {c: i for i, c in enumerate(BASES)}
    for e in entries:
        tid = e.transcript_id.encode() + b"\x00"
        out += struct.pack("<I", len(tid)) + tid
        seq = e.sequence.replace("U", "T")
        out += struct.pack("<I", len(seq))
        nyb = [code.get(c, 4) for c in seq] + ([0] if len(seq) % 2 else [])
        out += bytes((nyb[k] << 4) | nyb[k + 1] for k in range(0, len(nyb), 2))
        out += np.asarray(e.counts, dtype="<u4").tobytes() + np.asarray(e.coverage, dtype="<u4").tobytes()
        out += struct.pack("<Q", e.reads)
    out += struct.pack("<QH", total_reads, version) + EOF_MARKER
    Path(path).write_bytes(bytes(out))
