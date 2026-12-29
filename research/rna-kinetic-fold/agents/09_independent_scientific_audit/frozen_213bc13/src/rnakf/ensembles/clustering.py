"""Clustering of sampled structures into alternative conformations.

Follows the Sfold approach (Ding, Chan & Lawrence 2005, RNA 11:1157): sample structures from the equilibrium
Boltzmann ensemble, cluster them by base-pair distance, and summarise each cluster by its centroid
(pairs present in > 50 % of members). Cluster probability is the Monte Carlo fraction of samples, reported with
a Wilson 95 % interval. With binary pair-indicator vectors, base-pair distance equals squared Euclidean distance,
so the Calinski-Harabasz criterion can be computed exactly in that feature space.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

from ..folding.structure_utils import bp_distance, db_from_pairs, pairs_from_db


@dataclass
class ClusterSummary:
    rank: int
    size: int
    fraction: float
    ci95: tuple[float, float]
    centroid: str
    representative: str  # most frequent member structure
    representative_count: int
    mean_within_distance: float


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def _indicator_matrix(structs: list[str]):
    pair_index: dict[tuple[int, int], int] = {}
    rows = []
    for s in structs:
        idx = []
        for p in pairs_from_db(s):
            if p not in pair_index:
                pair_index[p] = len(pair_index)
            idx.append(pair_index[p])
        rows.append(idx)
    X = np.zeros((len(structs), max(1, len(pair_index))), dtype=np.float32)
    for r, idx in enumerate(rows):
        X[r, idx] = 1.0
    inv = {v: k for k, v in pair_index.items()}
    return X, inv


def _calinski_harabasz(X: np.ndarray, labels: np.ndarray) -> float:
    n, k = len(X), len(set(labels))
    if k < 2 or k >= n:
        return -math.inf
    mu = X.mean(axis=0)
    B = W = 0.0
    for c in set(labels):
        Xc = X[labels == c]
        m = Xc.mean(axis=0)
        B += len(Xc) * float(((m - mu) ** 2).sum())
        W += float(((Xc - m) ** 2).sum())
    if W == 0:
        return math.inf
    return (B / (k - 1)) / (W / (n - k))


def cluster_samples(structs: list[str], max_clusters: int = 6, min_centroid_separation: int = 4,
                    min_fraction: float = 0.01) -> list[ClusterSummary]:
    """Cluster sampled structures; returns clusters ranked by size.

    k is chosen in 2..max_clusters by Calinski-Harabasz. If every pair of cluster centroids is closer than
    `min_centroid_separation` base pairs, the ensemble is reported as a single cluster (no meaningful
    alternative). Clusters below `min_fraction` are omitted from the returned list; callers report the
    omitted mass as 1 - sum(fraction).
    """
    n = len(structs)
    if n == 0:
        return []
    X, inv = _indicator_matrix(structs)
    L = len(structs[0])
    if n < 4 or len(set(structs)) == 1:
        labels = np.zeros(n, dtype=int)
    else:
        # distance = |A xor B| computed from indicator vectors
        sizes = X.sum(axis=1)
        D = sizes[:, None] + sizes[None, :] - 2 * (X @ X.T)
        D = np.maximum(D, 0)
        np.fill_diagonal(D, 0)
        Z = linkage(squareform(D, checks=False), method="average")
        best, best_labels = -math.inf, np.zeros(n, dtype=int)
        for k in range(2, max_clusters + 1):
            lab = fcluster(Z, k, criterion="maxclust") - 1
            if len(set(lab)) < 2:
                continue
            ch = _calinski_harabasz(X, lab)
            if ch > best:
                best, best_labels = ch, lab
        labels = best_labels
        cents = {c: _centroid(X[labels == c], inv, L) for c in set(labels)}
        cl = list(cents)
        seps = [bp_distance(cents[a], cents[b]) for i, a in enumerate(cl) for b in cl[i + 1:]]
        if not seps or max(seps) < min_centroid_separation:
            labels = np.zeros(n, dtype=int)

    out = []
    for c in set(labels):
        members = [structs[i] for i in np.where(labels == c)[0]]
        Xc = X[labels == c]
        cent = _centroid(Xc, inv, L)
        rep, rep_n = Counter(members).most_common(1)[0]
        sizes = Xc.sum(axis=1)
        if len(Xc) > 1:
            Dc = sizes[:, None] + sizes[None, :] - 2 * (Xc @ Xc.T)
            mwd = float(Dc[np.triu_indices(len(Xc), 1)].mean())
        else:
            mwd = 0.0
        out.append((len(members), cent, rep, rep_n, mwd))
    out.sort(key=lambda t: -t[0])
    res = []
    for size, cent, rep, rep_n, mwd in out:
        frac = size / n
        if frac < min_fraction:
            continue
        res.append(ClusterSummary(rank=len(res) + 1, size=size, fraction=frac, ci95=wilson_ci(size, n), centroid=cent,
                                  representative=rep, representative_count=rep_n,
                                  mean_within_distance=round(mwd, 2)))
    return res


def _centroid(Xc: np.ndarray, inv: dict[int, tuple[int, int]], L: int) -> str:
    freq = Xc.mean(axis=0)
    pairs = [inv[k] for k in np.where(freq > 0.5)[0] if k in inv]
    return db_from_pairs(pairs, L)
