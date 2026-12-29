import time

import pytest
from fastapi.testclient import TestClient

from rnakf.api.server import app

client = TestClient(app)
SEQ = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC"


def wait(jid, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = client.get(f"/api/jobs/{jid}")
        if r.json().get("status") in ("done", "failed"):
            return r
        time.sleep(0.5)
    raise TimeoutError


def test_kinetic_job_with_splicing():
    r = client.post("/api/kinetic", json={"sequence": SEQ, "introns": "20-40", "intron_half_lives_min": "0.1",
                                          "n_draws": 1, "rate_kb_min": 1.0})
    assert r.status_code == 200, r.text
    res = wait(r.json()["job_id"]).json()["result"]
    assert res["schema"] == "rnakf.kinetic/1"
    assert "SIMULATED" in res["evidence_class"] and res["validation_note"]
    assert res["run"]["kinetic_assumptions"]["transcription"]["rate_kb_per_min"]["source"].startswith("user-specified")
    snaps = res["draws"][0]["snapshots"]
    assert any(s["event"].startswith("splice") for s in snaps)
    assert snaps[-1]["length"] == len(SEQ) - 21
    assert len(res["final_mean_paired_probability"]) == len(SEQ)


@pytest.mark.parametrize("payload,frag", [
    ({"sequence": "A" * 500}, "exceeds the limit"),
    ({"sequence": SEQ, "introns": "20-40", "intron_half_lives_min": "x"}, "not a number"),
    ({"sequence": SEQ, "pauses": "999:5"}, "outside"),
    ({"sequence": SEQ, "introns": "20-40", "intron_retention": "2"}, "retention"),
])
def test_kinetic_input_errors(payload, frag):
    r = client.post("/api/kinetic", json=payload)
    assert r.status_code == 422 and frag in r.text


def test_unknown_job():
    assert client.get("/api/jobs/nope").status_code == 404


def test_measured_label_requires_source():
    r = client.post("/api/kinetic", json={"sequence": SEQ, "n_draws": 1, "rate_kb_min": 1.0,
                                          "kinetics_source": "GSE57116 velocity.xlsx"})
    res = wait(r.json()["job_id"]).json()["result"]
    assert res["run"]["kinetic_assumptions"]["transcription"]["rate_kb_per_min"]["source"].startswith("measured (source:")
