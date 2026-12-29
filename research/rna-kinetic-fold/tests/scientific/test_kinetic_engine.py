"""Correctness checks for the cotranscriptional/splicing kinetic engine."""
import math

import numpy as np

from rnakf.kinetics.cotrans import KineticConfig, _Energy, _propagate, _splice, paired_probability, simulate
from rnakf.kinetics.timing import TranscriptionScenario
from rnakf.splicing.kinetics import IntronKinetics, SplicingScenario

SEQ = "GGGGCCCCAAAAGGGGAAAACCCC"


def test_master_equation_reaches_boltzmann():
    cfg = KineticConfig(k0=1e3)
    E = _Energy(SEQ, cfg)
    states = ["((((....))))............", "............((((....))))", "........................"]
    p = np.array([1.0, 0.0, 0.0])
    q = _propagate(states, p, E, cfg, 1e9)
    RT = 0.0019872 * 310.15
    w = np.array([math.exp(-E.energy(s) / RT) for s in states])
    assert np.allclose(q, w / w.sum(), atol=1e-6)
    assert abs(q.sum() - 1) < 1e-12


def test_short_time_keeps_initial_state():
    cfg = KineticConfig(k0=1.0)
    E = _Energy(SEQ, cfg)
    states = ["((((....))))............", "............((((....))))"]
    q = _propagate(states, np.array([1.0, 0.0]), E, cfg, 1e-9)
    assert q[0] > 0.999


def test_splice_mapping_keeps_exon_pairs():
    # pairs (1,12), (4,9) are exon-exon and must survive; (5,8) lies in intron 5..8 and is removed
    s = "(..((..))..)"
    states, pos = _splice([s], list(range(1, 13)), (5, 8))
    assert pos == [1, 2, 3, 4, 9, 10, 11, 12]
    assert states[0] == "(..()..)"
    # pair with one partner in the intron is broken
    states, _ = _splice(["...(...)...."], list(range(1, 13)), (5, 9))
    assert states[0] == "......."


def test_full_simulation_lengths_and_mass():
    seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC" * 2
    n = len(seq)
    cfg = KineticConfig(chunk_nt=10, post_transcription_s=5)
    tsc = TranscriptionScenario(rate_sigma_ln=0)
    tr = simulate(seq, tsc, None, cfg)
    assert tr.snapshots[-1].length == n
    for snap in tr.snapshots:
        assert abs(sum(w for _, _, w in snap.states) - 1) < 1e-6
    ssc = SplicingScenario(introns=[IntronKinetics(40, 80, t_half_min=0.01)])
    tr2 = simulate(seq, tsc, ssc, cfg)
    assert tr2.snapshots[-1].length == n - 41
    pp = paired_probability(tr2.snapshots[-1], n)
    assert np.all(np.isnan(pp[39:80])) and not np.any(np.isnan(pp[:39]))


def test_simulation_is_deterministic_given_seed():
    seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGG"
    cfg = KineticConfig(chunk_nt=8, post_transcription_s=1)
    a = simulate(seq, TranscriptionScenario(), None, cfg, seed=3)
    b = simulate(seq, TranscriptionScenario(), None, cfg, seed=3)
    assert [s.states for s in a.snapshots] == [s.states for s in b.snapshots]


def test_core_helices_and_macrostate_limits():
    from rnakf.kinetics.cotrans import core_helices, unpaired_macrostate
    from rnakf.folding.thermo import fold_equilibrium
    assert core_helices("((((....))))..((...))", 3) == "((((....)))).........."[:21]
    # single unstructured macrostate (no core helices) == full equilibrium ensemble
    seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGG"
    cfg = KineticConfig()
    E = _Energy(seq, cfg)
    up = unpaired_macrostate(["." * len(seq)], np.array([1.0]), E, cfg, 0.0)
    eq = np.array(fold_equilibrium(seq)["per_nucleotide"]["unpaired_probability"])
    assert np.allclose(up, eq, atol=1e-4)


def test_simulation_identical_across_hash_seeds():
    """ISS-003 regression: results must not depend on Python hash randomisation (set iteration order)."""
    import json
    import os
    import subprocess
    import sys
    code = ("import json; from rnakf.kinetics.scenarios import build_scenarios, run; "
            "sc={s.key:s for s in build_scenarios()}['S3_kinetic_barrier']; "
            "print(json.dumps([round(x['local'],6) for x in run(sc)['trajectory']]))")
    outs = []
    for seed in ("1", "12345"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        outs.append(subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True,
                                   check=True).stdout.strip())
    assert json.loads(outs[0]) == json.loads(outs[1])
