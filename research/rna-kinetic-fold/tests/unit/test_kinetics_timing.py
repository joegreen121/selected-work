import math

import numpy as np

from rnakf.kinetics.timing import Pause, TranscriptionScenario, emergence_times, polymerase_arrival_times, sample_rates
from rnakf.splicing.kinetics import IntronKinetics, SplicingScenario, sample_splicing_times, spliced_fraction_curve


def test_rates_respect_bounds_and_median():
    sc = TranscriptionScenario()
    r = sample_rates(sc, 20000, np.random.default_rng(0)) * 60 / 1000  # back to kb/min
    assert r.min() >= 0.3 - 1e-9 and r.max() <= 6.0 + 1e-9
    assert abs(np.median(r) - 2.5) < 0.1


def test_deterministic_rate_gives_linear_times():
    sc = TranscriptionScenario(rate_median_kb_min=3.0, rate_sigma_ln=0, exit_offset_nt=0, termination_dwell_s=0)
    t = polymerase_arrival_times(1000, sc, n_draws=3)
    assert np.allclose(t[:, -1], 1000 / 50.0)  # 3 kb/min = 50 nt/s


def test_exit_offset_and_monotonic():
    sc = TranscriptionScenario(rate_sigma_ln=0, exit_offset_nt=15, termination_dwell_s=0)
    arr = polymerase_arrival_times(200, sc, n_draws=2)
    em = emergence_times(200, sc, n_draws=2)
    assert np.allclose(em[:, 0], arr[:, 15])
    assert np.all(np.diff(em, axis=1) >= 0)
    assert np.allclose(em[:, -15:], arr[:, -1:])


def test_pause_adds_mean_dwell():
    base = TranscriptionScenario(rate_sigma_ln=0, termination_dwell_s=0)
    paused = TranscriptionScenario(rate_sigma_ln=0, termination_dwell_s=0, pauses=[Pause(100, 30.0)])
    a = polymerase_arrival_times(300, base, n_draws=4000)
    b = polymerase_arrival_times(300, paused, n_draws=4000)
    assert np.allclose(a[:, 98], b[:, 98])
    assert abs((b[:, -1] - a[:, -1]).mean() - 30.0) < 2.0


def test_slow_mutant_scales_time():
    a = polymerase_arrival_times(500, TranscriptionScenario(rate_sigma_ln=0), n_draws=1)
    b = polymerase_arrival_times(500, TranscriptionScenario(rate_sigma_ln=0, global_multiplier=0.5), n_draws=1)
    assert np.allclose(b, 2 * a)


def test_splicing_measured_half_life():
    tsc = TranscriptionScenario(rate_sigma_ln=0)
    arr = polymerase_arrival_times(400, tsc, n_draws=20000)
    ssc = SplicingScenario(introns=[IntronKinetics(100, 200, t_half_min=2.0)], min_distance_nt=26)
    t = sample_splicing_times(ssc, arr)
    delay = t[:, 0] - arr[:, 225]
    assert np.all(delay >= 0)
    assert abs(np.median(delay) - 120.0) / 120.0 < 0.05


def test_retention_and_curve():
    arr = polymerase_arrival_times(400, TranscriptionScenario(rate_sigma_ln=0), n_draws=5000)
    ssc = SplicingScenario(introns=[IntronKinetics(100, 200, t_half_min=1.0, retention_probability=0.3)])
    t = sample_splicing_times(ssc, arr)
    assert abs(np.isinf(t[:, 0]).mean() - 0.3) < 0.03
    curve = spliced_fraction_curve(t, np.array([0.0, 1e6]))
    assert curve[0, 0] == 0 and abs(curve[1, 0] - 0.7) < 0.03


def test_prior_used_when_unmeasured():
    arr = polymerase_arrival_times(400, TranscriptionScenario(rate_sigma_ln=0), n_draws=20000)
    ssc = SplicingScenario(introns=[IntronKinetics(100, 200)])
    t = sample_splicing_times(ssc, arr)
    assert np.median(t[:, 0] - arr[:, 225]) > 60  # minutes-scale prior
    assert ssc.describe()["introns"][0]["t_half_status"] == "imputed from prior"
    assert math.isfinite(np.median(t))


def test_measured_rate_not_truncated_and_never_hangs():
    for rate in (0.06, 7.0, 20.0):
        sc = TranscriptionScenario(rate_median_kb_min=rate, rate_sigma_ln=0.1, rate_source="user-specified (x)")
        r = sample_rates(sc, 500, np.random.default_rng(0)) * 60 / 1000
        assert abs(np.median(r) - rate) / rate < 0.05
    bad = TranscriptionScenario(rate_median_kb_min=50.0)  # prior source, median outside prior bounds
    import pytest
    with pytest.raises(ValueError):
        sample_rates(bad, 10, np.random.default_rng(0))
