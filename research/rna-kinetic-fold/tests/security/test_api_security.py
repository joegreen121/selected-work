"""Basic API security regression tests (AUD-005)."""
from fastapi.testclient import TestClient

from rnakf.api.server import app

client = TestClient(app)


def test_security_headers():
    r = client.get("/")
    assert "default-src 'self'" in r.headers.get("Content-Security-Policy", "")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"


def test_static_path_traversal_blocked():
    for p in ("/static/../../src/rnakf/api/server.py", "/static/%2e%2e/%2e%2e/README.md"):
        assert client.get(p).status_code in (400, 404)


def test_script_in_name_is_returned_as_data_not_rendered():
    fasta = ">x<script>alert(1)</script>" + chr(10) + "GGGGAAAACCCC"
    r = client.post("/api/predict", json={"sequence": fasta, "n_samples": 50})
    assert r.status_code == 200
    # the API returns JSON (escaped by the frontend's esc()); content type must be JSON, never HTML
    assert r.headers["content-type"].startswith("application/json")


def test_export_rejects_foreign_payload():
    assert client.post("/api/export", json={"result": {"schema": "evil"}, "format": "json"}).status_code == 422


def test_non_finite_and_odd_names():
    assert client.post("/api/predict", content='{"sequence": "GGGGAAAACCCC", "temperature": NaN}',
                       headers={"Content-Type": "application/json"}).status_code == 422
    assert client.post("/api/predict", json={"sequence": "GGGGAAAACCCC", "mode": "constrained",
                                             "reactivities": "inf " * 12}).status_code == 422
    assert client.post("/api/kinetic", json={"sequence": "GGGGAAAACCCCAAAA", "pauses": "5:inf"}).status_code == 422
    r = client.post("/api/predict", json={"sequence": ">naïve_ünïcode" + chr(10) + "GGGGAAAACCCC", "n_samples": 50})
    res = r.json()["results"][0]
    for fmt in ("bundle", "vienna", "fasta"):
        assert client.post("/api/export", json={"result": res, "format": fmt}).status_code == 200
    bad = dict(res, mfe=dict(res["mfe"], structure=res["mfe"]["structure"] + "."))
    assert client.post("/api/export", json={"result": bad, "format": "ct_mfe"}).status_code == 422
