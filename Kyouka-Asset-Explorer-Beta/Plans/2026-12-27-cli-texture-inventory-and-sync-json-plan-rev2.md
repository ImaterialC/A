# Kyouka `v1.0.148` Implementation Plan (Rev 2 — Live-Source Audit & Unified Quria/Misora Design)

- **Date:** 2026-12-27
- **From:** Smart Agent (`/plan` Audit & Design Peer)
- **To:** Owner & Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **Baseline Audited:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `ba71a54bb896e793b845dd28651afdc1a57c1c1d` (`v1.0.147`)
- **Target Version:** `1.0.148` (allocated and synced by **Chores Agent only**)
- **Supersedes / Refines:** Lead Rev 1 Draft (`69b149c0`, `Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-cli-texture-inventory-and-sync-json-plan.md`)
- **Cross-Project Contracts Audited (`ImaterialC/A`):**
  - Quria Request (`510e9fe4`): `Quria/Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md`
  - Lead Kyouka Confirmed Reply (`a8c46f8e`): `Quria/Comms/2026-12-27_Lead_Kyouka_Reply_Texture_Inventory_JSON.md`
  - Misora Addendum (`f3d68a9c`): `Misora/Comms/2026-12-27_Lead_Misora_Addendum_To_Lead_Kyouka_Story_Bundle_JSON.md`
- **Status:** **Rev 2 — Ready for Owner / Lead Review & Approval**

---

## 1. Goal Description

Deliver two machine-readable CLI JSON interfaces (`schema_version: 1`) in Kyouka `v1.0.148` that cleanly serve **both** downstream consumers in one release without breaking `--update-master-db --json` (`v1.0.144`), non-JSON CLI flows, or the Tkinter GUI:

1. **Interface 1 — Strictly Read-Only Bundle Inventory (`--list-bundles --json`):**
   - Resolves an explicit `--version <TruthVersion>` (overriding any saved GUI pin) or probes live `TruthVersion` with **zero disk writes** (no `kyouka_config.json`, `versions.json`, `.versions.json.lock`, `manifests/<ver>/`, output dirs, content index, or `failed_tasks.json`).
   - Fetches matched manifests in memory using exact extraction filter parity (`--manifest`, `--bundle` / `--bundle-list`, `--file`, `--except`, `--literal`) and reports literal records (`name`, `raw_path`, `manifest`, `kind`, `size_bytes`, `content_md5`) with explicit `complete` / `status` semantics and zero `pool_token` or signed URL leakage.
2. **Interface 2 — Targeted Sync Per-Bundle JSON Result (`--manifest ... --json`):**
   - Extends non-interactive extraction (`--manifest ...`) with `--json`, routing all human logs/prints to `stderr` and emitting exactly one UTF-8 JSON object on `stdout`.
   - Serves **Quria** (extracted PNG textures under `--convert --content-profile images` with actual relative `output_paths` and `written`/`skipped_existing`/`skipped_by_policy`/`no_matching_images` outcomes) and **Misora Auto Story** (raw `.unity3d` story/lipsync bundles under `--no-convert --content-profile all` with relative `bundle_path`, `size_bytes`, `content_md5`, fast zero-UnityPy startup, and optional one-shot `--bundle-list <path>` multi-bundle targeting).

> **Workspace Baseline Notice:** Local `D:\Kyouka-Asset-Explorer-Beta` `main` is currently at `d3edce99` (`v1.0.144`), 3 commits behind `origin/main` @ `ba71a54b` (`v1.0.147`). Every line number, symbol, and seam in this plan was audited directly against `origin/main` (`ba71a54b`). Implementation must branch/worktree from `origin/main` (`ba71a54b`).

---

## 2. Live-Source Audit Critique (8 Findings Beyond Rev 1)

Auditing Lead's Rev 1 plan and the Quria/Misora contracts against live `v1.0.147` uncovered 8 concrete issues that must be addressed before coding:

1. **CRITICAL Contract Mismatch — `--content-profile images_only` fails `argparse` with exit `2`:**
   - Both Quria's request (`510e9fe4`) and Lead Kyouka's reply (`a8c46f8e`) use `--content-profile images_only` and `"content_profile": "images_only"`.
   - In live `v1.0.147` (`src/bundle_content_index.py:124-133`, `src/cli.py:743`), the enum member is `BundleContentProfile.IMAGES_ONLY`, whose **value** is `"images"` (`BundleContentProfile.choices() == ("all", "text_story", "story", "text", "images", "spine")`).
   - Passing `--content-profile images_only` exits `2` immediately at `argparse`. See Section 4 (Decisions Required).
2. **CRITICAL Pipeline Seam — `preview_targets()` silently drops policy-filtered bundles and swallows manifest fetch errors:**
   - In `src/dataminer.py:1416-1603`, when `content_profile != "all"`, `preview_targets()` drops cached non-matching bundles (`content_filtered_bundles`) and strict-unindexed bundles (`unknown_content_skipped`) before `_run_pipeline()` sees them. Likewise, Stage 2 `_apply_profile_and_route()` (`src/dataminer.py:2795-2850`) unlinks newly downloaded non-matching bundles and skips Stage 3. Without capturing both paths in the per-bundle recorder, matched targets would silently vanish from `results[]` instead of reporting `conversion_status: "skipped_by_policy"`.
   - In `src/dataminer.py:1620-1627`, `preview_targets()` catches `Exception` on sub-manifest reads and only logs `[WARN]`. A network failure reading `unit2_assetmanifest` would return 0 targets and look like `status: "no_matches", complete: true, exit: 0` instead of `status: "error", complete: false, exit: 1`.
3. **Hidden Disk Write in Read-Only TruthVersion Discovery (`runtime_state_path`):**
   - `src/version_finder.py:303` calls `runtime_state_path("versions.json")`. In `src/config.py:222-259`, if `versions.json` is absent from `APP_ROOT` but exists in `Path.cwd()`, `runtime_state_path()` **migrates/copies it to `APP_ROOT`** and calls `mkdir()`. Skipping `_publish_version()` alone is insufficient for strict zero-disk-write guarantees; we need `migrate: bool = True` on `runtime_state_path()` alongside `persist_cache: bool = True` on `version_finder`.
4. **`effective_settings.convert_images` Ambiguity Under `--no-convert`:**
   - In `src/cli.py:1298-1299`, `--no-convert` sets `settings.enable_convert = False` while leaving `settings.convert_images = True`. Reporting raw `settings.convert_images` alone would show `"convert_images": true` during a `--no-convert` run.
   - Fix: Add `"enable_convert": bool(settings.enable_convert)` and `"delete_raw_after_convert": False` (CLI never opts into raw cleanup) and report `"convert_images": bool(settings.enable_convert and settings.convert_images)` so `effective_settings` reflects actual run behavior while still exposing a user config with `convert_images=False` when Quria passes `--convert`.
5. **`AssetBundle.extract_matching()` `(extracted, skipped)` Conflates Policy Skips with Existing-File Skips:**
   - In `src/asset_bundle.py:823-858` and `src/files/bundle_file.py:355-430`, `skipped` increments for content-profile non-matches, disabled settings, corrupted objects, AND existing target files. Mapping `skipped > 0` to `"skipped_existing"` would misclassify a bundle with 0 images and 1 `TextAsset` under `--content-profile images` as `"skipped_existing"` instead of `"no_matching_images"`.
   - Fix: Use a dedicated stdlib `ContextVar` conversion-output tracker (separate from `RawCleanup` so `veto_cleanup()` never interferes) recording `written_paths` and `existing_paths` explicitly at the write and `target_path.exists() and not should_overwrite` branches.
6. **`_download_item()` Loses Exception Types by Stringifying Early:**
   - `src/dataminer.py:2688-2691` converts all download exceptions to `f"{type(exc).__name__}: {exc}"`, discarding `DownloadIntegrityError`, `requests.HTTPError` status codes, `DownloadSizeLimitExceeded`, and `OSError`. Classifying the live exception at catch time keeps `stage`, `cause_code`, `retryable`, and `integrity_checks` exact and immune to error-text changes.
7. **`priconne_asset_extractor.py` `--gui`/`--cli` Gating & `--manifest=...` Detection:**
   - `priconne_asset_extractor.py:88-118` only exempts `--update-master-db` from `--gui` launch and `--cli` stripping. Without exempting `--list-bundles` (and `--manifest` + `--json`), `--list-bundles --gui` launches Tkinter and `--list-bundles --cli` strips `--cli` before `src/cli.py` rejects it. `_ensure_requests()` must also detect `--manifest=<value>` syntax.
8. **Bounded-Query Guard for `--list-bundles`:**
   - `manifest_assetmanifest` lists ~140+ sub-manifests. Allowing `--list-bundles` without `--manifest` would trigger ~140+ sequential HTTP requests (violating Kyouka's bounded-query rule). Require `--manifest` with `--list-bundles` (exit `2` if omitted; callers wanting everything can explicitly pass `--manifest ".*"`). Also reject `--convert --no-convert` and `--version <= 0` at `argparse` (`exit 2`).

---

## 3. Misora Addendum Evaluation (`f3d68a9c`)

| Addendum Item | Recommendation for `v1.0.148` | Rationale & Quria Compatibility |
|---|---|---|
| **1. `bundle_path: str \| null` in Interface 2 `results[]` + raw-cleanup/conversion clarity in `effective_settings`** | **INCLUDE** | **Essential.** `AssetBundle.path` saves raw files under `<output>/a/<prefix>/assetbundle/<name>` (`src/asset_bundle.py:180-185`), not `<output>/a/<name>`. Without `bundle_path`, Misora would have to duplicate Kyouka's private layout rules. Strictly additive for Quria (`null` on download failure/cancel/unlinked/outside-root). |
| **2. `size_bytes` and `content_md5` in Interface 2 `results[]`** | **INCLUDE** | **Zero-cost provenance.** Already in memory on every target object; mirrors Interface 1 identically; eliminates redundant `--list-bundles` round-trips for Misora. Strictly additive for Quria. |
| **3. One-shot multi-bundle targeting (`--bundle-list <path>`) & fast `--no-convert` startup** | **INCLUDE `--bundle-list <path>` (Recommended) + verify zero-UnityPy `--no-convert`** | **Fast `--no-convert` already holds** in `v1.0.147` (`UnityPy` is lazy-loaded via `_get_unitypy()`; zero top-level `UnityPy`/`PIL`/`tkinter`/`pystray` imports outside `src/gui.py`/`src/ui/*`) **provided Misora passes `--content-profile all`** (so a saved GUI profile in `kyouka_config.json` does not trigger Stage 2 inspection). **`--bundle-list <path>`** (~35 lines, O(1) `frozenset` exact-name match on UTF-8 newline file, mutually exclusive with `--bundle` and `--literal`, max 10,000 entries / 2 MiB) eliminates Windows 8 KB/32 KB CLI limits and regex-escaping bugs for **both** Misora (20–100+ story updates) and Quria (backfill batches) in one version gate (`v1.0.148`). Easily deferrable to `v1.0.149` if preferred — see Section 4. |
| **4. Story manifest & `--no-convert --json` regression tests** | **INCLUDE** | Exercises `storydata2_assetmanifest` / `lipsyncothers2_assetmanifest` with `--list-bundles --json` and `--manifest ... --no-convert --content-profile all --json` (including subprocess import-isolation proof). |

---

## 4. Decisions Required Before Coding

1. **Contract Erratum for Quria (`--content-profile images` vs `images_only`):**
   - **Option A (Recommended):** Keep `--content-profile` strictly canonical (`all`, `text_story`, `story`, `text`, `images`, `spine`) and post a brief erratum to `Quria/Comms/` correcting `--content-profile images_only` → `--content-profile images`.
   - **Option B:** Also accept `images_only` as a CLI alias normalized to `"images"`.
2. **`--bundle-list <path>` Scope in `v1.0.148`:**
   - **Option A (Recommended):** Include `--bundle-list <path>` in `v1.0.148` (exact literal newline-delimited manifest `name`s, mutually exclusive with `--bundle` and `--literal`, usable with both `--manifest` and `--list-bundles`).
   - **Option B:** Defer `--bundle-list` to `v1.0.149` and instruct Misora to chunk `--bundle` regex batches.
3. **Additive Schema Extensions Confirmed Non-Breaking for Quria (`schema_version: 1`):**
   - Interface 2 `effective_settings`: adds `"enable_convert": bool` and `"delete_raw_after_convert": false`.
   - Interface 2 `results[]`: adds `"bundle_path": str | null`, `"size_bytes": int | null`, `"content_md5": str | null`.
   - Interface 1 & 2 `kind`: `"asset_bundle" | "cdb" | "sound" | "movie"`.

---

## 5. Answers to Lead Rev 1's 5 Design Seams

1. **Zero-disk-write manifest loading:** Add `RobustDownloader.fetch_text(url, *, expected_size=0, expected_md5="", max_bytes=64*1024*1024) -> str` reusing existing retry/timeout/cancel/size/MD5 logic in memory (zero `mkdir`, zero `.part` files), plus shared `_parse_lines(lines, *, parse_errors=None)` and `AbstractManifest.read_in_memory(downloader, *, parse_errors=None)` across `AssetManifest`, `Manifest`, `SoundManifest`, and `MovieManifest`. Pair with `runtime_state_path(..., migrate=False)` and `version_finder.get_latest_version_detailed(..., persist_cache=False)`.
2. **`downloaded` vs `reused_cache` vs `skipped` & honest `integrity_checks`:** Keep `RobustDownloader.download() -> DownloadStatus` (`"downloaded" | "skipped"`) **100% unchanged** so `tests/test_downloader.py` and `tests/test_pipelined_dataminer.py` need zero edits. Derive `(download_status, integrity_checks, error)` deterministically from `(status, effective_mode, expected_size, normalized_md5, exc)`:
   - `"downloaded"` → `download_status="downloaded"`, `size_checked=(expected_size > 0)`, `md5_checked=bool(normalized_md5)`, `passed=(True if size_checked or md5_checked else None)`.
   - `"skipped"` under `DownloadMode.SKIP_ANY` → `download_status="skipped"`, `size_checked=False, md5_checked=False, passed=None`.
   - `"skipped"` under `DownloadMode.SKIP` (with `expected_size > 0` or `normalized_md5`) → `download_status="reused_cache"`, `size_checked=(expected_size > 0)`, `md5_checked=bool(normalized_md5)`, `passed=True` (if a mock skips with zero size and no MD5, report `"skipped"` with `passed=None`).
   - `DownloadIntegrityError` → `download_status="failed"`, `size_checked=True` (for size error or MD5 error when `expected_size > 0`), `md5_checked=("MD5" in msg)`, `passed=False`, `error(stage="integrity", cause_code="integrity_mismatch", retryable=False)`.
3. **Actual `output_paths` for `written` vs `skipped_existing`:** Add a dedicated stdlib `ContextVar` tracker (`capture_conversion_outputs`, `record_written_output`, `record_existing_output`) in `src/cli_json_reports.py`, separate from `RawCleanup`. Call `record_written_output` beside `note_output`, and `record_existing_output` at the existing-file skip branches in `BundleFile.extract()`, `extract_monobehaviour_structures()`, `SoundFile.convert()`, and `MovieFile.convert()`. Opt in inside `_convert_target_worker` **only** when JSON recording is active so non-JSON/GUI worker payloads remain unchanged.
4. **Sound / Movie / CDB uniformity:** Support `AssetManifest` (`Manifest` → `"asset_bundle"` / `"cdb"`), `SoundManifest` (`"sound"`), and `MovieManifest` (`"movie"`) uniformly in both interfaces. `--bundle` / `--bundle-list` filters `Manifest` entries; `--file` filters `SoundManifest` / `MovieManifest` entries (and inner bundle objects during extraction) — exact parity with `preview_targets()`.
5. **Existing CLI test compatibility:** Verified live `tests/test_cli_update_master_db.py` only asserts exit code `2` (not exact stderr wording), and both `test_cli_update_master_db.py` and `test_cli_exit_codes.py` pass hand-built `Namespace` objects to `_run_noninteractive()`. Using `getattr(args, ...)` for all new flags guarantees **zero edits** to existing test files.

---

## 6. File-by-File Implementation Design

### 6.1 `[NEW]` `src/cli_json_reports.py`
Stdlib-only module owning:
- Constants: `LIST_BUNDLES_SCHEMA_VERSION = 1`, `SYNC_BUNDLES_SCHEMA_VERSION = 1`, `MAX_BUNDLE_LIST_BYTES = 2 * 1024 * 1024`, `MAX_BUNDLE_LIST_ENTRIES = 10_000`.
- Frozen dataclasses: `CliJsonError`, `BundleInventoryEntry`, `BundleInventoryResult`, `IntegrityCheckReport`, `BundleSyncItemResult`, `BundleSyncReport`.
  - `BundleSyncReport.to_json_dict(application_version)` computes `match_count = len(results)` and bundle-level `summary` (`matched`, `downloaded`, `reused`, `converted`, `skipped`, `failed_downloads`, `failed_conversions`) directly from `results` so counts always reconcile with `results[]`.
- Normalization & redaction helpers: `normalize_optional_md5()`, `normalize_optional_size()`, `safe_relative_posix()` (using `_normalize_resolved_path` from `src/path_safety.py`; returns `None` if outside `output_dir`), `sanitize_cli_error_message()` (redacts `https?://\S+`, `/dl/pool/\S+`, query strings, explicit `pool_token` values, bounded `<= 500` chars), `classify_exception()`.
- `ContextVar` conversion output tracker: `capture_conversion_outputs()`, `record_written_output()`, `record_existing_output()`.
- `load_bundle_name_list(path)` (if `--bundle-list` approved): UTF-8 newline-separated exact literal bundle names, bounded by file size and line count.

### 6.2 `[MODIFY]` `src/config.py` & `src/version_finder.py`
- `runtime_state_path(filename, *, migrate: bool = True)`: when `migrate=False`, never calls `mkdir()` or copies legacy CWD files.
- `get_cached_version(host, *, read_only: bool = False)` and `_discover_version(..., read_only_cache: bool = False)`.
- `get_latest_version_detailed(host, *, on_log=None, cancel_event=None, persist_cache: bool = True) -> _VersionResult`; `get_latest_version(..., persist_cache: bool = True)` wraps it cleanly.

### 6.3 `[MODIFY]` `src/downloader.py` & `src/manifests/{abstract_manifest,asset_manifest,manifest,sound_manifest,movie_manifest}.py`
- `RobustDownloader.fetch_text(url, *, expected_size=0, expected_md5="", max_bytes=64*1024*1024, encoding="utf-8") -> str` with zero disk I/O.
- `parse_manifest_row(..., errors_out: list[str] | None = None)`.
- Shared `_parse_lines(rows, *, parse_errors=None)` + `AbstractManifest.read_in_memory(downloader, *, parse_errors=None)` on all manifest classes, leaving existing disk-cached `_read()` intact.

### 6.4 `[MODIFY]` `src/files/{bundle_file,sound_file,movie_file}.py`, `src/monobehaviour_extractors.py`, `src/dataminer_workers.py`
- Record written paths alongside `note_output()` and existing-skipped paths at `target_path.exists() and not should_overwrite` branches.
- Opt-in `"capture_paths"` / `"cleanup_and_paths"` 8th payload mode in `_convert_target_worker` returning plain picklable `"output_paths_written"` and `"output_paths_existing"` lists only when JSON recording is active.

### 6.5 `[MODIFY]` `src/dataminer.py`
- Add `@classmethod Dataminer.list_bundles_readonly(...) -> BundleInventoryResult`: strict zero-disk-write inventory resolving version, fetching manifests in memory, applying exact filter parity, detecting malformed rows (`complete=False`) and duplicate literal names (preserved + warning), and mapping exit-aligned statuses (`ok`, `no_manifest`, `partial`, `error`, `cancelled`).
- Extend `DataminePreview` with backward-compatible defaults: `manifest_errors`, `cancelled`, `policy_skipped_bundles`.
- Support optional `bundle_names: frozenset[str] | None = None` on `preview_targets()` / `datamine()`.
- Add optional `sync_recorder: list[BundleSyncItemResult] | None = None` on `datamine()` / `_run_pipeline()`:
  - Tracks targets by `id(item)` in deterministic order (safe even on duplicate basenames).
  - Preserves preview-filtered and Stage 2 post-download policy-filtered bundles as `conversion_status="skipped_by_policy"` (`bundle_path=None` if unlinked).
  - Classifies download exceptions at catch time (before stringification) for exact `stage`/`cause_code`/`retryable`/`integrity_checks`.
  - Records `conversion_status` cleanly across `"written"`, `"skipped_existing"`, `"skipped_by_policy"`, `"no_matching_images"`, `"disabled"`, `"failed"`, `"not_run"`.
  - Populates `bundle_path` (POSIX relative to `output_dir`, `None` if failed/cancelled/unlinked/outside-root), `size_bytes`, and `content_md5`.

### 6.6 `[MODIFY]` `src/cli.py` & `priconne_asset_extractor.py`
- Add `--list-bundles` (requires `--manifest`; mutually exclusive with other ops and download/extraction flags), optional `--bundle-list` (requires `--list-bundles` or `--manifest`; mutually exclusive with `--bundle` and `--literal`), relax `--json` to allow `--update-master-db`, `--list-bundles`, or `--manifest` (keep `--force`/`--check-only`/`--lock-timeout` restricted to `--update-master-db`), reject `--convert --no-convert` and `--version <= 0`.
- Implement `_run_list_bundles()` (JSON and human-readable) and `_run_sync_bundles_json()` with `contextlib.redirect_stdout(sys.stderr)`, UTF-8 stdout reconfigure, zero `RuntimeSettings.save()` calls, and `getattr(args, ...)` backward compatibility.
- Extend `priconne_asset_extractor.py` `_ensure_requests()` for `--list-bundles --json` and `--manifest ... --json` (including `--manifest=...`), and gate `--gui`/`--cli` so headless JSON/inventory commands are never hijacked.

### 6.7 Strictly Out of Scope (Coding Pass)
- `src/gui.py`, `src/ui/*`, `src/db_updater.py`, `src/cdb_*`, `src/coneshell_v3.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/delta_update.py`, `M-08` Atlas Utility.
- Version/doc sync (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) — reserved for **Chores Agent**.

---

## 7. Verification Plan & Role Split

- **Stage 1 — Smart Agent (Coding Pass after Plan Approval):**
  - Branch/worktree from `origin/main` (`ba71a54b`), implement Sections 6.1–6.6, and write focused zero-network, zero-JP regressions in `tests/test_cli_bundle_json.py` covering:
    - Interface 1 (`--list-bundles --json`): explicit `--version` overriding config pin, literal `unit_chara_serif_108401png.unity3d`, duplicate warning, empty match (`ok, exit 0`) vs `no_manifest` (`exit 1`) vs partial parse (`complete=False, exit=1`) vs transport/HTTP 404/cancel (`130`), strict zero-disk-write proof (both explicit `--version` and live-probe with legacy CWD `versions.json`), sound/movie/story (`storydata2_assetmanifest`, `lipsyncothers2_assetmanifest`) manifests, and fresh-subprocess import isolation (no `tkinter`/`src.gui`/`UnityPy`/`PIL`/`pystray`).
    - Interface 2 (`--manifest ... --json`): Quria texture flow (`downloaded`/`written`, `reused_cache`/`skipped_existing`, `SKIP_ANY`/`skipped`, `skipped_by_policy` preview + Stage 2 unlink, `no_matching_images`), Misora story/lipsync flow (`--no-convert --mode skip --content-profile all --json` verifying `conversion_status=="disabled"`, populated `bundle_path`, `output_paths==[]`, `size_bytes`, `content_md5`, honest `integrity_checks`, `effective_settings.enable_convert==False`, and fresh-subprocess zero-UnityPy/PIL import isolation), `--bundle-list` exact matching & bounds (if approved), all error/partial/cancel/manifest-error/no_manifest/no_matches statuses & exit codes, stdout purity, error URL/`pool_token` redaction, `_ensure_requests()` JSON fallbacks, argparse exit-2 matrix, and zero raw JP check.
  - Run `py -3.12 -m py_compile` on touched files only; hand off to Chores Agent.
- **Stage 2 — Chores Agent:**
  - Focused suites (`test_cli_bundle_json`, `test_cli_update_master_db`, `test_cli_exit_codes`, `test_downloader`, `test_pipelined_dataminer`, `test_manifest_integrity`, `test_bundle_content_filter`), offline + live read-only smoke check, Ruff (`0` added), zero-JP scan, `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), `1.0.148` version/doc sync, commit, and push.
- **Stage 3 — Lead Web AI:**
  - PR `#203`, Windows + Ubuntu CI green, squash-merge `v1.0.148`, post release link + `--content-profile images` erratum (if Option A selected) to `Quria/Comms/` and `Misora/Comms/`.
