import io
import json
import zipfile

import pytest
from fastapi.testclient import TestClient

from rnakf.api.server import app
from rnakf.export.formats import to_ct
from rnakf.folding.structure_utils import pair_table

SEQ = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC"
client = TestClient(app)


@pytest.fixture(scope="module")
def result():
    r = client.post("/api/predict", json={"sequence": SEQ, "n_samples": 200, "exons": "1-20,41-62", "introns": "21-40"})
    assert r.status_code == 200, r.text
    return r.json()["results"][0]


def test_health_version_modes():
    assert client.get("/api/health").json()["status"] == "ok"
    assert "ViennaRNA" in client.get("/api/version").json()
    assert {m["id"] for m in client.get("/api/modes").json()} == {"baseline", "constrained", "kinetic_scenario"}


def test_frontend_served():
    r = client.get("/")
    assert r.status_code == 200 and "rnakf" in r.text
    assert client.get("/static/app.js").status_code == 200


def test_prediction_contents(result):
    assert result["schema"] == "rnakf.prediction/1"
    assert result["input"]["length"] == len(SEQ)
    assert len(result["layout"]["mfe"]) == len(SEQ)
    assert result["alternatives"]["clusters"]
    assert {s["site"] for s in result["splice_sites"]} == {"5'SS", "3'SS"}
    assert result["run"]["kinetic_assumptions"] is None
    assert "model prediction" in result["evidence_class"]


def test_reproducible_with_seed():
    body = {"sequence": SEQ, "n_samples": 200, "seed": 5}
    a = client.post("/api/predict", json=body).json()["results"][0]
    b = client.post("/api/predict", json=body).json()["results"][0]
    assert a["alternatives"] == b["alternatives"]


@pytest.mark.parametrize("payload,frag", [
    ({"sequence": "ACGNN"}, "invalid character"),
    ({"sequence": ""}, "no sequence"),
    ({"sequence": SEQ, "mode": "constrained"}, "requires probing"),
    ({"sequence": SEQ, "introns": "50-10"}, "outside"),
    ({"sequence": SEQ, "reactivities": "1 2 3"}, "reactivity values"),
])
def test_invalid_inputs_are_rejected(payload, frag):
    r = client.post("/api/predict", json=payload)
    assert r.status_code == 422
    assert frag in r.text


def test_bad_parameters_rejected():
    assert client.post("/api/predict", json={"sequence": SEQ, "n_samples": 10**7}).status_code == 422
    assert client.post("/api/predict", json={"sequence": SEQ, "mode": "kinetic_magic"}).status_code == 422


def test_constrained_mode():
    reac = " ".join(["2.0"] * 10 + ["NA"] * (len(SEQ) - 10))
    r = client.post("/api/predict", json={"sequence": SEQ, "mode": "constrained", "reactivities": reac,
                                          "n_samples": 100, "reactivity_source": "synthetic test values"})
    assert r.status_code == 200
    res = r.json()["results"][0]
    assert res["run"]["experimental_constraints"]["source"] == "synthetic test values"
    assert "probing data" in res["evidence_class"]


def test_multi_fasta():
    r = client.post("/api/predict", json={"sequence": ">a\nGGGGAAAACCCC\n>b\nGGGAAAUCCC", "n_samples": 50})
    assert [x["input"]["name"] for x in r.json()["results"]] == ["a", "b"]


def test_exports(result):
    for fmt in ["vienna", "ct_mfe", "ct_mea", "json", "nucleotides_csv", "bpp_csv", "alternatives_csv", "fasta"]:
        r = client.post("/api/export", json={"result": result, "format": fmt})
        assert r.status_code == 200, fmt
    v = client.post("/api/export", json={"result": result, "format": "vienna"}).text.splitlines()
    assert v[1] == SEQ and v[2].startswith(result["mfe"]["structure"])
    z = zipfile.ZipFile(io.BytesIO(client.post("/api/export", json={"result": result, "format": "bundle"}).content))
    assert {"prediction.json", "mfe.ct", "nucleotides.csv", "README.txt"} <= set(z.namelist())
    assert json.loads(z.read("prediction.json"))["run"]["run_id"] == result["run"]["run_id"]
    assert client.post("/api/export", json={"result": {"x": 1}, "format": "json"}).status_code == 422


def test_ct_roundtrip():
    db = "((((....))))..((...))"
    seq = "GGGGAAAACCCCAAGGAAACC"
    ct = to_ct(seq, db, "t", -3.2).splitlines()
    assert ct[0].split()[0] == str(len(seq))
    partners = [int(line.split()[4]) for line in ct[1:]]
    assert partners == pair_table(db)[1:]


def test_footprint_and_calibrated_view():
    r = client.post("/api/predict", json={"sequence": SEQ, "n_samples": 100, "polymerase_footprint_nt": 14})
    res = r.json()["results"][0]
    assert all(c == "." for c in res["mfe"]["structure"][-14:])
    assert all(p == 0 for p in res["per_nucleotide"]["paired_probability"][-14:])
    assert res["run"]["polymerase_footprint_nt"] == 14
    cal = res["per_nucleotide"].get("paired_probability_calibrated_bpRNA")
    assert cal is not None and len(cal) == len(SEQ) and res["run"]["calibration_view"]
    assert "sampling error only" in res["alternatives"]["method"]


def test_loop_loop_section_on_fluoride_riboswitch():
    seq = "UUAUAGGCGAUGGAGUUCGCCAUAAACGCUGCUUAGCUAAUGACUCCUACCAG"  # 52 nt: PK1 12-16:43-47 expected
    res = client.post("/api/predict", json={"sequence": seq, "n_samples": 200, "loop_loop": True}).json()["results"][0]
    ll = res["loop_loop"]
    assert ll and "approximate" in ll["method"]
    top = ll["top_crossing_helices"][0]
    assert 12 <= top["i"] <= 16 and 43 <= top["j"] <= 47
    assert len(ll["unpaired_probability_with_loop_loop"]) == len(seq)


def test_vienna_ensemble_line_and_intron_warning():
    r = client.post("/api/predict", json={"sequence": SEQ, "n_samples": 50, "introns": "21-40"}).json()["results"][0]
    v = client.post("/api/export", json={"result": r, "format": "vienna"}).text.splitlines()
    assert v[3].split(" [")[0] == r["ensemble"]["pf_notation"] and set(v[3].split(" [")[0]) != {"."}
    assert any("GU...AG" in w for w in r["run"]["warnings"])


def test_work_budget_enforced():
    r = client.post("/api/predict", json={"sequence": "ACGU" * 750, "n_samples": 1000})
    assert r.status_code == 422 and "work budget" in r.text
    r = client.post("/api/predict", json={"sequence": "".join(f">s{i}\n" + "ACGU" * 300 + "\n" for i in range(20))})
    assert r.status_code == 422 and "per request" in r.text
