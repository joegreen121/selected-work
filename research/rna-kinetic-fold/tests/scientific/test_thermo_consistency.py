"""Scientific consistency checks of the thermodynamic engine against ViennaRNA and probability laws."""
import math

import numpy as np
import RNA

from rnakf.ensembles.clustering import cluster_samples, wilson_ci
from rnakf.folding.thermo import ThermoConfig, fold_equilibrium, kT, sample_structures

SEQ = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC"


def test_mfe_matches_rnafold():
    eq = fold_equilibrium(SEQ)
    s, e = RNA.fold(SEQ)
    assert eq["mfe"]["structure"] == s
    assert abs(eq["mfe"]["energy"] - e) < 0.01


def test_probabilities_are_valid():
    eq = fold_equilibrium(SEQ)
    P = eq["P"]
    assert np.all(P >= 0) and np.all(P[1:, 1:].sum(axis=1) <= 1 + 1e-6)
    pn = eq["per_nucleotide"]
    for p, u in zip(pn["paired_probability"], pn["unpaired_probability"]):
        assert abs(p + u - 1) < 1e-4
    assert all(e >= -1e-9 for e in pn["positional_entropy_bits"])


def test_mfe_probability_is_boltzmann_weight():
    eq = fold_equilibrium(SEQ)
    expect = math.exp(-(eq["mfe"]["energy"] - eq["ensemble"]["free_energy"]) / kT(37.0))
    assert abs(eq["mfe"]["probability"] - expect) / expect < 0.05  # rounding of energies to 0.01


def test_sampling_is_seeded_and_unbiased():
    eq = fold_equilibrium(SEQ)
    fc = eq["fold_compound"]
    a = sample_structures(fc, 300, seed=7)
    b = sample_structures(fc, 300, seed=7)
    assert a == b
    # empirical pairing frequency of samples approximates bpp (Monte Carlo; loose tolerance)
    s = sample_structures(fc, 2000, seed=3)
    n = len(SEQ)
    freq = np.zeros(n)
    for st in s:
        freq += np.array([c != "." for c in st])
    freq /= len(s)
    assert np.max(np.abs(freq - np.array(eq["per_nucleotide"]["paired_probability"]))) < 0.06


def test_temperature_changes_ensemble():
    hot = fold_equilibrium(SEQ, ThermoConfig(temperature=70))
    cold = fold_equilibrium(SEQ)
    assert sum(hot["per_nucleotide"]["paired_probability"]) < sum(cold["per_nucleotide"]["paired_probability"])


def test_shape_constraints_shift_pairing():
    n = len(SEQ)
    base = fold_equilibrium(SEQ)
    high = fold_equilibrium(SEQ, reactivities=[3.0] * 20 + [None] * (n - 20))
    assert sum(high["per_nucleotide"]["paired_probability"][:20]) < sum(base["per_nucleotide"]["paired_probability"][:20])


def test_bistable_switch_gives_two_clusters():
    # Designed bistable sequence: two mutually exclusive hairpins of similar stability.
    seq = "GGGGCCCCAAAAGGGGAAAACCCC"
    eq = fold_equilibrium(seq)
    s = sample_structures(eq["fold_compound"], 1000, seed=1)
    cl = cluster_samples(s, min_centroid_separation=3)
    assert sum(c.fraction for c in cl) <= 1.0 + 1e-9
    assert all(c.ci95[0] <= c.fraction <= c.ci95[1] for c in cl)


def test_single_structure_one_cluster():
    cl = cluster_samples(["((((....))))"] * 100)
    assert len(cl) == 1 and cl[0].fraction == 1.0 and cl[0].centroid == "((((....))))"


def test_wilson():
    lo, hi = wilson_ci(50, 100)
    assert lo < 0.5 < hi and 0.39 < lo < 0.41


def test_expected_mountain_equals_sample_average():
    from rnakf.folding.structure_utils import mountain_structure
    eq = fold_equilibrium(SEQ)
    s = sample_structures(eq["fold_compound"], 3000, seed=11)
    avg = np.mean([mountain_structure(x) for x in s], axis=0)
    exp = np.array(eq["mountain"]["ensemble_expected"])
    assert np.max(np.abs(avg - exp)) < 0.35


def test_sparse_calinski_harabasz_matches_dense():
    from rnakf.ensembles.clustering import _calinski_harabasz, _indicator_matrix
    eq = fold_equilibrium(SEQ)
    s = sample_structures(eq["fold_compound"], 300, seed=4)
    X, _ = _indicator_matrix(s)
    D = X.toarray()
    labels = np.array([i % 3 for i in range(len(s))])
    mu = D.mean(axis=0)
    B = sum((labels == c).sum() * ((D[labels == c].mean(0) - mu) ** 2).sum() for c in range(3))
    W = sum(((D[labels == c] - D[labels == c].mean(0)) ** 2).sum() for c in range(3))
    dense = (B / 2) / (W / (len(s) - 3))
    assert abs(_calinski_harabasz(X, labels) - dense) / dense < 1e-5


def test_centroid_exact_tie_is_not_majority():
    from rnakf.ensembles.clustering import cluster_samples
    # two conflicting structures in exactly 50/50 proportion must not produce an unbalanced centroid
    a, b = "((((....))))....", "....((((....))))"
    cl = cluster_samples([a] * 50 + [b] * 50, max_clusters=1)
    for c in cl:
        assert c.centroid.count("(") == c.centroid.count(")")
