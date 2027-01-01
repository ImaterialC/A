# Implementation Plan — Marathon Track 3 of 6 (Rev 3 — Ultra-Surgical Precision)
## Pipeline, Delta Generation Safety, Canonical Media Retry Paths, Config/Lock/Downloader Resilience & Media/Renamer Transactions (`S03` + `S05`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Active Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 2 `checkpoint(2/6)`). Leave `D:\Kyouka-Asset-Explorer` untouched.
- **Audit Evidence Closed by Track 3:**
  - `S03`: `GPT S03-01`..`S03-07`, `Qwen S03-01`..`S03-08`, `S03-11`, `S03-12`, `S03-14a`, `S03-14d` (`S03-15c` verified already fixed on real `requests.Response` in `a99faa24`).
  - `S05`: `GPT S05-01`..`S05-05` (with `S05-04` `frame_time` diagnostic warning, zero speculative `adelay`), `Qwen Low` (`usm_audio` inner cancel).
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - Qwen S05 `CRITICAL` (`cysp2skel`) & `HIGH` (`atlas_utility` `offsets:`) — adjudicated FALSE POSITIVES.
  - Qwen S05 `MEDIUM` (`bundle_renamer._canonical` uppercase preservation) — adjudicated BY-DESIGN (`tests/test_bundle_renamer.py:64`).
  - `tests/test_local_bundle_reuse.py:92` deliberate `OSError("Concurrent destination")` on competing mismatched bytes — preserve untouched.
  - `tests/test_bundle_renamer.py:157` expects plain `OSError` from `os.link` in `rename_no_clobber` to propagate — preserve untouched.
  - `src/downloader.py::get()` cycle-free `weakref.finalize` + `unbound_close` (`a99faa24`, `test_get_stream_gc_releases_active_http_without_gc_collect`) — already cycle-free on real `requests.Response`; do NOT regress it!
  - Do NOT introduce a WAL `pending` state machine in `bundle_renamer.py` or break `.kyouka_bundle_rename_journal.json` schema v1.
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 0. Fifteen Live-Source Traps & Exact Invariants Locked in Rev 3

Every seam below was verified verbatim against live source commits (`PR #212`, `PR #207`, `PR #203`, `PR #200`, `PR #196`, `PR #192`, `PR #169`, `PR #75`, `PR #74`, `PR #66`, `PR #62`, `a99faa24`, `73607697`):

1. **Exact `ManifestTarget.to_dict()` & `pending_master_translation_records` equality assertions (`tests/test_delta_update.py:304-307`):**
   - Existing tests assert `saved["manifest_targets"] == [target("keep.unity3d").to_dict()]`, `saved["pending_targets"] == [keep.to_dict()]`, and `saved["pending_master_translation_records"] == [record]` (where legacy `record` has only `table`, `row_key`, `identifiers`).
   - **Lock:** Do **NOT** inject extra synthetic keys into `ManifestTarget.to_dict()` dicts inside `saved["pending_targets"]`! `ManifestTarget.to_dict()` ALREADY persists `content_hash` and `size` — match generation in `resolve_delta_targets()` via `(identity, content_hash, size)` (zero schema drift!). In `resolve_master_translation_records()`, match `(table, row_key, row_hash/new_hash)` using `ChangedMasterRecord`'s existing hash field when BOTH stored and completed carry it, falling back to `(table, row_key)` ONLY when the stored legacy dict lacks a hash.
2. **Delta partial-manifest carry-forward MUST NOT break legitimate removal tests (`S03-01` vs `S03-05`):**
   - Unit tests routinely pass `current_targets=[target("keep.unity3d")]` (no sound/movie entries) and expect absent targets to be treated as removed.
   - **Lock:** Add explicit optional keyword args `present_manifest_names: Iterable[str] | None = None` and `failed_manifest_names: Iterable[str] = ()` to `prepare_delta_plan(...)`. Carry forward prior baseline & pending entries ONLY for manifests explicitly omitted from `present_manifest_names` or named in `failed_manifest_names` (emitting one warning). Default (`None` / `()`) preserves exact existing diff semantics.
   - Persist `"manifest_baseline_initialized": True` at top level of `.kyouka_delta_state.json`, and compute `manifest_baseline_available = bool(state.get("manifest_baseline_initialized")) or bool(old_targets)` (`S03-05`).
3. **Delta lock-hold trim MUST preserve DB snapshot freshness (`Qwen S03-06`):**
   - Computing `build_master_record_snapshot()` completely outside `_state_transaction_lock` could write a stale snapshot if another process updated `master.db` while waiting on the lock.
   - **Lock:** Stat `master_db_path` (`pre_stat = (st_size, st_mtime_ns)`) and compute `pre_master = build_master_record_snapshot(master_db_path)` **outside** `_state_transaction_lock`. Inside the lock, re-stat `master_db_path`; reuse `pre_master` when unchanged, and re-snapshot inside the lock ONLY if `master.db` changed while waiting!
4. **Canonical `awb/` & `usm/` retry paths WITHOUT breaking `failed_record_identity()` or telemetry (`S03-02`, `73607697`, `PR #196`):**
   - Do **NOT** add `"local_path"` to CDN records in `failed_record_for_target()` (changing `"local_path"` changes `failed_record_identity()` against existing queues!).
   - **Lock:** Add idempotent `canonical_media_storage_path(raw_path: str, subdir: str) -> PurePosixPath` in `src/manifests/abstract_manifest.py` (no-op if `pure.parent.name.casefold() == subdir.casefold()`), and use it in `SoundManifest._read("awb")`, `MovieManifest._read("usm")`, and `retry_planner.build_retry_target()` passing `raw_path=raw_path`:
     - `SoundFile(canonical_media_storage_path(raw_path, "awb"), hash_, size, base_dir=base_dir, raw_path=raw_path)`
     - `MovieFile(canonical_media_storage_path(raw_path, "usm"), hash_, size, base_dir=base_dir, raw_path=raw_path)`
     - `item.path` resolves to `<base>/v/awb/...` & `<base>/m/usm/...`, while `item.raw_path`, `failed_record_identity`, and `item_canonical_telemetry_id` stay 100% consistent! *(Final Chores note: update synthetic retry fixtures in `test_dataminer_planners.py` and `test_progress_telemetry.py` from `v/*.awb` to `v/awb/*.awb`.)*
5. **Universal duplicate-destination guard ordering inside `Dataminer._run_pipeline()` (`S03-03`, `fd000518`, `939f8ca4`):**
   - `summary.total_targets`, `sync_order`/`sync_state`, `RawCleanup(output_dir, targets)`, and `batch_start` telemetry ALL depend on the final `targets` list!
   - **Lock:** Perform the universal resolved-destination uniqueness check & identical-row deduplication **BEFORE** computing `summary.total_targets`, `sync_order`, `sync_state`, `RawCleanup`, and `batch_start` telemetry! Fail closed (`ValueError`) whenever `target_identities` is non-empty OR two targets map to the same resolved path with differing `(kind, raw_path, hash, content_md5, size)`. Only deduplicate exact identical rows in non-exact filter runs (logging a concise info notice).
6. **`runtime_state_path()` locked migration MUST NOT create stray `.lock` files on clean dirs (`GPT S03-06`):**
   - `tests/test_version_finder.py` and `tests/test_runtime_state_paths.py` expect no `.lock` file when neither canonical nor legacy CWD file exists!
   - **Lock:** Inside `runtime_state_path(filename, *, migrate=True)`, check `if not legacy.is_file(): return canonical` **BEFORE** acquiring `process_file_lock(canonical.with_name(f".{canonical.name}.lock"))`. Only when `migrate is True and legacy.is_file() and not canonical.exists()`, acquire the lock, re-check `if canonical.exists(): return canonical`, stage via `staged_path(canonical)`, and promote via no-clobber (`os.rename` on Windows, `os.link`+`os.unlink` on POSIX) so fresh canonical state is never overwritten!
7. **`process_file_lock()` 1-arg signature & Windows contention test seam (`tests/test_dataminer_planners.py:83-99`):**
   - Existing test calls `process_file_lock(path)` with 1 positional arg, mocks `msvcrt.locking` to raise `[EACCES, EAGAIN, EDEADLK, None, None]` + mocks `src.config.time.sleep`, and asserts `sleep.call_count == 3` and `[LK_NBLCK]*4 + [LK_UNLCK]`.
   - **Lock:** Keep `process_file_lock(lock_path: Path, *, timeout: float | None = 30.0, cancel_event: threading.Event | None = None)`. Raise `TimeoutError` on deadline expiry and raise a cancellation error if `cancel_event.is_set()` on BOTH Windows (`LK_NBLCK`) and POSIX (`LOCK_EX | LOCK_NB` when `timeout is not None or cancel_event is not None`).
8. **`RuntimeSettings.load()` strict per-field ASCII integer parsing (`Qwen S03-02`, `GPT S03-07`):**
   - Reject `bool`, `float`, Unicode non-ASCII digits (`"²"`, `"①"`), and double signs (`"+-5"`) via `_parse_strict_int(raw)` (`isinstance(raw, int) and not isinstance(raw, bool)` or `re.fullmatch(r"[+-]?[0-9]+", raw.strip())`). Reset ONLY the single malformed field (including `version` and `max_unknown_size_*`) to its default; never wipe unrelated preferences. Reject `"\x00"` in string path fields per-field. Acquire `_SETTINGS_LOCK` (`RLock`) in `RuntimeSettings.load()` (zero disk write, reentrant-safe).
9. **`IncompleteTransferError(DownloadIntegrityError)` + `cli_json_reports` parity (`Qwen S03-05`, `939f8ca4`):**
   - Define `class IncompleteTransferError(DownloadIntegrityError): pass` in `src/downloader.py`. Raise it ONLY for short-read EOF truncation (`bytes_written < expected_size` in `download()` and `len(buffer) < expected_size` in `fetch_text()`); keep size-overrun (`next_size > expected_size`) and MD5 mismatch as permanent `DownloadIntegrityError`.
   - Return `True` for `IncompleteTransferError` BEFORE `False` for `DownloadIntegrityError` in `RobustDownloader._is_retryable_error()`, AND classify `"IncompleteTransferError"` BEFORE `"DownloadIntegrityError"` in `src/cli_json_reports.py::classify_exception()` (`stage=default_stage, cause_code="transport_error", retryable=True`).
10. **`SoundFile.convert()` 3-phase transactional commit using `staging_dir` backups & deferred `note_output`/`record_written_output` (`S05-02`, `6e418c36`, `939f8ca4`):**
    - `staging_dir` (`TemporaryDirectory(prefix=".kconv-...", dir=extract_dir)`) is ALREADY on the same filesystem inside `extract_dir`!
    - **Lock:**
      - Phase 1 (Backup): when `should_overwrite=True`, for any `target` in `planned_outputs` where `target.exists()`, move `target.replace(staging_dir / f".bkp-{idx}-{target.name}")` and record `(backup_path, target)`.
      - Phase 2 (Install): check `cancel_event.is_set()` before each move, execute `source.replace(target)`, and append `target` to `installed_new` (if not backed up). On ANY `BaseException` (`OSError`, `ExternalProcessCancelledError`, etc.): unlink every `target` in `reversed(installed_new)`, restore `backup_path.replace(target)` for every `(backup_path, target)` in `reversed(backups)`, and re-raise — BEFORE `TemporaryDirectory.__exit__` cleans up `staging_dir`!
      - Phase 3 (Record): ONLY AFTER every track in `planned_outputs` succeeded cleanly, invoke `note_output(output_file)`, `record_written_output(output_file)`, and `on_log("success", ...)` for each installed file (zero phantom outputs leaked into `RawCleanup` or JSON reports!).
11. **`bundle_renamer.py` preflight + reverse rollback + accurate `rows`/`counts`/`batch_id`/`corrupt` restore (`S05-03`, `PR #207`):**
    - Notice in `_execute()`: for `undo=True`, line 480 already swapped `src, dst = dst, src`, so `moves` ALWAYS stores `(before_path, after_path, size, digest)` — meaning `rename_no_clobber(after_path, before_path)` reverses BOTH `apply` AND `revert` identically!
    - **Lock:** Inside `process_file_lock(lock)`:
      1. Preflight journal path writability (`_journal(root)` + verify `staged_path(journal)` can be created/unlinked) BEFORE the first move.
      2. Track `(row_index, src, dst, size, digest)` for every completed move.
      3. In `finally:`, if `moves` is non-empty and `_save(journal, doc)` fails with `(OSError, ValueError)`:
         - If `corrupt` backup was just moved (`rename_no_clobber(journal, backup)`), attempt best-effort `rename_no_clobber(backup, journal)` restore.
         - Roll back `reversed(moves)` via `rename_no_clobber(dst, src)`: for each cleanly rolled-back move, update `rows[row_index]` to `status="error", reason="Rolled back after journal save failure"`; collect any move that failed rollback into `stuck_moves`.
         - Run `update_bundle_local_paths(db, stuck_moves)` ONLY when `stuck_moves` is non-empty.
         - Set `outcome = "error"` and `batch_id = None` (when `not undo`) if `not stuck_moves`, else `outcome = "partial"`, and report exact rolled-back vs unrecovered counts + journal error in `RenameReport.error`!
12. **`usm_audio.py` exact 32-byte header layout (`S05-01`, `S05-04`, `PR #212`):**
    - Byte 8 (`header[8]`) is unknown; byte 9 (`header[9]`) is the 1-byte payload offset (`offset = start + 8 + header[9]`); bytes `16:20` are big-endian uint32 `frame_time`.
    - Check `cancel_event.is_set()` and `time.monotonic() >= deadline` inside the inner 64 KiB payload copy loop.
    - Record first `frame_time` per channel on `kind == 0`; when `len(tracks) >= 2` and any stem has non-zero or mismatched initial `frame_time`, log a concise warning via `logging.getLogger(__name__).warning(...)` (no speculative `adelay`).
13. **`Cysp2Skel._unit_class_data` monkeypatch seam (`S05-05`, `tests/test_cysp2skel.py:117, 195`):**
    - Keep class attribute `_unit_class_data = None` read-only at runtime (`if type(self)._unit_class_data is not None: return type(self)._unit_class_data`); store real per-MDB cache in new `__slots__` entry `"_instance_unit_class_data"` (`None` in `__init__`).
14. **`RawCleanup` `256` cap parity & `id(item)` lifetime guard (`src/raw_cleanup.py`, `Qwen S03-11`, `S03-12`):**
    - Fix L79 `len(outputs) > _MAX_OUTPUTS` → `len(outputs) >= _MAX_OUTPUTS`.
    - Store `item: Any` on `_Original` so `id(item)` cannot be recycled by GC mid-run.
15. **Windows `PermissionError` retry helpers for `config.py` & `failed_task_store.py` (`Qwen S03-03`):**
    - Add small stdlib helpers `replace_file_with_retry(src, dst)` and `read_text_with_retry(path)` (and `unlink_with_retry(path)`) in `src/config.py`: on `os.name == "nt"`, retry transient `PermissionError` up to 5× with 20–50 ms sleeps; zero retries on non-Windows or non-`PermissionError` exceptions. Use in `RuntimeSettings.load`/`save` and `failed_task_store.load`/`save`/`clear`.

---

## 1. Exact File-by-File Implementation Checklist

- **`src/delta_update.py`:**
  1. Generation-aware `resolve_delta_targets()` matching `(identity, content_hash, size)` (no extra keys added to `ManifestTarget.to_dict()`).
  2. Generation-aware `resolve_master_translation_records()` matching `(table, row_key, row_hash/new_hash)` when both sides carry a non-empty hash, with legacy `(table, row_key)` fallback when stored dict omits hash.
  3. Explicit optional `present_manifest_names: Iterable[str] | None = None` & `failed_manifest_names: Iterable[str] = ()` in `prepare_delta_plan()` carrying forward absent/failed manifest baseline + pending items with warning.
  4. Persist `"manifest_baseline_initialized": True` and compute `manifest_baseline_available = bool(state.get("manifest_baseline_initialized")) or bool(old_targets)`.
  5. Snapshot `master_db_path` outside `_state_transaction_lock` with in-lock `stat()` freshness re-check; replace `O(changes × targets)` verification scan (`L1100-1111`) with single-pass token index map.
  6. Move `records = list(records)` BEFORE opening SQLite in `export_changed_master_translation_entries()`, returning `(0, None)` early if empty; remove dead no-op translator-field loop (`L679-686`).
- **`src/manifests/abstract_manifest.py`, `src/manifests/sound_manifest.py`, `src/manifests/movie_manifest.py`, `src/retry_planner.py`:**
  - Add idempotent `canonical_media_storage_path(raw_path: str, subdir: str) -> PurePosixPath` in `abstract_manifest.py`; wire into `SoundManifest`, `MovieManifest`, and `retry_planner.build_retry_target()` (passing `raw_path=raw_path`; do NOT alter `failed_record_for_target()` CDN schema).
- **`src/dataminer.py`:**
  - Move and generalize the destination-collision check in `_run_pipeline()` so it runs for **every** invocation BEFORE `summary.total_targets`, `sync_order`/`sync_state`, `RawCleanup`, and `batch_start` telemetry (fail closed on `target_identities` or differing provenance; deduplicate exact identical rows cleanly in non-exact filter runs).
- **`src/config.py` & `src/failed_task_store.py`:**
  - `_parse_strict_int` per-field parsing (all ints, `version`, `max_unknown_size_*`), NUL-free path field sanitization, `_portable_paths` drive-relative & `".."` guard, `_SETTINGS_LOCK` in `RuntimeSettings.load()`, `replace_file_with_retry`/`read_text_with_retry`/`unlink_with_retry` on Windows, bounded/cancellable `process_file_lock(..., *, timeout=30.0, cancel_event=None)`, and locked no-clobber legacy migration in `runtime_state_path()` (ONLY when `migrate=True and legacy.is_file() and not canonical.exists()`).
- **`src/downloader.py` & `src/cli_json_reports.py`:**
  - Add `IncompleteTransferError(DownloadIntegrityError)` for short-read EOF in `download()` & `fetch_text()`, retryable in `RobustDownloader._is_retryable_error()`, and `retryable=True` (`transport_error`) in `cli_json_reports.classify_exception()`. Leave `RobustDownloader.get()`'s verified `weakref.finalize` path intact.
- **`src/raw_cleanup.py`:**
  - Fix L79 `>= _MAX_OUTPUTS` and retain `item` reference inside `_Original`.
- **`src/files/usm_audio.py`, `src/files/sound_file.py`, `src/bundle_renamer.py`, `src/cysp2skel.py`:**
  - `usm_audio.py`: 1-byte `header[9]` offset + inner-loop cancel/deadline + non-zero/staggered `frame_time` warning.
  - `sound_file.py`: 3-phase transactional multi-WAV commit with `staging_dir` backups, reverse rollback on error/cancel, and deferred `note_output`/`record_written_output`/`on_log`.
  - `bundle_renamer.py`: pre-move journal writability preflight + reverse-order rollback on `_save()` failure (including `corrupt` backup restore, accurate `rows`/`counts`/`batch_id`, and inventory skip when rolled back).
  - `cysp2skel.py`: keep class-level `_unit_class_data = None` read-only at runtime (`tests/test_cysp2skel.py` seam) + per-instance `_instance_unit_class_data` slot.

---

## 2. Files Strictly in Scope (Track 3 of 6)

- `src/delta_update.py`
- `src/manifests/abstract_manifest.py`, `src/manifests/sound_manifest.py`, `src/manifests/movie_manifest.py`
- `src/retry_planner.py`
- `src/dataminer.py` *(ONLY `_run_pipeline()` universal destination-collision check & pre-summary ordering)*
- `src/config.py`, `src/failed_task_store.py`, `src/downloader.py`, `src/cli_json_reports.py` *(4-line `IncompleteTransferError` check ONLY)*, `src/raw_cleanup.py`
- `src/files/usm_audio.py`, `src/files/sound_file.py`, `src/bundle_renamer.py`, `src/cysp2skel.py`

**Strictly OUT OF SCOPE for Track 3:**
- `src/gui.py`, `src/ui/*`, `src/cli.py`, `src/db_browser.py`, `src/master_db_translation.py`, `src/translation_export.py`, `src/asset_bundle.py`, `src/parser_lab.py`, `src/metadata_*`, `src/atlas_utility.py`, `src/local_bundle_reuse.py` (keep `tests/test_local_bundle_reuse.py` untouched).
- Any `tests/*` edits/runs, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect live code in `D:\Kyouka-audit-marathon` and **challenge, simplify, or propose a cleaner solution** on any of these points:

1. **Delta `ChangedMasterRecord` hash field name (`Trap 1`):** Verify the exact field name serialized by `ChangedMasterRecord.to_dict()` in live `src/delta_update.py` (`new_hash` vs `row_hash` vs `content_hash`) so `resolve_master_translation_records()` matches the real schema field with zero drift!
2. **Delta `prepare_delta_plan()` cached-DB skip check (`Trap 3`):** Verify live whether `prepare_delta_plan()` currently skips DB snapshotting based on `old_state`'s cached DB SHA-256 — if yes, check the cached SHA-256 cheaply or compute the DB file SHA-256 outside the lock before deciding whether to scan tables so warm runs stay instant!
3. **`SoundFile.convert()` `previous_output_signatures` + `staging_dir` backups (`Trap 10`):** Inspect live `src/files/sound_file.py` around `previous_output_signatures` (`test_success_exit_without_refreshing_existing_audio_output_is_a_failure`) to ensure moving pre-existing targets into `staging_dir` happens **AFTER** vgmstream finishes and passes the refreshed-output check (never before vgmstream runs!).
4. **`Dataminer._run_pipeline()` duplicate targets with `sync_recorder` (`Trap 5`):** Verify whether deduplicating exact identical manifest rows before `sync_order` could ever confuse a `--manifest --json` caller expecting `match_count` parity, or whether deduplicating before `summary.total_targets` + logging a warning is strictly cleaner than crashing on duplicate manifest rows.
5. **`process_file_lock()` cancellation exception type (`Trap 7`):** Choose the cleanest stdlib exception when `cancel_event.is_set()` inside `process_file_lock` (e.g., `InterruptedError`, which is an `OSError` subclass so existing `except OSError:` handlers remain compatible without creating circular imports!).

---

## 4. Track 3 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 3.
   - Run `git diff --check` and confirm zero raw Japanese characters in all added/modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon` directly on top of Track 2 `checkpoint(2/6)`:
   - `checkpoint(3/6): harden Delta generation/locks, canonical media retry paths, config/downloader resilience, and media/renamer transactions`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track3-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 4 (S02+S04) — TESTS DEFERRED]`, listing local checkpoint SHA (`3/6`), changed files, decisions on §3 critique items, and the Remaining Verification checklist for the Final Chores Session (explicitly noting the `v/awb/*.awb` fixture alignment for `tests/test_dataminer_planners.py` and `tests/test_progress_telemetry.py`).
