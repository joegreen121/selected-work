"""Section 5.9 required scenarios: model-behaviour checks on designed sequences (not experimental validation)."""
import pytest

from rnakf.kinetics.cotrans import KineticConfig
from rnakf.kinetics.scenarios import build_scenarios, run

SC = {s.key: s for s in build_scenarios()}


@pytest.fixture(scope="module")
def results():
    return {k: run(s) for k, s in SC.items()}


def tr(results, key):
    return results[key]["trajectory"]


def test_s1_local_helix_persists(results):
    t = tr(results, "S1_local_persists")
    formed = [r for r in t if r["length"] >= 20]
    assert all(r["local"] > 0.95 for r in formed) and all(r["alternative"] < 0.05 for r in t)


def test_s2_local_replaced_by_long_range(results):
    t = tr(results, "S2_local_replaced")
    assert max(r["local"] for r in t[:-2]) > 0.9  # local forms first
    assert t[-1]["alternative"] > 0.9 and t[-1]["local"] < 0.1  # then replaced


def test_s3_kinetic_barrier_traps_local(results):
    r = results["S3_kinetic_barrier"]
    t = r["trajectory"]
    eq = r["equilibrium_final_molecule"]
    assert eq["alternative"] > 0.5 > eq["local"]  # thermodynamically the alternative is favoured ...
    end_tx = max(x["time_s"] for x in t if not x["event"].startswith("after"))
    window = [x for x in t if x["time_s"] <= end_tx + 1.0][-1]
    assert window["local"] > 0.8 and window["alternative"] < 0.2 * eq["alternative"]  # ... but not within 1 s
    assert t[-1]["alternative"] > window["alternative"] + 0.2  # it forms later: timing set by the barrier


def test_s4_transient_opening_capture_requires_partial_intermediates(results):
    t = tr(results, "S4_transient_opening")
    assert max(r["local"] for r in t) > 0.9 and t[-1]["alternative"] > 0.9
    # ablation: without displacement/partial-opening candidates the capture is slower (or absent)
    no_disp = run(SC["S4_transient_opening"], KineticConfig(chunk_nt=2, post_transcription_s=60, window_nt=40,
                                                           displacement=False))
    end_tx = lambda tt: [r for r in tt if not r["event"].startswith("after")][-1]["alternative"]
    assert end_tx(t) > end_tx(no_disp["trajectory"]) + 0.1  # capture starts earlier via partial opening


def test_s5_coexistence_time_dependent(results):
    r = results["S5_coexistence"]
    t = r["trajectory"]
    final = t[-1]
    assert final["local"] > 0.1 and final["alternative"] > 0.1  # both populated
    first = next(x for x in t if x["local"] + x["alternative"] > 0.5)
    assert abs(first["alternative"] - final["alternative"]) > 0.1  # probabilities change with time
    assert abs(final["alternative"] - r["equilibrium_final_molecule"]["alternative"]) < 0.15  # relaxes to equilibrium


def test_s6_splicing_enables_new_interaction(results):
    r = results["S6_splicing_landscape"]
    t = r["trajectory"]
    pre = [x for x in t if not x["event"].startswith(("splice", "after")) and x["length"] > 40]
    assert pre and max(x["local"] for x in pre) > 0.9
    assert t[-1]["alternative"] > 0.9
