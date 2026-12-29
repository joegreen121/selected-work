"""FastAPI backend: JSON API + static web UI.

Run: python -m uvicorn rnakf.api.server:app --port 8765
"""
from __future__ import annotations

import math
import threading
from pathlib import Path
from typing import Literal

import RNA
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from .. import __version__
from ..export import formats
from ..prediction.inputs import MAX_LENGTH, InputError, parse_fasta, parse_intervals, parse_reactivities
from ..prediction.pipeline import MODEL_VERSION, PredictionRequest, predict

import os  # noqa: E402
FRONTEND = Path(os.environ.get("RNAKF_HOME", Path(__file__).resolve().parents[3])) / "app" / "frontend"
_slots = threading.BoundedSemaphore(4)  # cap concurrent CPU-heavy predictions

app = FastAPI(title="rnakf", version=__version__,
              description="RNA secondary-structure ensemble prediction with exploratory kinetic scenarios (research software).")


class PredictIn(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)  # NaN/inf rejected with 422 (AUD-004 H3)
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
    polymerase_footprint_nt: int = Field(0, ge=0, le=40)
    loop_loop: bool = Field(False, description="exploratory loop-loop scoring (failed benchmark E-008)")


class ExportIn(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)  # NaN/inf rejected with 422 (AUD-004 H3)
    result: dict
    format: Literal["vienna", "ct_mfe", "ct_mea", "json", "nucleotides_csv", "bpp_csv", "alternatives_csv",
                    "fasta", "bundle"]


WORK_BUDGET = 1_500_000  # length x samples per record (AUD-005: unbounded requests took minutes / GBs)
MAX_TOTAL_NT = 20_000
LOOP_LOOP_MAX_NT = 600


def _build_requests(body: PredictIn) -> list[PredictionRequest]:
    records = parse_fasta(body.sequence)
    total = sum(len(r.sequence) for r in records)
    if total > MAX_TOTAL_NT:
        raise InputError(f"request contains {total} nt in total; the limit is {MAX_TOTAL_NT} nt per request")
    for rec in records:
        if len(rec.sequence) * body.n_samples > WORK_BUDGET:
            raise InputError(f"{rec.name}: {len(rec.sequence)} nt x {body.n_samples} samples exceeds the work budget; "
                             f"use at most {WORK_BUDGET // len(rec.sequence)} samples for this length")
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
            polymerase_footprint_nt=body.polymerase_footprint_nt,
            loop_loop=body.loop_loop and len(rec.sequence) <= LOOP_LOOP_MAX_NT,
            exons=parse_intervals(body.exons, n, "exon") if body.exons else [],
            introns=parse_intervals(body.introns, n, "intron") if body.introns else [],
            warnings=list(rec.warnings)))
    return reqs


@app.middleware("http")
async def _security_headers(request, call_next):
    resp = await call_next(request)
    resp.headers["Content-Security-Policy"] = ("default-src 'self'; img-src 'self' data: blob:; style-src 'self'; "
                                               "script-src 'self'; object-src 'none'; frame-ancestors 'none'")
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


from fastapi.exceptions import RequestValidationError  # noqa: E402


@app.exception_handler(RequestValidationError)
async def _validation_error(_req, exc: RequestValidationError):
    # do not echo raw inputs (NaN/inf are not JSON-serialisable, AUD-004 H3)
    msgs = [f"{'.'.join(str(x) for x in e.get('loc', []))}: {e.get('msg', 'invalid')}" for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "; ".join(msgs)})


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
        {"id": "constrained", "label": "Experimentally constrained (SHAPE reactivities, Deigan pseudo-energy; not benchmarked)", "available": True},
        {"id": "kinetic_scenario", "label": "Kinetic scenario explorer (simulated; exploratory)", "available": True,
         "endpoint": "/api/kinetic", "max_length": MAX_KINETIC_LENGTH, "validation_note": VALIDATION_NOTE},
    ]


@app.post("/api/predict")
def predict_endpoint(body: PredictIn):
    """Runs in a separate process pool with a time limit so heavy jobs cannot block the server and ViennaRNA's
    global RNG is never shared between concurrent requests (AUD-004 H1/H2)."""
    reqs = _build_requests(body)
    if not _slots.acquire(timeout=30):
        raise HTTPException(503, "server busy; retry shortly")
    try:
        futs = [_get_pred_pool().submit(predict, r) for r in reqs]
        results = []
        for f in futs:
            try:
                results.append(f.result(timeout=PRED_TIMEOUT_S))
            except _cf.TimeoutError as e:
                raise HTTPException(504, f"prediction exceeded {PRED_TIMEOUT_S} s; use fewer samples or a shorter "
                                         "sequence") from e
            except _cf.process.BrokenProcessPool as e:
                _reset_pred_pool()
                raise HTTPException(503, "prediction worker crashed; please retry") from e
            except ValueError as e:
                raise HTTPException(422, str(e)) from e
    finally:
        _slots.release()
    return {"results": results}


import concurrent.futures as _cf  # noqa: E402
import concurrent.futures.process  # noqa: E402,F401

PRED_TIMEOUT_S = 900
_pred_pool = None


def _get_pred_pool():
    global _pred_pool
    if _pred_pool is None:
        _pred_pool = _cf.ProcessPoolExecutor(max_workers=3)
    return _pred_pool


def _reset_pred_pool():
    global _pred_pool
    try:
        if _pred_pool is not None:
            _pred_pool.shutdown(wait=False, cancel_futures=True)
    finally:
        _pred_pool = None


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
    name = "".join(c for c in str(r.get("input", {}).get("name", "rnakf")) if (c.isascii() and c.isalnum()) or c in "-_")[:40] or "rnakf"
    seq_ = str(r.get("input", {}).get("sequence", ""))
    for key in ("mfe", "mea", "centroid"):
        st = str((r.get(key) or {}).get("structure", ""))
        if st and len(st) != len(seq_):
            raise HTTPException(422, f"malformed result: {key} structure length does not match the sequence")
    try:
        if body.format == "bundle":
            return Response(formats.bundle_zip(r), media_type="application/zip",
                            headers={"Content-Disposition": f'attachment; filename="{name}_rnakf_results.zip"'})
        fn, mt, fname = _EXPORTS[body.format]
        return Response(fn(r), media_type=mt,
                        headers={"Content-Disposition": f'attachment; filename="{name}_{fname}"'})
    except (KeyError, TypeError, ValueError) as e:
        raise HTTPException(422, f"malformed result for export: {e}") from e


# ---------------------------------------------------------------- kinetic scenario jobs (exploratory mode)
import concurrent.futures as _cf  # noqa: E402
import uuid as _uuid  # noqa: E402

from ..prediction.kinetic_mode import MAX_KINETIC_LENGTH, VALIDATION_NOTE, KineticRequest, predict_kinetic  # noqa: E402

_pool = _cf.ProcessPoolExecutor(max_workers=2)
_jobs: dict[str, _cf.Future] = {}
MAX_JOBS = 50


class KineticIn(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)  # NaN/inf rejected with 422 (AUD-004 H3)
    sequence: str = Field(..., max_length=20_000)
    introns: str | None = Field(None, max_length=2000)
    intron_half_lives_min: str | None = Field(None, max_length=2000, description="comma list; blank = prior")
    intron_retention: str | None = Field(None, max_length=2000)
    rate_kb_min: float | None = Field(None, gt=0.05, le=20)
    rate_multiplier: float = Field(1.0, gt=0.05, le=5)
    pauses: str | None = Field(None, max_length=2000, description="pos:seconds, comma separated")
    exit_offset_nt: int = Field(15, ge=0, le=30)
    min_splice_distance_nt: int = Field(26, ge=0, le=2000)
    n_draws: int = Field(3, ge=1, le=8)
    seed: int = Field(1, ge=0, le=2**31 - 1)
    label: str = Field("scenario", max_length=60)
    kinetics_source: str | None = Field(None, max_length=300, description="citation/accession if kinetic values are measured")


def _floats(text: str | None, n: int, what: str, allow_blank=True):
    if not text or not text.strip():
        return []
    out = []
    for tok in text.split(","):
        tok = tok.strip()
        if tok == "" and allow_blank:
            out.append(None)
            continue
        try:
            v = float(tok)
        except ValueError as e:
            raise InputError(f"{what}: {tok!r} is not a number") from e
        if not math.isfinite(v):
            raise InputError(f"{what}: {tok!r} is not finite")
        out.append(v)
    if len(out) > n:
        raise InputError(f"{what}: {len(out)} values for {n} introns")
    return out


def _kinetic_request(body: KineticIn) -> KineticRequest:
    recs = parse_fasta(body.sequence, max_records=1, max_length=MAX_KINETIC_LENGTH)
    rec = recs[0]
    n = len(rec.sequence)
    introns = parse_intervals(body.introns, n, "intron") if body.introns else []
    th = _floats(body.intron_half_lives_min, len(introns), "intron half-lives")
    if any(x is not None and x <= 0 for x in th):
        raise InputError("intron half-lives must be > 0 minutes")
    ret = [x or 0.0 for x in _floats(body.intron_retention, len(introns), "retention probabilities")]
    if any(not 0 <= x <= 1 for x in ret):
        raise InputError("retention probabilities must be in [0, 1]")
    pauses = []
    for tok in (body.pauses or "").split(","):
        if tok.strip():
            try:
                pos, sec = tok.split(":")
                pauses.append((int(pos), float(sec)))
                if not math.isfinite(pauses[-1][1]):
                    raise ValueError("non-finite pause")
            except ValueError as e:
                raise InputError(f"pause {tok!r}: use position:seconds") from e
            if not 1 <= pauses[-1][0] <= n or pauses[-1][1] < 0:
                raise InputError(f"pause {tok!r} outside sequence or negative")
    return KineticRequest(sequence=rec.sequence, name=rec.name, introns=introns, intron_half_lives_min=th,
                          intron_retention=ret, rate_kb_min=body.rate_kb_min, rate_multiplier=body.rate_multiplier,
                          pauses=pauses, exit_offset_nt=body.exit_offset_nt,
                          min_splice_distance_nt=body.min_splice_distance_nt, n_draws=body.n_draws, seed=body.seed,
                          label=body.label, kinetics_source=body.kinetics_source, warnings=list(rec.warnings))


@app.post("/api/kinetic")
def submit_kinetic(body: KineticIn):
    req = _kinetic_request(body)
    running = sum(1 for f in _jobs.values() if not f.done())
    if running >= 4:
        raise HTTPException(503, "too many kinetic jobs running; retry later")
    if len(_jobs) >= MAX_JOBS:
        for k in [k for k, f in _jobs.items() if f.done()][: len(_jobs) - MAX_JOBS + 1]:
            _jobs.pop(k)
    jid = _uuid.uuid4().hex[:12]
    global _pool
    try:
        _jobs[jid] = _pool.submit(predict_kinetic, req)
    except (_cf.process.BrokenProcessPool, RuntimeError):
        _pool = _cf.ProcessPoolExecutor(max_workers=2)  # recover a crashed pool (AUD-004)
        _jobs[jid] = _pool.submit(predict_kinetic, req)
    return {"job_id": jid, "status": "queued", "validation_note": VALIDATION_NOTE}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    f = _jobs.get(job_id)
    if f is None:
        raise HTTPException(404, "unknown job id")
    if not f.done():
        return {"job_id": job_id, "status": "running"}
    exc = f.exception()
    if exc is not None:
        return JSONResponse(status_code=422 if isinstance(exc, ValueError) else 500,
                            content={"job_id": job_id, "status": "failed", "detail": str(exc)})
    return {"job_id": job_id, "status": "done", "result": f.result()}


if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

    @app.get("/")
    def index():
        return FileResponse(FRONTEND / "index.html")
