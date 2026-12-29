"""FastAPI backend: JSON API + static web UI.

Run: python -m uvicorn rnakf.api.server:app --port 8765
"""
from __future__ import annotations

import threading
from pathlib import Path
from typing import Literal

import RNA
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .. import __version__
from ..export import formats
from ..prediction.inputs import MAX_LENGTH, InputError, parse_fasta, parse_intervals, parse_reactivities
from ..prediction.pipeline import MODEL_VERSION, PredictionRequest, predict

FRONTEND = Path(__file__).resolve().parents[3] / "app" / "frontend"
_slots = threading.BoundedSemaphore(4)  # cap concurrent CPU-heavy predictions

app = FastAPI(title="rnakf", version=__version__,
              description="Kinetics-aware RNA secondary-structure ensemble prediction (research software).")


class PredictIn(BaseModel):
    sequence: str = Field(..., description="Raw sequence or FASTA (up to 20 records)", max_length=200_000)
    mode: Literal["baseline", "constrained"] = "baseline"
    temperature: float = Field(37.0, ge=0, le=100)
    n_samples: int = Field(1000, ge=50, le=5000)
    seed: int = Field(1, ge=0, le=2**31 - 1)
    max_clusters: int = Field(6, ge=1, le=12)
    reactivities: str | None = Field(None, max_length=500_000)
    reactivity_source: str | None = Field(None, max_length=500)
    exons: str | None = Field(None, max_length=5000)
    introns: str | None = Field(None, max_length=5000)


class ExportIn(BaseModel):
    result: dict
    format: Literal["vienna", "ct_mfe", "ct_mea", "json", "nucleotides_csv", "bpp_csv", "alternatives_csv",
                    "fasta", "bundle"]


def _build_requests(body: PredictIn) -> list[PredictionRequest]:
    records = parse_fasta(body.sequence)
    if len(records) > 1 and (body.reactivities or body.exons or body.introns):
        raise InputError("annotations and reactivities are only supported for a single sequence")
    reqs = []
    for rec in records:
        n = len(rec.sequence)
        reac = parse_reactivities(body.reactivities, n) if body.reactivities and body.reactivities.strip() else None
        if body.mode == "constrained" and reac is None:
            raise InputError("experimentally constrained mode requires probing reactivities")
        reqs.append(PredictionRequest(
            sequence=rec.sequence, name=rec.name, mode=body.mode, temperature=body.temperature,
            n_samples=body.n_samples, seed=body.seed, max_clusters=body.max_clusters,
            reactivities=reac, reactivity_source=body.reactivity_source,
            exons=parse_intervals(body.exons, n, "exon") if body.exons else [],
            introns=parse_intervals(body.introns, n, "intron") if body.introns else [],
            warnings=list(rec.warnings)))
    return reqs


@app.exception_handler(InputError)
async def _input_error(_req, exc: InputError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/version")
def version():
    return {"rnakf": __version__, "model_version": MODEL_VERSION, "ViennaRNA": RNA.__version__,
            "max_length": MAX_LENGTH}


@app.get("/api/modes")
def modes():
    """Only modes that are implemented and tested are listed."""
    return [
        {"id": "baseline", "label": "Sequence-only thermodynamic baseline", "available": True},
        {"id": "constrained", "label": "Experimentally constrained (SHAPE/DMS-like reactivities)", "available": True},
    ]


@app.post("/api/predict")
def predict_endpoint(body: PredictIn):
    reqs = _build_requests(body)
    if not _slots.acquire(timeout=30):
        raise HTTPException(503, "server busy; retry shortly")
    try:
        results = [predict(r) for r in reqs]
    finally:
        _slots.release()
    return {"results": results}


_EXPORTS = {
    "vienna": (lambda r: formats.to_vienna(r), "text/plain", "structure.vienna"),
    "ct_mfe": (lambda r: formats.to_ct(r["input"]["sequence"], r["mfe"]["structure"], r["input"]["name"],
                                       r["mfe"]["energy"]), "text/plain", "mfe.ct"),
    "ct_mea": (lambda r: formats.to_ct(r["input"]["sequence"], r["mea"]["structure"], r["input"]["name"],
                                       r["mea"]["energy"]), "text/plain", "mea.ct"),
    "json": (formats.to_json, "application/json", "prediction.json"),
    "nucleotides_csv": (formats.nucleotide_csv, "text/csv", "nucleotides.csv"),
    "bpp_csv": (formats.bpp_csv, "text/csv", "bpp.csv"),
    "alternatives_csv": (formats.alternatives_csv, "text/csv", "alternatives.csv"),
    "fasta": (formats.to_fasta, "text/plain", "input.fasta"),
}


@app.post("/api/export")
def export(body: ExportIn):
    r = body.result
    if r.get("schema") != "rnakf.prediction/1":
        raise HTTPException(422, "not an rnakf prediction result")
    name = "".join(c for c in str(r.get("input", {}).get("name", "rnakf")) if c.isalnum() or c in "-_")[:40] or "rnakf"
    try:
        if body.format == "bundle":
            return Response(formats.bundle_zip(r), media_type="application/zip",
                            headers={"Content-Disposition": f'attachment; filename="{name}_rnakf_results.zip"'})
        fn, mt, fname = _EXPORTS[body.format]
        return Response(fn(r), media_type=mt,
                        headers={"Content-Disposition": f'attachment; filename="{name}_{fname}"'})
    except (KeyError, TypeError, ValueError) as e:
        raise HTTPException(422, f"malformed result for export: {e}") from e


if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

    @app.get("/")
    def index():
        return FileResponse(FRONTEND / "index.html")
