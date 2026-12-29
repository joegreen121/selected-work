"""Process-wide lock for ViennaRNA's global random generator (RNA.init_rand + stochastic backtracking).

ViennaRNA keeps one RNG per process; concurrent threads that seed and sample can interleave and break seed
reproducibility (AUD-004 H1). Every seed+sample sequence must hold this lock.
"""
import threading

RNG_LOCK = threading.RLock()
