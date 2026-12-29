# AUD-004: Independent software-quality audit (application, API, engine, exports, install, tests)

- Reviewer: Agent 11 (software quality auditor), 2026-10-16. I formed these findings before reading any developer
  conclusions or the other audits (AUD-005/006 exist; I did not open them).
- Scope: `src/rnakf/**`, `app/frontend/*`, `tests/**`, `pyproject.toml`, `environment.yml`, `README.md`, `Dockerfile`,
  `docs/user_guide/README.md`, `docs/reproducibility/`. Live server: http://127.0.0.1:8765 (not stopped).
- The code changed while I worked: `server.py`, `pipeline.py` (18:19) and `ensembles/clustering.py` (18:12, sparse
  matrices) were edited, and the server was restarted once. Line numbers below are for the files as of 18:20 local time.
- I changed no project source. Probe scripts and their raw outputs are in `agents/11_software_quality/`:
  `probe_api.py` (live API), `probe_local.py` + `probe_local_output.txt` (in-process; covers cases that would hang the
  shared server), `probe_concurrency.py` + `probe_concurrency_output.txt`, `probe_kinetic_flood.py`,
  `probe_rate_bounds.py`, `perf_predict.py` + `perf_3000_output.txt`, `debug_centroid.py`, `scan_centroid_bug.py`.
- Evidence labels: **measured** = I ran it and saw the result; **code** = found by reading code, not run;
  **uncertain** = plausible, not confirmed.

## 1. Test suite

`.env\python.exe -m pytest -q`: **65 passed** at the start of the audit and **76 passed** at the end, after the
developer added tests (measured). There is one warning: Starlette deprecates `httpx` in its TestClient.
`tests/performance/`, `tests/regression/` and `tests/security/` exist but are **empty**. DIRECTIVE section 7 asks for
these categories. No test covers the defects below.

## 2. Defects, ranked by severity

### Critical

**C1. Kinetic jobs with a measured rate outside 0.3-6 kb/min never finish. Each one permanently takes a worker
process (measured).**
- Code: `kinetics/timing.py:55-66`. `sample_rates` draws a truncated lognormal by rejection inside
  `while len(out) < n_draws` with fixed bounds `rate_bounds_kb_min=(0.3, 6.0)` (`timing.py:33`). A measured rate gets
  `sigma_ln=0.1` (`prediction/kinetic_mode.py`, `scenarios()`). The API accepts `rate_kb_min` in (0.05, 20]
  (`api/server.py:179`).
- Repro: `probe_rate_bounds.py 20` loops until it is killed. Via the API (`probe_local.py`),
  `POST /api/kinetic {"sequence": <62 nt>, "rate_kb_min": 20}` and the same with `0.06` were both still `running` after
  30 s. The worker processes left behind by my killed test parent kept spinning at 100% CPU for over 55 minutes until
  I terminated them. Two such jobs fill `ProcessPoolExecutor(max_workers=2)` (`server.py:169`). Four make every later
  submission return 503 (`server.py:240`). Nothing recovers this short of restarting the server, because a running
  future cannot be cancelled and jobs have no timeout.
- Related scientific defect (measured): measured rates near the bounds are silently distorted. A requested 7 kb/min
  comes out with a sampled median of 5.81 (max 6.00). A requested 0.25 kb/min comes out at 0.309 (min 0.300). Yet the
  output labels the rate "measured (user supplied)".
- Fix: do not truncate user-measured rates, or truncate around the measured value. Clip the API range to the bounds
  until then. Cap the rejection loop and raise `ValueError` when it fails. Add a per-job wall-clock timeout, and kill
  and recreate the pool on timeout or on `BrokenProcessPool`.

**C2. The current clustering code crashes `predict()` on some long sequences (measured; regression added at 18:12).**
- Code: `ensembles/clustering.py:147-148`. `freq = Xc.mean(axis=0)` on the new float32 **sparse** matrix computes
  `sum * (1/n)` in float32, so an exact 50% tie becomes 0.50000006. Two conflicting pairs then both pass `freq > 0.5`,
  and `db_from_pairs` writes an invalid centroid. `bp_distance` raises `ValueError: unbalanced brackets`
  (`clustering.py:117`). The API would turn this into an HTTP 500.
- Repro: `perf_predict.py 3000 1000` (random 3000-nt sequence, `random.seed(0)`, seed 1) fails on 2 of 2 runs with the
  current code. The same input succeeded at 164.6 s with the earlier dense code. `debug_centroid.py` isolates the
  failing cluster: k=3, cluster of 20 samples, max frequency 1.0000001, and nucleotides 170-179 used by two pairs.
  It did not trigger in 90 random sequences of 100-600 nt (`scan_centroid_bug.py`), so it is rare but deterministic.
  The running server still has the old dense code loaded, so it will appear on the next restart.
- Fix: compute integer counts and use the strict majority `2*count > size`, as in `_centroid`. Add a regression test
  with an exact 50/50 cluster.

### High

**H1. Same-seed results are not reproducible under concurrent requests (measured).**
- `RNA.init_rand(seed)` sets ViennaRNA's process-global RNG (`folding/thermo.py:115`, `folding/pseudoknot.py:245`).
  `/api/predict` runs up to 4 predictions concurrently in the threadpool (`server.py:23`). Another thread's draws
  interleave between `init_rand` and `pbacktrack`.
- Repro (`probe_concurrency.py`): six 400-nt sequences with seed 5. Serial and 6-way-concurrent results were identical
  for 4 of the 6 sequences and **differed for 2** (cluster centroids, sizes, top structures). A serial repeat was
  identical. The run metadata records the same seed in both cases, so a user cannot tell.
- Fix: serialize the init_rand-to-pbacktrack section with a process-wide lock (or set `_slots` to 1). Better, run
  predictions in worker processes, which also fixes H2.

**H2. Heavy predictions block the whole server; there is no server-side time limit (measured).**
- During 5 concurrent 2000-nt predictions, `/api/health` latency had a median of 0.007 s and a **maximum of 97.6 s**.
  ViennaRNA calls hold the GIL, so the 4 "slots" give no parallelism and starve the event loop and all other requests.
- Single-prediction cost (measured; the machine was shared with a 14-worker benchmark, so times are upper-bound-ish):
  - 1000 nt: 6.9 s, 171 MB peak working set.
  - 3000 nt / 1000 samples: 165 s, 967 MB.
  - 3000 nt / 5000 samples: 268-309 s, 1.2-2.6 GB.
- One request may hold 20 records x 3000 nt (`inputs.py` `max_records=20`), which is 1.5-2 hours of CPU with no
  timeout. In an earlier run, a 3000-nt request exceeded my 900 s client timeout.
- The README and user guide document no resource figures, although DIRECTIVE section 7 asks for "resource docs".
- Fix: run predictions in a process pool with a per-request timeout. Limit the total nucleotides per request
  (e.g. 20 x 3000 is far too much). Scale the allowed `n_samples` with length. Document time and memory per length.

**H3. Non-finite values reach JSON and return bare HTTP 500 (measured).**
- `temperature: NaN` passes `Field(ge=0, le=100)` (`server.py:32`). Pydantic accepts NaN/Infinity in JSON bodies.
  The result then holds NaN and Starlette's `allow_nan=False` raises. Response: `500 Internal Server Error`.
- Reactivity `inf` in constrained mode: 500. `parse_reactivities` accepts `inf`; only NaN is filtered
  (`inputs.py:83-89`).
- Kinetic `intron_half_lives_min=nan` or `inf`, or `pauses="10:inf"`: the job finishes, but `/api/jobs/{id}` returns
  500 because the result holds NaN or inf (`server.py:_floats`; the check `x <= 0` lets NaN through).
- Fix: use `allow_inf_nan=False` on every float field. Reject non-finite values in `_floats`, `parse_reactivities` and
  pause parsing. Add an exception handler that returns a JSON error instead of a bare 500.

### Medium

**M1. Exports break for any non-ASCII FASTA name (measured).** `>序列` predicts fine, but every export, including the
bundle, returns 422 "malformed result for export: 'latin-1' codec can't encode...". The name filter
`c.isalnum()` (`server.py:~151`) keeps Unicode letters, and HTTP headers are latin-1. Fix: filter on ASCII only, or
add RFC 5987 `filename*=UTF-8''...`.

**M2. Tampered results or results from another version: export is not validated (measured).**
- `result.input` as a string gives a 500 (AttributeError, from `.get` at the name line, which is outside the `try`).
- A too-short `per_nucleotide` array gives a 500 (IndexError is not in the caught tuple, `server.py:159`).
- An MFE structure longer than the sequence gives **200** and a silently truncated CT. `formats.to_ct` (`formats.py:26-34`)
  never checks `len(structure) == len(sequence)`.
- A name with embedded newlines writes extra FASTA records into `input.fasta` and `structure.vienna`.
- The bundle README says "MODEL PREDICTIONS" and copies whatever metadata the client posted. Nothing ties an export to
  a server run. There is no checksum or signature, and the server does not re-run anything.
- Fix: validate the posted result with a pydantic schema (lengths, alphabet, balanced structures of length n). Catch
  `Exception` and return 422. Better, keep results server-side by `run_id`, or add an HMAC so exports are traceable.

**M3. A dead process pool is never recovered; Windows workers are orphaned (code + measured).** If a worker crashes,
`ProcessPoolExecutor` becomes `BrokenProcessPool` and every `/api/kinetic` call returns 500 until restart
(`server.py:169`, `submit_kinetic`). When the parent process dies, Windows spawn workers keep running hung jobs.
I observed 2 orphans at 100% CPU (C1). Results of up to 50 jobs stay in memory, with no TTL. The cap check
`running >= 4` is not atomic. In a 12-way parallel flood it held (4 accepted, 8 got 503; measured), but it races in
principle. Fix: add a lock around submit, a TTL on jobs, and code that rebuilds the pool after a crash or timeout.

**M4. Installs are fragile outside an editable install on the developer machine (code).**
- On Linux/macOS, `conda env create -p .env` puts the interpreter at `.env/bin/python`. The README's `.env/python`
  commands (`README.md` Install/Run/Test) fail there.
- The frontend and the calibration map are found via `Path(__file__).parents[3]` (`server.py:22`,
  `ensembles/calibration.py:14`), and neither is package data. A non-editable `pip install .` silently serves no UI and
  drops the calibrated view, because the existence checks just skip them.
- `pyproject.toml` asks for `ViennaRNA>=2.6` while the documented results use 2.7.2. `environment.yml` is unpinned
  apart from python and ViennaRNA. It omits `drtransformer` (used by `scripts/benchmarks/*`, present in
  `docs/reproducibility/pip_freeze.txt` and in the `Dockerfile`).
- The lock files `docs/reproducibility/conda_explicit.txt` (win-64 only) and `pip_freeze.txt` (holds conda `file://`
  build paths, so it cannot be installed with pip) are not mentioned in the README.
- The `Dockerfile` is marked UNTESTED and binds 0.0.0.0 with no authentication.
- Fix: correct the per-OS commands. Ship `app/frontend` and `models/release` as package data, or make the paths
  configurable. Pin `ViennaRNA==2.7.2`. Add a `pip install -r requirements.lock` route, and add drtransformer to the
  environment or document it as optional.

### Low

- L1 (measured). The comment rule in `parse_reactivities` does not work. The filter checks the unstripped line
  (`inputs.py:77`), and the one-value-per-nucleotide branch re-splits the raw text (`inputs.py:102`). A `# header` line
  gives "got 64 reactivity values for ... 62". Per-value data laid out as two values per line is misread as
  `position value` pairs. Negative reactivities (e.g. -5) are accepted. ViennaRNA probably treats them as missing
  (uncertain), but they count as "observed" in the coverage warning (`pipeline.py`).
- L2 (uncertain). ViennaRNA printed `[ERROR] backtracking failed for qm 2` while still returning exactly 1000 samples
  for the 3000-nt case. If failed backtracks come back as partial structures rather than being dropped, the samples are
  silently biased. ISS-002 is marked "fixed", but the top-up only handles *missing* samples. `pk_ensemble` does no
  top-up at all (`pseudoknot.py:245-247`). This needs checking with the ViennaRNA return semantics.
- L3 (measured, transient). For about 20 minutes, the running server reported `model_version: thermo-baseline-0.1`
  while the code said 0.2, because the server ran stale code. Version stamps are only as good as the restart
  discipline. Consider recording a source hash or git commit in `run.software`.
- L4 (code). The kinetic results have no server-side export or bundle. `/api/export` rejects `rnakf.kinetic/1`, and
  the UI only downloads raw JSON (`kinetic.js:77`). DIRECTIVE section 8 asks for a downloadable bundle for every
  prediction.
- L5 (code). There is a stray `q.ps` (ViennaRNA PostScript) at the repository root. The kinetic UI inserts
  `t.structure` into `innerHTML` without `esc` (`kinetic.js:106-107`). The data is server-generated today, so this is
  not exploitable, but it is inconsistent.

## 3. Checks that passed (measured)

- Malformed JSON, wrong types, empty input, IUPAC/Unicode letters, FASTA with empty or header-only records, more than
  20 records, length 3001, out-of-range ints, reversed/zero intervals: all return clean 422 messages. Unicode
  whitespace is stripped correctly. Length-1 input and a footprint longer than the sequence return 200.
- `/static` path traversal (`../`, `%2e%2e`, `%2f`, `%5c`, backslash) gives 404 in every case. `/static/demo/../index.html`
  normalises inside the mount.
- Export consistency for a 62-nt result:
  - CT pairs equal the dot-bracket pairs.
  - CT header length is correct, with 0/n+1 neighbour conventions.
  - The Vienna MFE line matches.
  - The nucleotide CSV has n rows whose values equal the JSON.
  - The bundle contains all 10 files, and its `prediction.json` equals the API result.
- Run metadata carries the run id, timestamp, rnakf/ViennaRNA/python versions, config, seed and warnings. A serial
  repeat with the same seed is identical.
- Frontend: text from the server goes through `esc()` in `app.js`. The `?kresult=` loader is limited by a regex to
  `/static/demo/*.json`.

## 4. Recommended order of fixes

C1 (rate bounds, job timeout and pool recovery), then C2 (majority threshold, with a test), then H3 (finite-value
validation), H1 (RNG lock), H2 (process-isolated predictions with a timeout and total-nt limits), then M1, M2, M4.
Add a test for each item to `tests/regression/` and `tests/security/`, and a time and memory smoke test to
`tests/performance/`.
