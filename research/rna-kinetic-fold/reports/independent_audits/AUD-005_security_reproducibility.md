# AUD-005: Security, licensing and reproducibility audit

- Auditor: Agent 12 (security and reproducibility), independent review
- Date: 2026-10-16. Repo state: HEAD `8222485` (18:00:17). The project was still being changed while this audit ran.
- Scope: DIRECTIVE §4.3 (provenance), §7 (software), §12 (integrity); `agents/12_security_and_reproducibility/AGENT.md`.
- Method: static reading of the code, in-process API probes (FastAPI TestClient, no network), checksum recomputation,
  git history and file-mtime analysis, and one bit-for-bit re-run (E-010). No project data was sent to any external
  service. Sealed hold-out files were **hashed only**; their values were never parsed or printed.
- Audit scripts (all new, under `agents/12_security_and_reproducibility/scripts/`): `verify_checksums.py`,
  `determinism_check.py`, `api_probe.py`, `rng_concurrency_check.py`, `rerun_E010.py` (a copy of
  `scripts/validation/fluoride_pk_timing.py` whose output path points to `agents/12_.../repro_E010/`).
- Evidence classes: **[M]** measured or verified by this audit; **[I]** inferred from code or documents; **[U]** uncertain or not verified.

## Summary table (ranked by severity)

| # | Severity | Finding | Location |
|---|---|---|---|
| 1 | **High** | Pre-registration integrity: amendment 2 says no pseudoknot predictor had been scored on benchmark data, but the committed E-008 quick-smoke **had already scored them** before the model was changed | `reports/validation/benchmark_preregistration_v3_dev.md:46-47`; `experiments/E-008_loop_loop/quick_smoke/scores.csv` (commit `ec81f0c` 17:32:29, before `e0030b8` 17:46:41) |
| 2 | **High** | The auto-resume task runs an unattended agent every hour with `bypassPermissions`. There is no tool allowlist, no turn or budget cap, and no sandbox. Its inputs include untrusted downloaded text, and the script it runs can be edited by that same agent | `scripts/autoresume.ps1:37`; scheduled task `rnakf-autoresume` |
| 3 | Medium | The auto-resume activity guard ignores `data/`, `logs/`, `agents/`, `literature/`, `models/`, `figures/` and `docs/`, so it can start while downloads or compute jobs are running | `scripts/autoresume.ps1:23-25` |
| 4 | Medium | API DoS: one valid request (3000 nt, 5000 samples) took **394 s** [M]. In another run it tried to allocate **4.06 GiB** and failed with an exception [M]. Up to 20 records per request, 4 slots, no time limit, no body-size limit | `src/rnakf/api/server.py:30,33,44,100-105`; `src/rnakf/ensembles/clustering.py:71` |
| 5 | Medium | Run provenance is incomplete. `run_info.json` hard-codes `prereg = v2` even for v3-dev and E-008 runs. There is no git commit, timestamp, seed or data hash, and it stores an absolute user path | `scripts/benchmarks/run_cotrans_benchmark_v2.py:283-285` |
| 6 | Medium | The experiment registry is incomplete: E-005 (both the aborted and the v0.2 runs), E-008 and E-009 are missing, although their folders or pre-registration exist | `state/experiment_registry.csv` |
| 7 | Medium | Licence compliance: ViennaRNA's licence requires credit, but README, docs and UI do not cite it. The project has no LICENSE. The calibration map is derived from data whose licence is unclear (an AGPL relabel on the mirror) | `README.md`, `pyproject.toml`, `models/release/calibration_v1.json` |
| 8 | Medium | Pre-registration timestamps are self-asserted: local git only, no remote, no signing or external timestamp. The hold-out seal is procedural only (files are writable, and SHA256SUMS is git-ignored) | `.gitignore:7`; `git remote -v` is empty |
| 9 | Low | Dockerfile binds 0.0.0.0 with no authentication, runs as root, and leaves most dependencies unpinned | `Dockerfile:4,12` |
| 10 | Low | `environment.yml` is unpinned (only python and ViennaRNA are pinned) and leaves out `drtransformer` | `environment.yml` |
| 11 | Low | DrTransformer subprocess failures are silently swallowed (`except ...: pass`; return code not checked). Comparator columns can go missing without any trace | `scripts/benchmarks/run_cotrans_benchmark_v2.py:161-171,176-188`; `run_drtransformer_benchmark.py:52-54` |
| 12 | Low | `logs/*.log` is tracked, and `logs/autoresume_session.log` (full headless session output) is not git-ignored | `.gitignore` |
| 13 | Low | `tests/security/` is empty, although DIRECTIVE §7 requires it | `tests/security/` |
| 14 | Low | Frontend defence in depth: no CSP or `X-Content-Type-Options` header. Some server values go into `innerHTML` unescaped. No XSS is exploitable today | `app/frontend/app.js` (e.g. 268, 301-314), `kinetic.js:119` |
| 15 | Info | `RNA.init_rand` is process-global, so seeded sampling under the threaded server could interleave. Not observed in 10/10 trials | `src/rnakf/folding/thermo.py:115`, `pseudoknot.py:245` |
| 16 | Info | Stray tracked file `q.ps` (ViennaRNA PostScript plot) at the repo root | `q.ps` |

Checks that passed are listed in §4.

---

## 1. Integrity of pre-registration (finding 1, High) [M]

Timeline from `git log` and file modification times:

| Time | Event |
|---|---|
| 17:27:33 | `86dc9f5`: v3-dev **Amendment 1** pre-registers E-008 (P1pk_pkiss primary; decision rule uses fluoride, ZTP, yxjA (+) and SRP (−)) |
| 17:32:06 | `experiments/E-008_loop_loop/quick_smoke/scores.csv` written: **P1pk_pkiss and Kpk_pkiss Spearman/AUROC against real benchmark reactivities**, 21 rows each, in groups CBAG4P (12), fluoride_Bce (12), SRP_Eco (12), yxjA_Bsu (4), ZTP_Cbe (2) |
| 17:32:29 | `ec81f0c` commits these scores |
| 17:46:41 | `e0030b8`: model corrections (pKiss unpaired term, footprint exclusion, nested-duplicate filter) plus **Amendment 2**, titled "still BEFORE any pseudoknot-aware predictor was scored on benchmark data … (no benchmark data were inspected)" |

So the pKiss predictor was changed after its scores existed for the exact groups the decision rule uses. The change may
well have been prompted only by AUD-006, as stated. Still, the claim "BEFORE any … scored" is contradicted by the
committed record, and "no benchmark data were inspected" cannot be verified. Under DIRECTIVE §12 (no silent changes;
disclose test-set reuse) this must be disclosed.
**Fix:** (a) Correct the Amendment 2 wording. State that a quick smoke run (`ec81f0c`) computed P1pk/Kpk scores on
the 5 groups before the corrections, and say whether anyone looked at them. (b) Treat E-008 as development-set evidence
(not confirmatory), or confirm it only on the sealed hold-out. (c) In the runner, block scoring a pre-registered
contrast (or label it `smoke_not_confirmatory`) unless a frozen pre-registration hash is supplied. For smoke tests, use
synthetic data or a disjoint split.

Other pre-registration checks were consistent [M]:
- **v1 → E-002:** pre-registration commit `2067188` at 16:06:25. Frozen outputs `run_info.json` at 16:18 with wall time
  375 s, so the run started at about 16:12. `v1_prereg_frozen/SHA256SUMS.txt`: **8/8 OK**.
- **v2 → E-004:** `a6bd218` at 16:30:15. E-004 `scores.csv` at 16:33:55 with wall time 133 s, so it started at about 16:31:42.
- **v3-dev → E-007:** `0941e58` at 17:12:33. E-007 `scores.csv` at 17:18:06 with wall time 277 s, so it started at
  about 17:13:29. The quick smoke ran at 17:13:10.
- **E-009:** pre-registration `adc2742` at 17:59:14. `GSE149018_processed_data_files.tar.gz` was still downloading at
  18:05 (size still growing), so the values could not have been read before the pre-registration.
- **Reflog** (35 entries): no amend, rebase or reset. Author dates equal committer dates and are monotonic.
- Caveat: file mtimes and local commit dates can be edited. See finding 8.

## 2. Auto-resume scheduled task (findings 2, 3, 12) [M/I]

Configuration [M] (`schtasks /Query /XML`):
- Hourly trigger. `LogonType=InteractiveToken`, so it runs only while the user is logged on. No `RunLevel=Highest`,
  so it gets the UAC-filtered token. The user is a member of Administrators.
- `MultipleInstancesPolicy=IgnoreNew`. `ExecutionTimeLimit` is 72 h. The action is
  `powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File …\autoresume.ps1`.

The script launches `claude.exe -p <prompt> --permission-mode bypassPermissions` (`autoresume.ps1:37`).

Risks:
1. **Prompt injection with full permissions and no human present.** The session reads files that came from outside:
   Hugging Face dataset cards (`data/raw/hf_multimolecule_*/README.md`), GEO readmes, literature pages and RDAT comments.
   It may also fetch the web. With `bypassPermissions` and no allowlist, any injected instruction can run shell commands,
   delete or overwrite data (the only copies of raw data live under the git-ignored `data/raw/`), or make network calls.
   Nobody reviews this before it acts.
2. **Self-modifying persistence.** `scripts/autoresume.ps1` sits in the working tree that the unattended agent may edit.
   Whatever it contains runs again every hour with `ExecutionPolicy Bypass`.
3. **No caps.** There is no `--max-turns`, no budget limit, and no limit on attempts. Only `state/COMPLETE` stops it.
   A session that never writes COMPLETE keeps consuming usage every hour, and each session can run up to 72 h.
4. **Guard blind spots (finding 3).** The activity check (`autoresume.ps1:23-25`) watches only `src, app, scripts, state,
   reports, experiments, tests`. During this audit, 4.8 GB (`GSE149018`) and 3.2 GB (`hg19.fa`) downloads were writing
   into `data/raw/`, and benchmark logs were writing into `logs/`. Neither would stop a new session from starting on top
   of them. The result could be two agents writing `state/` and committing at the same time.
5. **Lock race (minor).** The check-then-write on `logs/autoresume.lock` is not atomic. A reused PID can block resumption
   (fails safe). `IgnoreNew` limits the impact.
6. **Logs (finding 12).** `logs/autoresume_session.log` holds the full transcripts of headless sessions, and `logs/*.log`
   is not ignored. A routine `git add -A` would commit it, along with any paths, tokens or tool output that ends up in it.

Fixes (in priority order):
- Replace `bypassPermissions` with an explicit `--allowedTools` allowlist (e.g. Read/Edit/Write limited to the repo,
  `Bash(git:*)`, `Bash(.env/python.exe:*)`), and deny network fetches and `Remove-Item`/`rm -rf`. Add `--max-turns`
  and a usage or budget cap.
- Run the task from a copy of the script outside the repo (e.g. `%LOCALAPPDATA%\rnakf\autoresume.ps1`), made read-only
  to the agent. Verify the script's hash before each run.
- Add a maximum number of resumes (e.g. stop after N runs without a new commit) and a kill-switch file checked each hour.
- Extend the activity guard to cover the whole repo except `.git/` and `.env/`, plus a check for running
  `python.exe`/`DrTransformer.exe` processes.
- Create the lock atomically (`New-Item -ItemType File` fails if it exists) and write a start timestamp. Treat locks
  older than 72 h as stale.
- Add `logs/autoresume_session.log` (or all of `logs/`) to `.gitignore`, and scan for secrets before committing.
- Keep raw data that is the only copy outside the agent's reach, or back it up (DIRECTIVE §12: "never overwrite only copy of data").

## 3. Web app / API (findings 4, 9, 14, 15) [M]

Probes (`api_probe.py`, in-process):

| Probe | Result |
|---|---|
| `text/plain` cross-site "simple" POST to `/api/predict` (CSRF) | 422. FastAPI rejects non-JSON content types, so a drive-by page cannot trigger computation |
| CORS preflight from `http://evil.example` | 405, no `Access-Control-Allow-Origin` (no CORS middleware; same-origin only) |
| `/static/../src/...`, `/static/%2e%2e/%2e%2e/DIRECTIVE.md` | 404 (Starlette `StaticFiles` blocks path traversal) |
| FASTA name `a<img src=x onerror=alert(1)>` | Name is cut at the first space (`a<img`) and returned raw. The UI escapes it (`app.js` `esc()` on record names and warnings), so it is **not exploitable** |
| Error echo `>x<script>` with an invalid base | 422 JSON. The UI shows errors with `textContent`, so this is safe |
| Export with malformed result / header injection in name | 422. `Content-Disposition` name is filtered to `[A-Za-z0-9-_]` (`server.py:128`) |
| 3001 nt | 422 (limit enforced) |
| **1 × 3000 nt, n_samples = 5000** | **200 after 394 s** of CPU. An earlier run of the same size raised `_ArrayMemoryError: Unable to allocate 4.06 GiB (4932 × 221051 float32)` in `clustering.py:71` (server returned 500 / exception) |

The `?kresult=` loader (`app.js:62-65`) accepts only `/static/demo/<[\w.-]+>.json`. The pattern allows no slashes, no
scheme and no other host, so it is **safe**. No `eval`, `new Function` or `document.write` appears in the frontend.

DoS (finding 4): A worst-case request is 20 records × 3000 nt × 5000 samples (`server.py:30,33`), roughly 2 h of CPU
and several GiB of RAM. Four slots (`server.py:23`) let a single local client tie up the machine. The threadpool threads
wait up to 30 s for a slot. Request bodies have no size limit (`ExportIn.result: dict`, `server.py:44`): a body of
several GB is parsed fully before validation. Kinetic jobs cannot be cancelled. The `running >= 4` check
(`server.py:215`) is not locked (minor race). Job results can be read by anyone who knows the 48-bit job ID, which is
acceptable for a local-only app. `str(exc)` is returned to the client (`server.py:236`), a minor information leak.
**Fixes:** cap total work per request (Σ length × n_samples), e.g. reduce `n_samples` above 1000 nt. Bound clustering
memory: the 4932 × 221051 dense matrix comes from n_samples × n_candidate_pairs, so use sparse or subsampled features.
Add a body-size middleware (e.g. 2 MB). Add per-prediction time limits by running predictions in the process pool with
a timeout. Return generic 500 messages.

Exposure: README and CLAUDE.md start uvicorn without `--host`, so it binds to 127.0.0.1 (good). `Dockerfile:12` binds
`0.0.0.0`, runs as root and has no authentication (finding 9). Add a non-root `USER`, document "local only" or put an
authenticating reverse proxy in front, and pin dependencies (`Dockerfile:4` leaves numpy, scipy, pandas, fastapi etc.
unpinned). The Dockerfile has not been tested (stated in its header).

Defence in depth (finding 14): add response headers `Content-Security-Policy: default-src 'self'; script-src 'self';
style-src 'self' 'unsafe-inline'` (the code uses inline `style=`) and `X-Content-Type-Options: nosniff`. Escape or
`textContent` the remaining server values that go into `innerHTML`: dot-bracket strings `app.js:301-314`,
`kinetic.js:119`, `seqnav` `app.js:268`. These are server-generated or validated `ACGU` today, but a future "load result
JSON" feature would make them injectable. Download filenames use the raw `input.name` (`app.js` `saveSVG`,
`kinetic.js:73`). Browsers sanitise these, but the name should be cleaned the same way as `server.py:128`.

Concurrency and RNG (finding 15): `RNA.init_rand(seed)` followed by `fc.pbacktrack` is two calls on a process-global RNG.
With up to 4 threads predicting at once, the API's promise that the same seed gives the same result could break if a
thread switch lands between the two calls. In `rng_concurrency_check.py` (two concurrent samplers, 10 trials) all 10
matched the serial reference, so the risk is theoretical. Fix: hold a module-level `threading.Lock` around
`init_rand` and `pbacktrack`, or run predictions in processes.

Subprocess use [I]: DrTransformer is invoked with argument lists (no `shell=True`). The executable path is fixed
(`.env/Scripts/DrTransformer.exe`), stdin is a generated sequence, and cwd is a fresh `TemporaryDirectory` with
timeouts of 600/1800 s. There is no injection surface. `pickle` is only written (`run_cotrans_benchmark.py:197-199`)
and never loaded. No `eval`, `exec`, `yaml.load` or `os.system` appears in `src/` or `scripts/`. The one
`subprocess.run([sys.executable, "-c", code])` in `tests/scientific/test_kinetic_engine.py:93` uses a constant string.

## 4. Reproducibility (findings 5, 6, 10, 11, 13; passes)

Passes [M]:
- **Sealed hold-out integrity:** `data/raw/holdout_sealed/SHA256SUMS.txt` **29/29 OK**, no unlisted files. The hashes
  also match the tracked `state/data_manifest.csv`, first committed in `b5187ba` at 16:48:23, about 11 min after
  download at 16:37 and 8 min after the SUMS file at 16:40. No code in `src/`, `scripts/`, `tests/` or `agents/`
  references `holdout_sealed`. Tier B (same RNAs as development, DMS instead of BzCN) is disclosed as "not
  RNA-independent" in `reports/data/holdout_sealed_README.md`. No file-name or hash overlap with `rmdb_cotrans` [M].
- **Development data:** `data/raw/rmdb_cotrans/SHA256SUMS.txt` **100/100 OK**. `state/data_manifest.csv` **54/54 rows
  OK**. `data/benchmarks/cotrans_probing_v2/SHA256SUMS.txt` 2/2 OK.
- Not yet in a manifest when checked (downloads in progress): `data/raw/GSE149018/GSE149018_processed_data_files.tar.gz`.
  `hg19` gained a SHA256SUMS at 17:58, and the manifest lines were added in `adc2742`. Re-verify both once the downloads finish.
- **Determinism:** the existing cross-`PYTHONHASHSEED` test passes. Independently, `determinism_check.py` ran the full
  prediction pipeline (`predict`, 98 nt, 500 samples, seed 7) under `PYTHONHASHSEED` 0, 1 and 98765. Outputs were
  **identical** (33 275 bytes each, after removing run ID and timing fields).
- **Bit-identical re-run:** E-010 (`rerun_E010.py`, 99 s) reproduced `pk1_vs_length.csv` and `summary.json`
  **byte-for-byte** at HEAD.
- **Lock files:** `docs/reproducibility/pip_freeze.txt` matches the installed `.env` exactly (no diff), including
  `drtransformer==1.0` and `ViennaRNA==2.7.2`. `conda_explicit.txt` is present (win-64).

Gaps:
- **Finding 5:** `run_cotrans_benchmark_v2.py:283` writes `"prereg": "reports/validation/benchmark_preregistration_v2.md"`
  for every run, so the E-007 (v3-dev) and E-008 (amendment 1/2) `run_info.json` files name the wrong pre-registration.
  `run_info` also lacks the git commit or dirty flag, a UTC timestamp, the seeds, and a SHA-256 of the input data. It
  stores an absolute Windows path (`<home>\...`), which leaks the username and does not work on other machines.
  **Fix:** add `--prereg` (required) and record `git rev-parse HEAD`, `git status --porcelain` emptiness, timestamp,
  seeds and `sha256(profiles.csv.gz)`, with paths relative to the repo.
- **Finding 6:** `state/experiment_registry.csv` lists E-001 to E-004, E-006, E-007 and E-010. Missing:
  **E-005** (folders `E-005_sensitivity_ABORTED_engine_v0.1`, `E-005_sensitivity_v02`; DIRECTIVE §12 says to keep failed
  experiments, which includes registering them), **E-008** (`E-008_loop_loop/quick_smoke`) and **E-009**
  (pre-registration committed). Add the rows, with status `aborted`, `smoke-only` or `pre-registered`.
- **Finding 10:** `environment.yml` pins only `python=3.11` and `ViennaRNA==2.7.2` and does not list `drtransformer`, which
  the benchmarks need. Point the recreate instructions at `conda_explicit.txt` + `pip_freeze.txt` (already exact), or pin
  versions in `environment.yml`. `pyproject.toml` allows `ViennaRNA>=2.6`, but results depend on 2.7.2 energy parameters
  and behaviour.
- **Finding 11:** DrTransformer failures and timeouts are swallowed. Record per-series comparator status
  (`ok`/`timeout`/`missing_log`/`rc != 0`) in `series_runtime.csv`, and check `returncode`.
- **Finding 13:** add security tests: path traversal, oversized body, the `kresult` regex, FASTA name escaping
  (frontend snapshot or DOM test), non-JSON content type, and per-request work limits.

## 5. Dependencies and licences (finding 7) [M/I/U]

| Component | Licence (evidence) | Use here | Assessment |
|---|---|---|---|
| ViennaRNA 2.7.2 | Custom "Disclaimer and Copyright" [M] (`.env/Lib/site-packages/viennarna-2.7.2.dist-info/licenses/COPYING`): research, educational and commercial use allowed if (1) it is not redistributed **for any fee** other than media costs, (2) **proper credit** is given to the authors and the Institute for Theoretical Chemistry, Univ. Vienna. Commercial products: contact the authors. `naview.c` has its own copyright | Core engine. Bundled into the (untested) Docker image | Not OSI-approved. **Credit is missing:** the README mentions "ViennaRNA 2.7.2", but no citation (Lorenz et al. 2011, doi:10.1186/1748-7188-6-26) appears in README, docs, UI or exports (grep [M]). **Fix:** add a citation and credit line to the README, the methods, the UI footer and the bundle metadata. If a fee-charging redistribution ever happens (paid image or SaaS bundle), get permission. |
| DrTransformer 1.0 | MIT (wheel classifier and LICENSE file) [M] | Benchmark comparator via subprocess, not redistributed | Compatible. Cite Badelt et al. (not cited in README or methods [M]). |
| FastAPI 0.143.2 / Starlette 1.8.0 / uvicorn 0.54.0 / pydantic 2.14.1 / numpy / scipy / pandas / scikit-learn / matplotlib | MIT / BSD (well known) [I] | Runtime | No conflicts. `httpx` triggers a Starlette deprecation warning in TestClient (cosmetic). |
| rnakf itself | **No LICENSE file. `pyproject.toml` has no `license`** [M] | – | All rights reserved by default, so others cannot reuse it. Choose a licence compatible with the ViennaRNA terms (e.g. MIT or BSD for rnakf code plus a note that ViennaRNA has separate terms) and add a `THIRD_PARTY_NOTICES`. |
| CoFold-like (`agents/04_.../scripts/cofold_like.py`) | Original CoFold "CC BY-NC-ND (tools)" per `reports/literature/existing_methods_matrix.csv:3` [I] | Re-implementation of the published formula `s(d)=α·e^(−d/τ)+1−α` through ViennaRNA soft-constraint callbacks. No CoFold code copied (inspected [M]). CoFold source is not in the repo or git [M] | Low risk: a published algorithm and its parameters (α, τ) are not protected expression. The re-implementation was written after reading `fold.c`, so it is not clean-room. Keep the "CoFold-like (re-implemented, not validated against the binary)" label and the citation (Proctor & Meyer 2013, doi:10.1093/nar/gkt174). Do not commit the downloaded CoFold source (ND forbids sharing modified copies). Note that CoFold is itself a modified ViennaRNA 2.0.4, so the ViennaRNA terms also apply to it [U]. |
| `src/rnakf/folding/pseudoknot.py:5-39` | Parameter values copied from pKiss/fold-grammars and HotKnots 2.4 data files. Both are GPL-3 according to the project's own table (`reports/modeling/loop_loop_interactions_assessment.md:47-48`) [U, not re-verified offline] | About 20 numeric constants with a cited source. No GPL code copied | Low risk: a small set of published numeric parameters are facts or scientific results, not copyrightable expression. DP03 and DP09 values are also published in Dirks & Pierce 2003 (doi:10.1002/jcc.10296) and Andronescu et al. 2010 (doi:10.1261/rna.1689910). GPL obligations come from copying code, not facts. **Recommendation:** cite the papers as the primary source of the values (in addition to the files), keep the "values copied from" note, and do not copy any GPL code (e.g. `paramsPK.cpp` logic) without adopting GPL. [U] Jurisdictions with database rights (EU) protect substantial extraction of a database; ~20 values is not substantial. |
| RMDB entries (dev + sealed) | CC0 1.0 (manifest, citing rmdb.stanford.edu/about) [I] | Benchmark; derived profiles committed (`data/benchmarks/cotrans_probing_v*/profiles.csv.gz`) | OK to redistribute. Cite Szyjka & Strobel / Strobel lab works. |
| GEO series (GSE41323/4, GSE57116, GSM13387xx, GSE84722, GSE117840, GSE149018, GSE95567) | "GEO public; no explicit license" [I] | Raw data in git-ignored `data/raw` | Usual NCBI terms: no restriction from NCBI, but submitters may hold rights. Do not redistribute raw files; citing the source papers is enough. OK as handled. |
| HF `multimolecule/*` mirrors (archiveII, bpRNA-new, bpRNA-spot, Rivas, RNAStrAlign) | Mirror cards say **AGPL-3.0**, a third-party relabel. Originals: bpRNA-new Zenodo 4430150 CC-BY-4.0; others unclear [I] (manifest) | Evaluation (E-003) and **E-006 calibration map shipped in `models/release/calibration_v1.json`** (via bpRNA TR0) | Committed outputs contain IDs and scores only, no sequences (checked [M]). The calibration map is a statistical summary, low risk. Still, use the original-source files and terms (Zenodo or sparks-lab, bpRNA-1m) as the provenance record, not the AGPL mirror, and state this in `models/release/` metadata [U]. |
| SPOT-RNA bpRNA / PDB sets (Dropbox) | "No explicit licence" (manifest). PDB data CC0 | E-003 / E-006 | Same as above: do not redistribute; cite Singh et al. 2019. |
| hg19 / GENCODE v19 | UCSC/GENCODE public [I] | E-009 coordinates | Fine. Record the source URL and checksum (now in manifest `adc2742`). |

Secrets [M]: a regex scan of all 339 tracked files and the full `git log -p` (API keys, `sk-`, `ghp_`, `hf_`, AKIA,
`password=`, bearer) found **no secrets**. The commit author email is the user's own (expected). No git remote is configured.

## 6. Unresolved questions

1. Were the E-008 quick-smoke P1pk scores looked at before Amendment 2? Only the author can answer this. The record
   shows they existed.
2. Licences of fold-grammars and HotKnots 2.4 were not re-verified offline (the project records them as GPL-3).
3. ViennaRNA "commercial product" clause: does any planned distribution (hosted web service) count? Ask the TBI authors
   if it ever becomes commercial.
4. Original licence terms for ArchiveII, RNAStrAlign and Rivas are unclear (the mirror relabels them AGPL).
5. Should the hold-out seal be anchored externally (push a tag with the SUMS hash to a private remote, or use
   OpenTimestamps) before unsealing? Recommended. Today the only anchor is local git.

## 7. Reproduce this audit

```
.env\python.exe -I agents\12_security_and_reproducibility\scripts\verify_checksums.py
.env\python.exe agents\12_security_and_reproducibility\scripts\determinism_check.py
.env\python.exe agents\12_security_and_reproducibility\scripts\api_probe.py 3000 5000   # ~7 min, up to ~4 GiB RAM
.env\python.exe agents\12_security_and_reproducibility\scripts\rng_concurrency_check.py
.env\python.exe agents\12_security_and_reproducibility\scripts\rerun_E010.py            # then compare repro_E010\ to experiments\E-010_fluoride_pk_timing\
sha256sum -c experiments/E-002_cotrans_benchmark/v1_prereg_frozen/SHA256SUMS.txt          # run from repo root
```
