"""Structure representation helpers (dot-bracket, pair tables, mountain, distances)."""
from __future__ import annotations

import numpy as np


def pairs_from_db(db: str) -> list[tuple[int, int]]:
    """1-based (i, j) pairs, i < j, from a dot-bracket string (supports () [] {} <>)."""
    stacks: dict[str, list[int]] = {"(": [], "[": [], "{": [], "<": []}
    close = {")": "(", "]": "[", "}": "{", ">": "<"}
    pairs = []
    for k, c in enumerate(db, 1):
        if c in stacks:
            stacks[c].append(k)
        elif c in close:
            if not stacks[close[c]]:
                raise ValueError(f"unbalanced bracket at position {k}")
            pairs.append((stacks[close[c]].pop(), k))
        elif c not in ".,:|_-x":
            raise ValueError(f"invalid structure character {c!r} at {k}")
    if any(stacks.values()):
        raise ValueError("unbalanced brackets")
    return sorted(pairs)


def pair_table(db: str) -> list[int]:
    """0 = unpaired, else 1-based partner; index 0 unused (length n+1)."""
    pt = [0] * (len(db) + 1)
    for i, j in pairs_from_db(db):
        pt[i], pt[j] = j, i
    return pt


def db_from_pairs(pairs, n: int) -> str:
    s = ["."] * n
    for i, j in pairs:
        s[i - 1], s[j - 1] = "(", ")"
    return "".join(s)


def mountain_structure(db: str) -> list[float]:
    """Conventional mountain plot: height after position i = number of pairs enclosing/opened at i."""
    h, out = 0, []
    pt = pair_table(db)
    for i in range(1, len(db) + 1):
        if pt[i] > i:
            h += 1
            out.append(h)
        elif 0 < pt[i] < i:
            out.append(h)
            h -= 1
        else:
            out.append(h)
    return [float(x) for x in out]


def mountain_ensemble(n: int, bpp: list[tuple[int, int, float]]) -> list[float]:
    """Expected mountain height using pair probabilities (same convention as mountain_structure)."""
    opens = np.zeros(n + 2)
    closes = np.zeros(n + 2)
    for i, j, p in bpp:
        opens[i] += p
        closes[j] += p
    h, out = 0.0, []
    for i in range(1, n + 1):
        h += opens[i]
        out.append(h)
        h -= closes[i]
    return [float(round(x, 6)) for x in out]


def bp_distance(a: str, b: str) -> int:
    pa, pb = set(pairs_from_db(a)), set(pairs_from_db(b))
    return len(pa ^ pb)


def is_pseudoknot_free(db: str) -> bool:
    return all(c in "()." for c in db)
