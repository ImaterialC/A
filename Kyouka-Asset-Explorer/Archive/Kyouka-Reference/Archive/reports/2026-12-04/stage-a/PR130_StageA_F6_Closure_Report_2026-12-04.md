# PR #130 Follow-Up Report — Closure of Reviewer Finding F6 (CDB Retry from the Failed Tab)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)
- **PR:** `#130` (open, unmerged; `merged: False`)
- **Branch:** `fix/cdb-stage-a-raw-acquisition`
- **Date:** 2026-12-04
- **Role:** Implementer (for independent GPT reviewer re-audit & Project Lead Cornelia sign-off)

---

## 1. Git Base, Sync, and Head SHAs

- **Verified pre-edit PR branch base HEAD (after F1/F5):** `30c67f1498a71934c1c8dbde8cdbc7bcfd0b67a4`
  - Confirmed clean working tree and F1/F5 presence before editing:
    - `src/manifests/manifest.py`: `CdbFile` branch in `_read()` wrapped in `try/except ValueError` with `_LOGGER.warning(...)` + `continue`
    - `tests/test_cdb_acquisition.py`: `test_malformed_cdb_row_is_skipped_without_dropping_valid_manifest_rows`, `test_datamine_fresh_resolution_acquires_cdb_end_to_end`, and `test_datamine_cached_preview_acquires_cdb_end_to_end`
- **New exact PR branch HEAD SHA:** `0a0e70625361511f7da21a77d1fa1fcffd067158`
  - `f091be7` — `fix: retry failed Master Data CDB downloads via the verified acquisition path`
  - `0a0e706` — `test: cover CDB retry from the failed-task queue`

---

## 2. Finding F6 — Investigation Verdict & Implementation

### Investigation Verdict
Inspection of `Dataminer.retry_failed` (`src/dataminer.py`, lines 1748–2189) and `src/gui.py` (`_start_retry_failed`, lines 7821–7843) established:
1. `Dataminer.retry_failed` **already** had a `kind == "cdb"` branch inside `cdn_download_groups` (`failure_stage == "download"`, lines 1901–1912) that reconstructed `CdbFile(...)` and passed `cdb_files=cdb_files` into `self._run_pipeline(...)` alongside `bundles`, `sounds`, and `movies`.
2. `self._run_pipeline` already enforces all Stage A CDB guarantees on retry:
   - Overrides `DownloadMode.SKIP_ANY` to `DownloadMode.SKIP` so `CdbFile.download` -> `AbstractManifestFile.download` -> `RobustDownloader.download` verifies exact `size` and field-2 `content_md5`;
   - Excludes `kind == "cdb"` from `ready_targets` (no Stage 2 conversion, no UnityPy, no `BundleContentIndex`, no `AssetInventory`);
   - Writes the atomic SHA-256 provenance report under `reports/cdb-acquisition/`;
   - Resolves successfully downloaded/skipped CDB records via `_save_failed_records` (`resolved_download_records`) while preserving still-failing ones.
3. For `failure_stage == "conversion"`, `retry_failed` already skips and logs unsupported kinds via `if kind not in {"asset_bundle", "sound", "movie"}:` (lines 1967–1973), so conversion-stage `"cdb"` records are defensively skipped without conversion.
4. **Gap found & fixed:** In `retry_failed` lines 1901–1912, `CdbFile(...)` construction and `int(record.get("truth_version") or self.version)` had **no `try/except`** and no `bool` guards on `size` / `truth_version`. Any single malformed or legacy `kind == "cdb"` record in `failed_tasks.json` (e.g., `size <= 0`, non-32-hex `content_md5`, empty `hash`, invalid `truth_version`, or path traversal) would raise an unhandled `ValueError`/`TypeError`/`OverflowError` and crash the entire `retry_failed()` run, preventing other valid queued records from being retried.
5. Additionally, there were zero CDB retry tests in `tests/test_cdb_acquisition.py`.

### Code Change Summary
- **File:** `src/dataminer.py` (lines 1901–1929)
- Wrapped `kind == "cdb"` target reconstruction in `try ... except (ValueError, KeyError, TypeError, OverflowError) as exc:` with `bool` guards for `size` and `truth_version`:
  - On exception, logs a warning (`"[RETRY] Skipping unretryable CDB record %s: %s"`) and `continue`s, leaving the malformed record untouched in the queue while continuing to rebuild and retry valid records in the batch via `self._run_pipeline(...)`.
- Left `CdbFile` validation and `asset_bundle` / `sound` / `movie` retry behavior completely unchanged.

---

## 3. Regression Tests Added

- **File:** `tests/test_cdb_acquisition.py`
- Added three tests covering CDB retry end-to-end:
  1. `test_retry_failed_reacquires_cdb_and_resolves_record`
     - Seeds `failed_tasks.json` with a `kind="cdb"`, `failure_stage="download"` record; calls `Dataminer.retry_failed(settings=..., callbacks=..., cancel_event=...)` with `DownloadMode.SKIP_ANY` and `enable_convert=True`.
     - Asserts `CdbFile` is reconstructed with full provenance, `DownloadMode.SKIP` is enforced, `summary.total_targets == 1`, `summary.downloaded == 1`, `summary.failed_downloads == 0`, `summary.converted == 0`, raw bytes are unchanged, a provenance JSON exists under `reports/cdb-acquisition/` with `integrity_status == "verified"`, and the CDB record is resolved/removed from `failed_tasks.json`.
  2. `test_retry_failed_skips_unreconstructable_cdb_record_without_crashing`
     - Seeds `failed_tasks.json` with a malformed CDB record (`size: 0`, `content_md5: "not-a-valid-md5"`) alongside a valid `asset_bundle` record.
     - Asserts `retry_failed()` does not raise, logs a warning skipping the unretryable CDB record, keeps the malformed CDB record queued in `failed_tasks.json`, and still retries and resolves the valid `asset_bundle` record (`summary.downloaded == 1`).
  3. `test_retry_failed_cdb_never_dispatches_unitypy_or_conversion`
     - Seeds `failed_tasks.json` with a valid `kind="cdb"` download record and a defensive `kind="cdb"` conversion-stage record; runs `retry_failed()` with `HAS_UNITYPY=False` and `UnityPy.load` / `AssetBundle.extract_matching` patched to raise `AssertionError`.
     - Asserts `converted == 0`, `failed_converts == 0`, the download CDB record is retried/verified without touching UnityPy, and the conversion-stage `"cdb"` record logs `Unsupported CDN conversion kind 'cdb'` and remains queued.

---

## 4. Validation Results

### Local Suite (exact head `0a0e70625361511f7da21a77d1fa1fcffd067158`)
- Focused suite:
  - `python -m unittest tests.test_cdb_acquisition -v` -> `Ran 13 tests in 1.023s — OK`
- CI parity checks:
  - `python -c "import UnityPy; from src.config import HAS_UNITYPY; assert HAS_UNITYPY; print('UnityPy import OK')"` -> `UnityPy import OK` (exit code `0`)
  - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> exit code `0`
  - `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"` -> exit code `0`
  - `python -m unittest discover -s tests -v` -> `Ran 496 tests in 47.387s — OK (skipped=3)`

### Exact-Head GitHub Actions CI (`0a0e70625361511f7da21a77d1fa1fcffd067158`)
Workflow: `.github/workflows/quality.yml` (`Python quality checks`)

- **`pull_request` run ID `47326956582`** — `status: completed`, `conclusion: success`
  - `Validate (ubuntu-latest)` (job `145020457318`): `completed` / `success` (Actions UI: `succeeded ... in 24s`)
  - `Validate (windows-latest)` (job `145020456537`): `completed` / `success` (Actions UI: `succeeded ... in 1m 36s`)
- **`push` run ID `47326950855`** — `status: completed`, `conclusion: success`
  - `Validate (ubuntu-latest)` (job `145020436620`): `completed` / `success`
  - `Validate (windows-latest)` (job `145020437356`): `completed` / `success`

> **Log visibility note:** `gh` CLI is not installed locally, the unauthenticated GitHub Actions job-log API returns `HTTP 403 Forbidden`, and the GitHub Actions web UI requires signing in (`Sign in to view logs` shown on both job pages; step logs are not expandable while logged out). Therefore exact per-OS remote test pass/skip counts could not be read from the remote job logs; both OS jobs completed with `conclusion: success` running `.github/workflows/quality.yml` against exact head `0a0e70625361511f7da21a77d1fa1fcffd067158`.

---

## 5. Guardrails & Confirmations

- **Version:** Still `1.0.86` in `src/__init__.py` (no version bump performed).
- **Merge / Release status:** PR `#130` remains open and unmerged (`merged: False`); no release performed; `main` / PR `#129` untouched.
- **Other-kind retry behavior:** `asset_bundle`, `sound`, `movie`, and local conversion retry paths remain unchanged.
- **Stage A boundaries:** Intact — no decryption, no CDB reader, no SQLite extraction, no signature verification/generation, no writer/repack, and no `.cdb`/`.sig` routing through UnityPy.
- **Diff scope:** Minimal diff across `src/dataminer.py` (+27/-10) and `tests/test_cdb_acquisition.py` (+260/-1); English comments/strings only.

**Status:** Ready for GPT reviewer re-audit of F6 closure and subsequent Project Lead sign-off.
