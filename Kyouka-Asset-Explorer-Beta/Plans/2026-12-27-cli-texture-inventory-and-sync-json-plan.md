# Kyouka Implementation Plan (Rev 1 — Lead Draft for Smart Agent Critique) — Read-Only `--list-bundles --json` & Per-Bundle Sync `--json` (`v1.0.148`)

- **Date:** 2026-12-27
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer — Critique, Refine & Design) → Chores Agent (Verification, Sync & Push) → Lead Web AI (PR, Hosted CI & Merge)
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `ba71a54bb896e793b845dd28651afdc1a57c1c1d` (`v1.0.147`, post Hardening PR 3 `#202`)
- **Target Version:** `1.0.148` (allocated and synced by **Chores Agent only**, never during Smart Agent pass)
- **Cross-Project References (`ImaterialC/A`):**
  - Quria Request: `Quria/Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md` (`510e9fe4`)
  - Lead Kyouka Confirmed Contract Reply: `Quria/Comms/2026-12-27_Lead_Kyouka_Reply_Texture_Inventory_JSON.md` (`a8c46f8e`)
- **Status:** **Rev 1 — Lead Draft Open for Smart Agent Critique & Refinement** — Smart Agent is explicitly invited to verify every seam against live `v1.0.147` source, push back on any awkward abstraction or hidden coupling, and develop a cleaner/tighter Rev 2 plan before coding.

---

## 1. Objective & Scope Boundary

Deliver both machine-readable CLI JSON interfaces confirmed to `Quria-Texture-Studio` in a single focused release (**`v1.0.148`**) while keeping `--update-master-db --json` (`v1.0.144`), all non-JSON CLI commands, and the Tkinter GUI 100% backward-compatible:

1. **Interface 1 — Strictly Read-Only Bundle Inventory (`--list-bundles --json`):**
   - Queries published CDN manifests for an explicit `--version <TruthVersion>` (or live probed TruthVersion when omitted) using the exact same `--manifest`, `--bundle`, `--file`, `--except`, and `--literal` filter semantics as extraction.
   - Performs **zero disk writes** (no `kyouka_config.json`, no output dir creation, no manifest cache writes, no `versions.json` writes, no `bundle_content_index.json`, no Delta state, no `failed_tasks.json`).
   - Emits exactly one UTF-8 JSON object (`schema_version: 1`) on `stdout` (all diagnostics/logs on `stderr`), omitting `pool_token` and signed CDN URLs, and never guessing internal Unity PNG paths from bundle names.
2. **Interface 2 — Targeted Sync Per-Bundle JSON Result (`--manifest ... --json`):**
   - Extends non-interactive targeted extraction (`--manifest ...`) with `--json`.
   - Emits exactly one UTF-8 JSON object (`schema_version: 1`) on `stdout` (all human progress/logs on `stderr`), including `effective_settings`, job-level status/counts, and per-bundle results (`download_status`, honest `integrity_checks`, `conversion_status`, actual `output_paths` relative to `--output`, and structured/sanitized `error`).
   - Preserves normal non-JSON CLI side effects (downloaded raw bundles, extracted derivatives, content index updates, and `failed_tasks.json` recording) and never writes `kyouka_config.json`.

### Expected Files in Scope (Refinable by Smart Agent)
- **New (proposed):** `src/cli_json_reports.py` (frozen dataclasses, error classification/sanitization, and schema-v1 JSON serializers — keeps `src/cli.py` and `src/dataminer.py` clean).
- **Modified:**
  - `src/cli.py` (argparse flags/validation, `--list-bundles` handler, `--manifest ... --json` handler, stdout/stderr isolation)
  - `priconne_asset_extractor.py` (extend `_ensure_requests()` JSON error fallback for `--list-bundles --json` and `--manifest ... --json`; preserve `--gui`/`--cli` gating)
  - `src/dataminer.py` (read-only manifest listing helper + opt-in per-bundle result capture during extraction)
  - `src/manifests/abstract_manifest.py` (and manifest subclasses only if needed to support zero-disk-write read-only manifest loading cleanly)
  - `src/files/bundle_file.py` (and/or `src/downloader.py` / `src/files/abstract_file.py` as needed to surface actual written/existing-skipped derivative paths and download/cache/integrity outcomes cleanly)
- **Focused Regressions (lean, zero-network, zero-JP):**
  - `tests/test_cli_bundle_json.py` (new focused test module covering both interfaces, schema keys, exit codes, stdout purity, zero-disk-write read-only proof, edge cases, and import isolation)
  - Minimal updates in `tests/test_cli_update_master_db.py` / `tests/test_cli_exit_codes.py` only if shared argparse validation messages change (e.g., `--json` now allowed with `--update-master-db`, `--list-bundles`, or `--manifest`).

### Strictly Out of Scope
- `src/gui.py`, `src/ui/*` (zero GUI changes; no `tkinter`/`UnityPy`/`PIL`/`pystray` imports in `--list-bundles --json`).
- `src/db_updater.py`, `src/cdb_*`, `src/coneshell_v3.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/delta_update.py`.
- `M-08` Atlas Utility.
- `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*` (reserved for **Chores Agent** version/doc sync to `1.0.148`).

---

## 2. Proposed Architecture & Technical Design

### 2.1 Shared Schema & Error Sanitization Module (`src/cli_json_reports.py`)
Keep all JSON contract types and redaction logic in one stdlib-only module:
- Constants:
  - `LIST_BUNDLES_SCHEMA_VERSION = 1`
  - `SYNC_BUNDLES_SCHEMA_VERSION = 1`
- Frozen dataclasses:
  - `CliJsonError(stage: str, cause_code: str, retryable: bool | str, message: str)` where `retryable` is `True`, `False`, or `"unknown"`.
  - `BundleInventoryEntry(name: str, raw_path: str, manifest: str, kind: str, size_bytes: int | None, content_md5: str | None)`
  - `BundleInventoryResult(...)` → `to_json_dict(application_version: str)`
  - `IntegrityCheckReport(size_checked: bool, md5_checked: bool, passed: bool | None)`
  - `BundleSyncItemResult(name: str, raw_path: str, manifest: str, kind: str, download_status: str, integrity_checks: IntegrityCheckReport, conversion_status: str, output_paths: tuple[str, ...], error: CliJsonError | None)`
  - `BundleSyncReport(...)` → `to_json_dict(application_version: str)`
- **Sanitization helper (`sanitize_cli_error_message`):**
  - Strips/redacts signed CDN URLs (`https?://\S+`), query strings, `pool_token` hex segments if embedded in URLs, and bounds message length (e.g., `<= 500` chars) with zero raw Japanese characters.
- **Deterministic exception → `CliJsonError` mapper:**
  - Maps known Kyouka exception types (`DownloadCancelledError` / `KeyboardInterrupt` → `cancelled`, `IntegrityError`/size/MD5 mismatch → `integrity_mismatch` (`retryable=False`), HTTP 4xx permanent → `bad_request` (`retryable=False`), transient HTTP/network/timeout → `transport_error` (`retryable=True`), `OSError`/`PermissionError` on output → `output_io_error`, conversion/UnityPy failures → `conversion_error`, fallback → `unknown` with `retryable="unknown"`).

### 2.2 Interface 1 — `--list-bundles --json` (Read-Only Inventory)
1. **CLI Argument Rules (`src/cli.py`):**
   - Add `--list-bundles` (`action="store_true"`).
   - Mutually exclusive with `--update-master-db`, `--validate-sample`, `--inspect-cdb`, `--export-cdb-text`, `--export-unity-text`, `--resolve-alias`, `--retry-failed`, `--explain`, `--gui`, `--cli`.
   - Reject download/extraction-only flags when `--list-bundles` is active: `--output`, `--mode`, `--convert`, `--no-convert`, `--workers`, `--convert-workers`, `--content-profile`, `--skip-unindexed-content-bundles`, `--typetree-path`, `--force`, `--check-only`, `--lock-timeout`.
   - Accept `--version`, `--manifest`, `--bundle`, `--file`, `--except`, `--literal`, `--json` (if `--json` is omitted, print a clean human-readable list).
2. **Zero-Disk-Write Execution Path:**
   - Load `RuntimeSettings.load()` read-only (never `save()`).
   - Resolve `truth_version`:
     - If `--version` is explicitly provided, use it directly (overriding any saved GUI pin in `kyouka_config.json`).
     - Otherwise, probe live TruthVersion without persisting `versions.json` (verify whether `VersionFinder` supports a `persist_cache=False` / read-only mode so zero files are written).
   - Fetch top-level manifest index and matched sub-manifests **in memory** without creating output directories or writing manifest cache files to disk.
   - Ignore local files, `convert_images`, `image_format`, `content_profile`, `skip_unindexed_content_bundles`, and GUI exclusions.
3. **Selection, Literal Preservation & Completeness:**
   - Apply `--manifest` against available manifests (AssetBundles, Sound, Movie as applicable). If zero manifests match, return `status="no_manifest", complete=False, exit=1`.
   - For each matched manifest, parse entries and apply `--bundle` / `--file` / `--except` / `--literal` using the exact same matcher as extraction.
   - Preserve literal `name` and `raw_path` verbatim (e.g., `unit_chara_serif_108401png.unity3d`). If duplicate literal `name` values appear, keep all entries and append a descriptive warning to `warnings`.
   - If any matched manifest fails to download or parse (or has partial row errors that invalidate completeness), set `complete=False` and `status="partial"` (if some entries were collected) or `"error"` (if none), exiting `1`.
   - Valid empty filter match (`manifests_matched` non-empty, zero errors, `count == 0`) returns `status="ok", complete=True, count=0, exit=0`.
   - `KeyboardInterrupt` returns `status="cancelled", complete=False, exit=130`.
4. **Import Isolation:**
   - Must NOT import `tkinter`, `src.gui`, `UnityPy`, `PIL`, or `pystray` (asserted in fresh subprocess test, matching `test_cli_update_master_db.py`).

### 2.3 Interface 2 — `--manifest ... --json` (Per-Bundle Sync Result)
1. **CLI Argument Rules (`src/cli.py`):**
   - Relax the `v1.0.144` check so `--json` is valid with `--update-master-db`, `--list-bundles`, OR `--manifest` (keep `--force`, `--check-only`, `--lock-timeout` strictly restricted to `--update-master-db`).
   - Update `tests/test_cli_update_master_db.py` only if its argparse error-message assertion checks the old `"--json ... require --update-master-db"` text (note: `cli_main(["--json"])` alone MUST still exit `2`!).
2. **Stdout Purity & `effective_settings`:**
   - Wrap `_run_noninteractive` extraction in `contextlib.redirect_stdout(sys.stderr)` when `--json` is active; reconfigure `sys.stdout` to UTF-8 and emit exactly one JSON line at completion.
   - Populate `effective_settings` from the actual runtime settings in memory (`mode`, `convert_images`, `image_format`, `flatten_extracted_output`, `prefix_extracted_filenames`, `content_profile`). Never call `RuntimeSettings.save()`.
3. **Per-Bundle Telemetry & Output Path Capture (`src/dataminer.py`, `src/files/bundle_file.py`):**
   - Introduce an opt-in per-bundle result recorder (inactive by default so GUI and non-JSON CLI stay untouched).
   - For each matched bundle target, record:
     - **Download outcome:**
       - `downloaded`: freshly fetched from CDN and promoted atomically.
       - `reused_cache`: existing local file validated under `DownloadMode.SKIP` (size + MD5 checked and passed).
       - `skipped`: existing local file accepted without integrity check (`DownloadMode.SKIP_ANY`).
       - `failed` / `cancelled`: failed download or cancelled before completion.
     - **Honest `integrity_checks`:**
       - `size_checked`: `True` iff positive expected size was actually verified against local/downloaded bytes.
       - `md5_checked`: `True` iff manifest field-2 `content_md5` was actually verified.
       - `passed`: `True` if all performed checks passed, `False` on integrity mismatch, `None` when no checks were performed (e.g., `SKIP_ANY` or unknown-size/no-MD5).
     - **Conversion outcome & actual `output_paths`:**
       - `written`: conversion ran and wrote >= 1 output file; `output_paths` lists all written (and any co-located existing-skipped) POSIX paths relative to `output_dir`.
       - `skipped_existing`: all target derivative files already existed under `DownloadMode.SKIP` / `SKIP_ANY` and none were rewritten; `output_paths` lists those existing POSIX paths relative to `output_dir` so Quria can verify them locally!
       - `skipped_by_policy`: bundle skipped by `--content-profile` / `skip_unindexed_content_bundles`.
       - `no_matching_images`: conversion inspected the bundle cleanly under `images_only` (or active filters) and found 0 matching textures (`output_paths: []`).
       - `disabled`: conversion was disabled (`--no-convert` or `convert_images=False`).
       - `failed`: conversion threw an error (`output_paths: []` or any partial verified outputs? Prefer `[]` unless verified, and populate `error` with `stage="conversion", cause_code="conversion_error"`).
       - `not_run`: download failed or cancelled before conversion.
   - **Aggregate Status & Exit Codes:**
     - `no_manifest` (`exit 1`): `--manifest` matched 0 manifests.
     - `no_matches` (`exit 0`): manifests matched cleanly, 0 bundles matched filters.
     - `ok` (`exit 0`): all matched bundles succeeded (`failed_downloads == 0` and `failed_conversions == 0`).
     - `partial` (`exit 1`): mix of succeeded and failed bundles (or incomplete results).
     - `error` (`exit 1`): job-level failure before selection OR all matched bundles failed.
     - `cancelled` (`exit 130`): `KeyboardInterrupt` / cancellation, emitting final JSON with `complete=False`.
4. **Entrypoint Fallback (`priconne_asset_extractor.py`):**
   - Extend `_ensure_requests(args)` so missing `requests` when `"--json" in args` and (`"--list-bundles" in args` or `"--manifest" in args`) emits a valid schema-version-1 error JSON on stdout and exits `1`, matching the `--update-master-db --json` pattern.

---

## 3. Open Questions & Design Seams for Smart Agent Critique

Smart Agent should inspect live `v1.0.147` source and push back or propose cleaner alternatives on these five seams before/during final planning:

1. **Zero-disk-write manifest loading:** How does `AbstractManifest` / `AssetManifest` / `Dataminer` currently load manifests and cache them to disk? Is a clean `allow_disk_cache: bool = True` (or `read_only=True`) parameter on the manifest loader + `VersionFinder` cleaner than a separate fetch helper?
2. **Distinguishing `downloaded` vs `reused_cache` vs `skipped` (`SKIP_ANY`) cleanly:** What does `AbstractManifestFile.download()` / `RobustDownloader.download()` currently return? Can we return or attach a lightweight outcome enum/dataclass without breaking existing callers and tests in `tests/test_downloader.py` and `tests/test_pipelined_dataminer.py`?
3. **Actual `output_paths` for `skipped_existing` vs `written` in `BundleFile.extract_matching()`:** Does `BundleFile.extract_matching()` already track skipped-existing derivative paths alongside newly written paths (similar to `RawCleanup` recording), or do we need a lightweight tracking list passed into `extract_matching()`? Ensure `output_paths` are always normalized POSIX paths relative to `output_dir` and never leak absolute paths outside `output_dir`.
4. **Sound/Movie support in `--list-bundles` and `--manifest ... --json`:** Should `--list-bundles` uniformly support `AssetManifest`, `SoundManifest`, and `MovieManifest` (setting `kind` to `"asset_bundle"`, `"sound"`, `"movie"`), and how should `--bundle` vs `--file` behave for each?
5. **Test compatibility:** Confirm whether any existing test in `tests/test_cli_update_master_db.py` or `tests/test_cli_exit_codes.py` asserts exact `argparse` stderr wording for `--json` so updates stay minimal and non-breaking.

---

## 4. Lean Verification Plan & Strict 3-Stage Role Split

- **Stage 1 — Smart Agent (Tier 4, Plan Critique → Implementation):**
  - First pass (`/plan`): Audit this Rev 1 draft against live `v1.0.147` source, critique/improve any seam above, and produce a finalized implementation plan.
  - Coding pass (after Plan approval): Implement in an isolated worktree (`D:\Kyouka-v148` on `feat/cli-texture-inventory-sync-json` from `ba71a54b`), write lean focused regressions in `tests/test_cli_bundle_json.py`, run **`py -3.12 -m py_compile` ONLY** (zero unittest loops, zero Ruff sweeps, zero version/doc bump, zero `git commit`/`push`/PR/merge), and hand off cleanly to Chores Agent.
- **Stage 2 — Chores Agent (Tier 3):**
  - Runs all focused suites (`test_cli_bundle_json`, `test_cli_update_master_db`, `test_cli_exit_codes`, `test_downloader`, `test_pipelined_dataminer`, `test_manifest_integrity`, `test_bundle_content_filter`), real CLI smoke checks (offline + live read-only `--list-bundles --json` if network available), Ruff (`0` added findings), zero-JP scan (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), `1.0.148` version/doc sync (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/ARCHITECTURE.md`, `docs/ledger/DOWNLOAD_PIPELINE.md`), `git commit`, and `git push`.
- **Stage 3 — Lead Web AI (Tier 1):**
  - Audits exact pushed head, opens PR `#203`, waits for Windows + Ubuntu CI green, squash-merges `v1.0.148`, posts the verified release link in `ImaterialC/A/Quria/Comms/`, and advances to **`M-08` (All-in-One Atlas Utility)**.
