# Implementation Plan — Delta Update G-07 CDB/Signature Isolation & Batch Fault Resilience (`v1.0.137`)

**Date:** 2026-12-24  
**Author:** Lead Web AI  
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`  
**Verified Baseline:** `main` @ `2bb1661fd32aec85c643ddac1e0c7cc7794491d9` (`v1.0.136`, PR `#191` merged, 0 open PRs)  
**Target Branch:** `fix/delta-update-cdb-g07-isolation`  
**Target Version:** `1.0.137` (version/doc bump deferred to Chores Agent after Smart Agent coding & real-program verification)

---

## 1. Incident & Verified Root Cause

### Observed Live Failure (`v1.0.136`, Windows, `TruthVersion 10071910`)
- User ran **Delta Update** after updating Master DB to `10071910` (`Master DB: OK (0003.cdb, partial/GCM)`).
- Batch 1 (`other`, `29,409` targets) completed cleanly at `11:52:05` (`DL: 265 | SKIP: 29144 | FAIL DL: 0 | CONV: 9 | FAIL CONV: 0`, `94.64%`).
- Immediately at `11:52:06`, Batch 2 (`changed_targets`) aborted with:
  ```text
  [ERROR] Use the Master Data (CDB) panel for CDB and signature files.
  ```
- Because Batch 2 raised an uncaught `ValueError` inside `KyoukaAssetExplorerApp._download_delta_selection()`, `resolve_delta_targets()` was never reached—leaving all `29,409` already-completed targets unresolved in `.kyouka_delta_state.json`.

### Source-Verified Defect Chain (`main` @ `2bb1661f`)
1. **`src/manifests/manifest.py` (`Manifest._read()`):** Parses `masterdata_assetmanifest` entries matching `_CDB_RAW_TARGET` (`^masterdata_master_.*\.cdb(?:\.sig)?$`) as `CdbFile` instances alongside `AssetBundle` instances in `manifest.files`.
2. **`src/delta_update.py` (`build_manifest_targets()`):** Maps every entry in a `Manifest` object unconditionally to `kind = "asset_bundle"` using `kind_by_manifest = {"Manifest": "asset_bundle", ...}` without checking `isinstance(item, CdbFile)` or `.cdb`/`.sig` suffixes. As a result, `masterdata_master_0003.cdb`, `masterdata_master_0004.cdb`, and `masterdata_master_0004.cdb.sig` enter `DeltaPlan` and `.kyouka_delta_state.json` disguised as `asset_bundle` targets.
3. **`src/delta_update.py` (`prepare_delta_plan()` & `DeltaPlan.select()`):** Diffs those disguised CDB/sig targets (`added`/`changed`), persists them in `.kyouka_delta_state.json` (`manifest_targets` and `pending_targets`), and returns them from `DeltaPlan.select()` because `target.kind == "asset_bundle"`.
4. **`src/dataminer.py` (`download_cdn_assets()`) & `src/download_handoff.py` (`validate_queue_match()`):** Since PR `#168` (`v1.0.115`, `G-07` enforcement), `download_cdn_assets()` validates every incoming match with `validate_queue_match(match)` before starting downloads, which calls `is_cdb_or_sig_match(match)` and raises `ValueError("Use the Master Data (CDB) panel for CDB and signature files.")`.
5. **`src/gui.py` (`_download_delta_selection()`):**
   - Sends `other` (`reason != "changed"`) to `dm.download_cdn_assets(...)` first, then `changed_targets` (`reason == "changed"`) second.
   - Pre-declares telemetry denominators (`plan_dl`, `plan_proc`) over `selected` before running.
   - Only calls `resolve_delta_targets()` after both batches return normally; an exception in Batch 2 discards Batch 1's resolution progress.

---

## 2. Design Goals & Hard Invariants

1. **Strict `G-07` Isolation (Non-Negotiable):**
   - `.cdb` and `.sig` files (and any `CdbFile` / `kind == "cdb"` entries) MUST NEVER enter `Dataminer.download_cdn_assets()`, UnityPy inspection, or standard Delta downloads.
   - Master DB updates remain exclusively owned by `DatabaseUpdater` (already executed at the start of `_start_delta_update()`) and raw CDB/sig acquisition remains exclusively owned by the dedicated Master Data (CDB) panel.
2. **Legacy `.kyouka_delta_state.json` Self-Healing (Zero Manual Editing Required):**
   - Users upgrading from `<= v1.0.136` already have `.cdb` and `.sig` entries persisted inside `.kyouka_delta_state.json` (`manifest_targets` and `pending_targets`).
   - Loading and updating legacy state must cleanly filter out CDB/sig entries without:
     - crashing `_load_state()` (preserve fail-closed behavior for genuinely corrupt JSON / wrong schema / malformed field types),
     - falsely counting stripped legacy CDB/sig entries as CDN `removed_count` in `diff_manifest_targets()`, or
     - losing any unrelated pending non-CDB targets, pending Master DB records, or pending translation rows.
3. **Defense-in-Depth Across All Layers:**
   - Exclude CDB/sig targets at discovery (`build_manifest_targets`), state planning (`prepare_delta_plan`), selection (`DeltaPlan.select`), and GUI dispatch (`_download_delta_selection` before telemetry plan computation and batch calls).
4. **Truthful Telemetry & Partial-Batch Progress Preservation:**
   - Telemetry denominators (`plan_dl`, `plan_proc`) in `_download_delta_selection()` must only count non-CDB targets actually eligible for Delta download (never inflating denominators with omitted CDB/sig targets).
   - If Batch 1 (`other`) succeeds cleanly and Batch 2 (`changed_targets`) subsequently raises an unexpected error, Batch 1's proven satisfied (and non-excluded) targets should still be resolved cleanly in `.kyouka_delta_state.json` without breaking single-call `resolve_delta_targets()` expectations on normal two-batch runs, and without ever resolving failed, cancelled, or content-filtered targets.
5. **Backward Compatibility & Hygiene:**
   - Preserve existing public signatures and return types (`build_manifest_targets() -> list[ManifestTarget]`, `prepare_delta_plan() -> DeltaPlan`, `resolve_delta_targets() -> int`).
   - Preserve existing test contracts (including `tests/test_gui_settings_and_presets.py` asserting `resolve_delta_targets` is called once on a clean two-batch run).
   - Zero raw Japanese characters in all touched source files, tests, warnings, and logs.

---

## 3. Detailed Component Plan

### A. Shared CDB/Signature Target Predicate (`src/delta_update.py` reusing `src/download_handoff.py`)
- Reuse `is_cdb_or_sig_path` from `src/download_handoff.py` (verified no circular import: `download_handoff.py` does not import `delta_update.py`), or a small local wrapper `_is_cdb_or_sig_target(target)` / `_is_cdb_or_sig_manifest_item(item, cdn_path, asset_name, local_path)`:
  - Treat an entry as CDB/sig if:
    - `isinstance(item, CdbFile)` (or `type(item).__name__ == "CdbFile"` / `str(getattr(item, "kind", "")).strip().casefold() == "cdb"`), OR
    - `is_cdb_or_sig_path(cdn_path, asset_name, local_path)` is `True` (case-insensitive `.cdb` / `.sig` suffix check).
- Keep the predicate pure, fast, and independent of Tk/UnityPy.

### B. Discovery Layer — `src/delta_update.py::build_manifest_targets()`
- Inside `for item in manifest.files:`:
  - After reading `asset_name`, `local_path`, and `cdn_path`, skip the entry if it is a `CdbFile` or matches `is_cdb_or_sig_path(cdn_path, asset_name, local_path)`.
  - Normal `AssetBundle` (`a/*.unity3d`), `SoundFile` (`v/*.awb`), and `MovieFile` (`m/*.usm`) entries behave identically to before.

### C. State & Planning Layer — `src/delta_update.py::prepare_delta_plan()` & `DeltaPlan`
1. **Sanitize all target inputs before diffing and merging:**
   - Filter out CDB/sig targets from:
     - `current_list` (in case a caller passed synthetic or pre-built `ManifestTarget`s containing `.cdb`/`.sig` directly to `prepare_delta_plan`),
     - `old_targets` loaded from `state["manifest_targets"]` (prevents legacy persisted CDB/sig entries from inflating `removed_count`),
     - `baseline_targets` (if supplied from cached older manifests), and
     - `state["pending_targets"]` (drops any legacy pending `.cdb`/`.sig` rows so they are purged when `state_out` is saved).
2. **Honest non-fatal disclosure:**
   - Track count of omitted CDB/sig targets (e.g., `omitted_cdb_count` from `current_targets` and/or legacy `pending_targets`) and record a clear, concise English note in `plan.warnings` when any legacy pending or incoming CDB/sig target was excluded (e.g., explaining that raw `.cdb`/`.sig` files are handled by Master DB updates / the Master Data (CDB) panel rather than Delta downloads).
   - *Avoid noise:* Do not spam warnings on ordinary runs where `build_manifest_targets()` already cleanly skipped `masterdata_assetmanifest`'s CDB/sig rows and legacy state had no pending CDB/sig entries—surface the warning/info note specifically when legacy pending CDB/sig entries are purged or when CDB/sig `ManifestTarget`s are explicitly filtered out at `prepare_delta_plan()` / `_download_delta_selection()`. (Smart Agent is welcome to weigh whether an info log in `_start_delta_update()` is even cleaner.)
3. **Defensive guard in `DeltaPlan.select()`:**
   - Exclude any target matching `_is_cdb_or_sig_target(target)` inside `DeltaPlan.select()` so even an un-migrated/constructed `DeltaPlan` never returns `.cdb`/`.sig` targets for review or download.

### D. GUI Review & Dispatch Layer — `src/gui.py`
1. **`_download_delta_selection()` defense-in-depth:**
   - Partition `selected` into `downloadable` (non-CDB/sig) and `skipped_cdb` (any stray `.cdb`/`.sig` target).
   - If `skipped_cdb` is non-empty, log a clear English warning (`[DELTA] Omitted N CDB/signature target(s); use the Master Data (CDB) panel or Master DB updater for CDB files.`).
   - If `downloadable` is empty after filtering (e.g., user somehow selected only stale CDB targets), log cleanly and return without starting a broken pipeline run.
   - Build `other`, `changed_targets`, `plan_dl`, and `plan_proc` strictly from `downloadable` so telemetry denominators match actual pipeline targets 1:1.
2. **Preserve Batch 1 resolution if Batch 2 raises unexpectedly:**
   - Track Batch 1's clean completion state (`other_succeeded_cleanly` and Batch 1's `satisfied_keys - excluded_keys` / `other` items).
   - On normal completion of both batches: keep the exact existing single `resolve_delta_targets(plan, targets_to_resolve, successful=True)` call (preserving full compatibility with `tests/test_gui_settings_and_presets.py` and existing content-filter retention semantics).
   - If Batch 2 raises an unhandled exception (e.g., `ValueError` from manifest drift mid-run) after Batch 1 already completed cleanly with zero download/convert/scan/inventory failures and not cancelled:
     - Resolve ONLY Batch 1's proven satisfied, non-excluded targets via `resolve_delta_targets()` (best-effort, logging clearly how many Batch 1 targets were saved before re-raising the Batch 2 error) so a second-batch failure never wipes out thousands of completed Batch 1 downloads.
     - Never resolve any target from a batch that failed, had scan/inventory failures, was cancelled, or was content-filtered.

### E. Docs & Ledger (Defer Version Bump `1.0.137` to Chores Agent)
- Smart Agent may leave version bump (`1.0.136 -> 1.0.137`) and `README.md` / `LEDGER.md` / `IMPLEMENTATION_STATUS.md` / `docs/ledger/DELTA_AND_GUI.md` updates to Chores Agent (or note the exact doc bullet needed in `DELTA_AND_GUI.md` under Delta Update).

---

## 4. Focused Regression Test Plan (Lean, Reusing Existing Fixtures)

1. **`tests/test_delta_update.py`:**
   - `build_manifest_targets()` excludes `CdbFile` instances and `.cdb`/`.sig` paths from `Manifest` (`masterdata_assetmanifest`) while preserving regular `AssetBundle`, `SoundFile`, and `MovieFile` targets.
   - `prepare_delta_plan()` with a pre-existing legacy `.kyouka_delta_state.json` containing `.cdb`/`.sig` entries in both `manifest_targets` and `pending_targets`:
     - purges them cleanly from the saved state,
     - does **not** report them as `removed_count`,
     - preserves all unrelated non-CDB pending targets, pending Master DB records, and pending translation rows,
     - and `DeltaPlan.select("all", include_media=True)` returns zero CDB/sig targets.
   - Direct `prepare_delta_plan(current_targets=[...with CDB/sig...])` filters CDB/sig targets out defensively.
2. **`tests/test_gui_settings_and_presets.py` (or `tests/test_download_handoff.py`):**
   - `_download_delta_selection()` filters stray `.cdb`/`.sig` targets out before telemetry planning and `download_cdn_assets()` calls (never raising `Use the Master Data (CDB) panel...`).
   - `_download_delta_selection()` resolves Batch 1's cleanly satisfied targets if Batch 2 raises an exception, while leaving Batch 2 targets pending (and still calls `resolve_delta_targets` once on normal runs).
3. **Real-Program Smoke Verification (Chores Agent after Smart Agent stops):**
   - Run an isolated copy of a real/representative `.kyouka_delta_state.json` seeded with `masterdata_master_0003.cdb`, `0004.cdb`, `0004.cdb.sig` (both in `manifest_targets` and `pending_targets`) + real `AssetBundle` targets through `build_manifest_targets()` -> `prepare_delta_plan()` -> `DeltaPlan.select()` -> `validate_queue_match()` / `_download_delta_selection()` mock-network smoke to confirm zero `G-07` crashes and clean state migration.
   - Verify `compileall`, `ruff check` (0 added findings), zero-JP scan, focused suites, and full `unittest discover -s tests` (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).

---

## 5. Open Points for Senior AI Peer Review

Smart Agent is explicitly invited to evaluate and push back on any detail above—for example:
- Whether `manifest_targets` in `.kyouka_delta_state.json` has any consumer expecting CDB/sig visibility (verified none in `src/delta_update.py`; Master DB comparison uses `DatabaseUpdater` + `build_master_record_snapshot`, not `manifest_targets`).
- Whether `resolve_delta_targets()` itself should also ignore/purge stray CDB/sig entries or keep its scope purely key-based.
- Cleanest way to structure the Batch 1 preservation on Batch 2 error without overcomplicating `_download_delta_selection()`.
