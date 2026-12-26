# Kyouka `v1.0.148` Implementation Report — Unified CLI JSON Interfaces (`--list-bundles --json`, `--manifest ... --json`, `--bundle-list`)

- **Date:** 2026-12-27
- **From:** Smart Agent (Core Implementation Pass)
- **To:** Chores Agent (Verification, Version/Doc Sync, Commit & Push) → Lead Web AI (PR, Hosted CI & Merge)
- **Worktree / Branch:** `D:\Kyouka-v148` on `feat/cli-texture-inventory-sync-json` (branched from `origin/main` @ `ba71a54bb896e793b845dd28651afdc1a57c1c1d`, `v1.0.147`)
- **Primary Workspace:** `D:\Kyouka-Asset-Explorer-Beta` left untouched
- **Approved Plan:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-cli-texture-inventory-and-sync-json-plan-rev2.md` (`fcc01e0a`)

---

## Summary of Changes

Implemented Sections 6.1–6.6 of the approved Rev 2 plan with all three confirmed decisions (canonical `--content-profile images`, `--bundle-list <path>` included, additive `effective_settings` and `results[]` provenance fields included):

### New Files
- `src/cli_json_reports.py`: Stdlib-only schema-v1 dataclasses (`CliJsonError`, `BundleInventoryEntry`, `BundleInventoryResult`, `IntegrityCheckReport`, `BundleSyncItemResult`, `BundleSyncReport`), URL/`pool_token` error redactor (`sanitize_cli_error_message`), exception classifier (`classify_exception`, `classify_conversion_error_messages`), path-safe relativizer (`safe_relative_posix`), bounded `--bundle-list` reader (`load_bundle_name_list`), and dedicated `ContextVar` conversion output tracker (`capture_conversion_outputs`, `record_written_output`, `record_existing_output`).
- `tests/test_cli_bundle_json.py`: Focused zero-network, zero-JP regression suite covering `--list-bundles --json`, `--manifest ... --json` (both Quria texture sync and Misora story/lipsync `--no-convert` flows), `--bundle-list`, zero-disk-write verification (including legacy CWD `versions.json`), subprocess import isolation (no `tkinter`/`src.gui`/`UnityPy`/`PIL`/`pystray`), entrypoint `_ensure_requests()` JSON fallbacks, error redaction, and argparse exit-2 matrix.

### Modified Files
- `src/config.py`: Added `migrate: bool = True` to `runtime_state_path()` so read-only callers never create directories or migrate legacy CWD `versions.json`.
- `src/version_finder.py`: Added `read_only: bool = False` to `get_cached_version()`, `read_only_cache: bool = False` to `_discover_version()`, `get_latest_version_detailed(..., persist_cache=True)`, and `persist_cache: bool = True` to `get_latest_version()`.
- `src/downloader.py`: Added `RobustDownloader.fetch_text()` for in-memory bounded text fetching with zero disk writes (reusing retry, timeout, cancel, and size/MD5 checks). `RobustDownloader.download()` signature and `DownloadStatus` return remain unchanged.
- `src/manifests/abstract_manifest.py`, `src/manifests/asset_manifest.py`, `src/manifests/manifest.py`, `src/manifests/sound_manifest.py`, `src/manifests/movie_manifest.py`: Added `errors_out` to `parse_manifest_row()`, shared `_parse_lines(..., parse_errors=None)`, and `AbstractManifest.read_in_memory(downloader, parse_errors=None)`.
- `src/files/bundle_file.py`, `src/monobehaviour_extractors.py`, `src/files/sound_file.py`, `src/files/movie_file.py`: Recorded newly written derivative paths beside `note_output()` and existing-skipped derivative paths at non-overwrite skip branches.
- `src/dataminer_workers.py`: Extended `_convert_target_worker()` with opt-in `"capture_paths"` / `"cleanup_and_paths"` 8th payload modes (preserving existing 7-tuple and `RawCleanup` `True` payloads unchanged).
- `src/dataminer.py`: Added `Dataminer.list_bundles_readonly()`, extended `DataminePreview` (`manifest_errors`, `cancelled`, `policy_skipped_bundles`), added `bundle_names` support to `preview_targets()`/`datamine()`, and added opt-in `sync_recorder` to `datamine()`/`_run_pipeline()` tracking per-bundle download status, honest `integrity_checks`, `bundle_path`, `size_bytes`, `content_md5`, `conversion_status`, `output_paths`, and sanitized errors.
- `src/cli.py`: Added `--list-bundles`, `--bundle-list`, relaxed `--json` to allow `--update-master-db`/`--list-bundles`/`--manifest`, rejected `--convert --no-convert` and `--version <= 0`, and implemented `_run_list_bundles()` and `_run_sync_bundles_json()` with `stdout -> stderr` isolation and `getattr(args, ...)` backward compatibility.
- `priconne_asset_extractor.py`: Extended `_ensure_requests()` JSON error fallback for `--list-bundles --json` and `--manifest ... --json` (including `--manifest=...`), and updated `--gui`/`--cli` gating so headless JSON/inventory commands are never hijacked.

### Out-of-Scope Confirmation
`src/gui.py`, `src/ui/*`, `src/db_updater.py`, `src/cdb_*`, `src/coneshell_v3.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/delta_update.py`, and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`) were left untouched.

---

## Verification Status

- **Verified:** `py -3.12 -m py_compile` passed with exit `0` on all 18 touched/new `.py` files in `D:\Kyouka-v148`.
- **Unverified (left for Chores Agent per hard stop):** unit tests (`tests/test_cli_bundle_json.py` and existing suites), Ruff lint, zero-JP scan, `compileall`, full unittest discovery, live read-only `--list-bundles --json` smoke check, `v1.0.148` version/doc sync, and Git commit/push/cleanup.

---

## Remaining Verification Checklist for Chores Agent

1. Focused suites in `D:\Kyouka-v148`:
   - `py -3.12 -m unittest tests/test_cli_bundle_json.py tests/test_cli_update_master_db.py tests/test_cli_exit_codes.py tests/test_downloader.py tests/test_pipelined_dataminer.py tests/test_manifest_integrity.py tests/test_bundle_content_filter.py -v`
2. Compile, lint, and full discovery in `D:\Kyouka-v148`:
   - `py -3.12 -m compileall -q src tests priconne_asset_extractor.py kyouka_asset_explorer.py`
   - Ruff check on touched/new files (`0` added findings)
   - Full unittest discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`
3. Offline CLI `--help` + optional live read-only `--list-bundles --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_name_1001\.unity3d$" --json` smoke check (confirming exit `0`, single-line UTF-8 JSON, and zero files created in working directory).
4. Version & doc sync to `1.0.148` (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/ARCHITECTURE.md`, `docs/ledger/DOWNLOAD_PIPELINE.md`).

---

```text
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: src/cli_json_reports.py (new), tests/test_cli_bundle_json.py (new), priconne_asset_extractor.py, src/cli.py, src/config.py, src/version_finder.py, src/downloader.py, src/dataminer.py, src/dataminer_workers.py, src/monobehaviour_extractors.py, src/manifests/{abstract_manifest,asset_manifest,manifest,sound_manifest,movie_manifest}.py, src/files/{bundle_file,sound_file,movie_file}.py (all in D:\Kyouka-v148 on feat/cli-texture-inventory-sync-json)
- Test Focus: --list-bundles --json zero-disk-write & import isolation, --manifest ... --json Quria PNG written/skipped_existing/skipped_by_policy/no_matching_images & Misora story/lipsync --no-convert bundle_path/zero-UnityPy isolation, --bundle-list exact literal matching & bounds, integrity/transport/404/partial/cancel/manifest-error exit codes, URL & pool_token redaction, backward compatibility of test_cli_update_master_db.py and test_cli_exit_codes.py
- Remaining Chores: Run focused + full unittest suites, compileall, Ruff, CLI smoke check, v1.0.148 version/doc sync, commit, push, PR/merge & worktree cleanup (all unverified except py_compile)
```
