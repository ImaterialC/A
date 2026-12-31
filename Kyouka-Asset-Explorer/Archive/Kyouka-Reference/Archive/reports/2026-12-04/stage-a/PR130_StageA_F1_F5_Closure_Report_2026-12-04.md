# PR #130 Follow-Up Report — Closure of Reviewer Findings F1 and F5 (Stage A CDB Raw Acquisition)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)
- **PR:** `#130` (open, unmerged; `merged: False`)
- **Branch:** `fix/cdb-stage-a-raw-acquisition`
- **Date:** 2026-12-04
- **Role:** Implementer (for independent GPT reviewer re-audit & Project Lead Cornelia sign-off)

---

## 1. Git Base, Sync, and Head SHAs

- **Initial local `main` before sync:** `eeafcad1a9266763a8943049242b026a8e6188c6` (clean working tree)
- **Verified pre-edit PR branch base HEAD:** `29fd4acfed82dc2b2608a8a956f32efabdb2b3c1`
  - Confirmed Stage A base present before editing:
    - `src/files/cdb_file.py` (`class CdbFile(AbstractManifestFile)`)
    - `src/cdb_provenance.py` (`write_cdb_provenance_report`)
    - `src/manifests/manifest.py` (`_CDB_RAW_TARGET` and `CdbFile` branch in `_read()`)
- **New exact PR branch HEAD SHA:** `30c67f1498a71934c1c8dbde8cdbc7bcfd0b67a4`
  - `df8a2a7` — `fix: contain malformed CDB manifest rows`
  - `30c67f1` — `test: cover datamine CDB end-to-end`

---

## 2. Finding F1 — Contain malformed CDB rows per-row in `Manifest._read`

### Change Summary
- **File:** `src/manifests/manifest.py` (lines 1–94)
- Added `import logging` and module logger `_LOGGER = logging.getLogger(__name__)` (matching `src/manifests/abstract_manifest.py`).
- Wrapped **only** the `CdbFile(...)` construction branch inside `Manifest._read` in `try ... except ValueError as exc:`:
  - On `ValueError` (e.g., `size <= 0`, invalid non-32-hex field-2 content MD5, empty field-3 pool token, or path-containment rejection), logs a warning (`"Skipping malformed Master Data CDB row in %s (path=%s): %s"`) and executes `continue` to skip only that malformed row instead of aborting `_read()`.
- Left `CdbFile.__init__` strict validation and the ordinary `AssetBundle` branch completely unchanged.

### Regression Test Added
- **File:** `tests/test_cdb_acquisition.py`
- **Test method:** `CdbRawAcquisitionTests.test_malformed_cdb_row_is_skipped_without_dropping_valid_manifest_rows`
  - Builds a `Manifest` containing:
    1. a malformed CDB row `a/masterdata_master_0003.cdb` with size `0`,
    2. a malformed CDB signature row `a/masterdata_master_0004.cdb.sig` with a non-32-hex field-2 MD5 (`not-a-valid-md5`), and
    3. a valid ordinary bundle row `a/sample_bundle.unity3d`.
  - Patches `Manifest.download` to return `"skipped"` and calls `manifest._read()` under `self.assertLogs("src.manifests.manifest", level="WARNING")`.
  - Asserts no exception is raised, only the valid `AssetBundle` is returned, no `CdbFile` is emitted for the malformed rows, and 2 warning logs were emitted.
  - Existing valid-CDB test `test_manifest_rows_create_raw_cdb_and_signature_targets` remains green.

---

## 3. Finding F5 — Confirm `Dataminer.datamine` forwards `cdb_files` end-to-end

### Inspection Verdict
- **File:** `src/dataminer.py` — `Dataminer.datamine` (lines 1675–1746)
- **Verdict:** **`Dataminer.datamine` was already correct; no source change was required.**
- Specifically:
  - When a matching cached `preview` is supplied (`preview is not None and preview.request_key == requested_key`), `resolved = preview` is used directly and `resolved.cdb_files` is passed as `cdb_files=resolved.cdb_files` to `self._run_pipeline(...)`.
  - When resolving fresh, `self.preview_targets(...)` (lines 1438–1451) separates `CdbFile` targets (`[item for item in included if isinstance(item, CdbFile)]`) from `AssetBundle` targets into `preview.cdb_files`, and `datamine()` passes `cdb_files=resolved.cdb_files` into `self._run_pipeline(...)`.

### End-to-End Tests Added
- **File:** `tests/test_cdb_acquisition.py`
- **Test methods:**
  1. `CdbRawAcquisitionTests.test_datamine_fresh_resolution_acquires_cdb_end_to_end`
     - Exercises the fresh-resolution path (`preview=None`) of `Dataminer.datamine(...)` against a `Manifest` containing both `a/masterdata_master_0003.cdb` and `a/sample_bundle.unity3d`, with `PRESETS[0]` filters, `DownloadMode.SKIP_ANY`, `enable_convert=True`, `convert_text=True`, `max_workers=1`, and `HAS_UNITYPY=False`.
     - Asserts `DownloadMode.SKIP_ANY` is overridden to `DownloadMode.SKIP`, `summary.total_targets == 1`, `summary.downloaded == 1`, `summary.skipped == 0`, `summary.failed_downloads == 0`, `summary.converted == 0`, local raw bytes match unchanged, and a provenance JSON is written under `reports/cdb-acquisition/` with `download_status == "downloaded"`, `integrity_status == "verified"`, and matching `actual_local_md5`.
  2. `CdbRawAcquisitionTests.test_datamine_cached_preview_acquires_cdb_end_to_end`
     - Exercises the cached-preview path (`preview=preview`) of `Dataminer.datamine(...)` with `Dataminer.preview_targets` patched to raise `AssertionError` if re-invoked, and with existing local bytes (`"skipped"`).
     - Asserts `DownloadMode.SKIP` override, `summary.total_targets == 1`, `summary.downloaded == 0`, `summary.skipped == 1`, `summary.failed_downloads == 0`, `summary.converted == 0`, raw bytes unchanged, and provenance JSON written under `reports/cdb-acquisition/` with `download_status == "skipped"`, `integrity_status == "verified"`, and matching `actual_local_md5`.

---

## 4. Validation Results

### Local Suite (exact head `30c67f1498a71934c1c8dbde8cdbc7bcfd0b67a4`)
- Focused suite:
  - `python -m unittest tests.test_cdb_acquisition -v` -> `Ran 10 tests in 0.343s — OK`
- CI parity checks:
  - `python -c "import UnityPy; from src.config import HAS_UNITYPY; assert HAS_UNITYPY; print('UnityPy import OK')"` -> `UnityPy import OK` (exit code `0`)
  - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> exit code `0`
  - `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"` -> exit code `0`
  - `python -m unittest discover -s tests -v` -> `Ran 493 tests in 51.915s — OK (skipped=3)`

### Exact-Head GitHub Actions CI (`30c67f1498a71934c1c8dbde8cdbc7bcfd0b67a4`)
Workflow: `.github/workflows/quality.yml` (`Python quality checks`)

- **`pull_request` run ID `47324860635`** — `status: completed`, `conclusion: success`
  - `Validate (ubuntu-latest)` (job `145013284151`): `completed` / `success`
  - `Validate (windows-latest)` (job `145013284566`): `completed` / `success`
- **`push` run ID `47324849378`** — `status: completed`, `conclusion: success`
  - `Validate (ubuntu-latest)` (job `145013247187`): `completed` / `success`
  - `Validate (windows-latest)` (job `145013246679`): `completed` / `success`

> Note: `gh` CLI is not installed in the local shell environment and unauthenticated requests to the GitHub Actions job log download endpoint returned `HTTP 403 Forbidden`, so exact per-OS stdout test counts from the remote CI job logs could not be fetched directly; both OS matrix jobs completed with `conclusion: success` running `.github/workflows/quality.yml`.

---

## 5. Guardrails & Confirmations

- **Version:** Still `1.0.86` in `src/__init__.py` (no version bump performed).
- **Merge / Release status:** PR `#130` remains open and unmerged (`merged: False`); no release performed; `main` untouched.
- **Stage A boundaries:** Intact — no decryption, no CDB reader, no SQLite extraction, no signature verification/generation, no writer/repack, and no `.cdb`/`.sig` routing through UnityPy.
- **Diff scope:** Minimal diff across `src/manifests/manifest.py` (+21/-9) and `tests/test_cdb_acquisition.py` (+136); English comments/strings only.

**Status:** Ready for GPT reviewer re-audit of F1/F5 closure and subsequent Project Lead sign-off.
