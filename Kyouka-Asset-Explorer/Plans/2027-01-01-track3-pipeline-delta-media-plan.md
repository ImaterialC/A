# Implementation Plan — Marathon Track 3 of 6 (Rev 2 — Deep Surgical Precision)
## Pipeline, Delta Generation Safety, Canonical Media Retry Paths, Config/Lock/Downloader Resilience & Media/Renamer Transactions (`S03` + `S05`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Active Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 2 `checkpoint(2/6)`). Leave `D:\Kyouka-Asset-Explorer` untouched.
- **Audit Evidence Closed by Track 3:**
  - `S03`: `GPT S03-01`..`S03-07`, `Qwen S03-01`..`S03-08`, `S03-11`, `S03-12`, `S03-14a`, `S03-14d`, `S03-15c`.
  - `S05`: `GPT S05-01`..`S05-05` (with `S05-04` diagnostic warning without speculative adelay math), `Qwen Low` (`usm_audio` inner cancel).
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - Qwen S05 `CRITICAL` (`cysp2skel`) & `HIGH` (`atlas_utility` `offsets:`) — adjudicated FALSE POSITIVES.
  - Qwen S05 `MEDIUM` (`bundle_renamer._canonical` uppercase preservation) — adjudicated BY-DESIGN (`tests/test_bundle_renamer.py:64`).
  - `tests/test_local_bundle_reuse.py:92` deliberate `OSError("Concurrent destination")` on competing mismatched bytes — do NOT weaken that error.
  - `tests/test_bundle_renamer.py:157` expects plain `OSError` from `os.link` in `rename_no_clobber` to propagate — do NOT swallow generic `OSError`.
  - Do NOT build a WAL `pending` state machine in `bundle_renamer.py` or break `.kyouka_bundle_rename_journal.json` schema v1.
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 0. Twelve Live-Source Traps & Invariants Locked in Rev 2

Every seam below was verified verbatim against live commits (`PR #207`, `PR #203`, `PR #200`, `PR #196`, `PR #192`, `PR #169`, `PR #75`, `PR #74`, `PR #66`, `PR #62`, `PR #212`, `73607697`, `a99faa24`):

1. **Delta `ManifestTarget` & `ChangedMasterRecord` legacy schema symmetry (`src/delta_update.py`):**
   - `ManifestTarget` carries `(manifest_name, kind, asset_name, cdn_path, local_path, content_hash, size, reason, tags, evidence)` and `tests/test_delta_update.py` asserts exact dict round-trips (`saved["manifest_targets"] == [t.to_dict()]`). Legacy `pending_master_translation_records` entries may omit `row_hash`.
   - **Lock:** Match generations in `resolve_delta_targets()` via `(identity, content_hash, size)` (removing a persisted pending entry ONLY when stored `content_hash` and `size` match the completed target — preserving any newer generation prepared by another process!). Match `resolve_master_translation_records()` via `(table, row_key, row_hash)` when both sides carry a non-empty `row_hash`, falling back cleanly to `(table, row_key)` ONLY when the stored legacy record lacks `row_hash`.
2. **Delta partial-manifest carry-forward MUST NOT break legitimate removal tests (`S03-01` vs `S03-05`):**
   - Existing unit tests pass `current_targets=[target("keep.unity3d")]` (asset_bundle only) and expect genuinely removed targets to drop. Inferring "sound manifest failed because 0 sounds were passed" would break legitimate removal tests!
   - **Lock:** Add explicit optional keyword args `present_manifest_names: Iterable[str] | None = None` and `failed_manifest_names: Iterable[str] = ()` to `prepare_delta_plan(...)`. Carry forward pending targets + prior baseline entries ONLY for manifests explicitly omitted from `present_manifest_names` or listed in `failed_manifest_names` (emitting a clear warning). Default (`None` / `()`) preserves exact existing diff semantics.
   - Separately persist `"manifest_baseline_initialized": True` on save, and compute `manifest_baseline_available = bool(state.get("manifest_baseline_initialized")) or bool(old_targets)` so a valid empty prior baseline is never treated as uninitialized (`S03-05`).
3. **Delta lock-hold trim MUST NOT introduce a stale Master DB snapshot race (`Qwen S03-06`, `PR #192`):**
   - Moving `build_master_record_snapshot()` completely before `_state_transaction_lock` could let Process A wait behind Process B (which updated `master.db`) and then write an older snapshot!
   - **Lock:** Compute `(pre_stat, current_master)` **outside** `_state_transaction_lock`, then **inside** the lock re-check `db_path.stat()` (`st_size`, `st_mtime_ns`) and `old_state` truth_version; re-snapshot inside the lock ONLY if `master.db` changed while waiting (zero race, <5 ms lock hold in 99.9% of runs!).
4. **`retry_planner.build_retry_target()` canonical `awb/` & `usm/` paths WITHOUT changing `failed_record_identity()` (`S03-02`, `73607697`, `PR #196`):**
   - `SoundManifest._read()` builds `SoundFile(new_path.parent / "awb" / new_path.name, new_hash, size, base_dir=..., raw_path=path)`; `MovieManifest._read()` inserts `"usm"`.
   - Do **NOT** add `"local_path"` to CDN records in `failed_record_for_target()` (that would alter `failed_record_identity()` against legacy records!).
   - **Lock:** Extract shared idempotent `canonical_media_storage_path(raw_path: str, subdir: str) -> PurePosixPath` (no-op if `pure.parent.name.casefold() == subdir.casefold()`), use it in `SoundManifest`, `MovieManifest`, and `retry_planner.build_retry_target()`:
     - `SoundFile(canonical_media_storage_path(raw_path, "awb"), hash_, size, base_dir=base_dir, raw_path=raw_path)`
     - `MovieFile(canonical_media_storage_path(raw_path, "usm"), hash_, size, base_dir=base_dir, raw_path=raw_path)`
     - Both `item.path` (`<base>/v/awb/...`) AND `item.raw_path` (`v/...`) stay 100% consistent with manifests, `failed_record_identity`, and telemetry! *(Note for Final Chores: update synthetic `ready_sound = SoundFile("v/ready.awb", ...)` in restored `tests/test_dataminer_planners.py:399` to `v/awb/ready.awb`.)*
5. **Universal duplicate-destination guard in `Dataminer._run_pipeline()` (`S03-03`):**
   - Do NOT break exact-queue collision rejection (`target_identities`) or `tests/test_local_bundle_reuse.py`!
   - Always check resolved `Path(item.path).resolve()` across ALL `(kind, item)` in `targets`: fail closed with `ValueError` whenever `target_identities` is non-empty OR two targets map to the same destination with differing `(kind, raw_path, hash, content_md5, size)`; cleanly deduplicate only exact duplicate rows in non-exact filter runs (logging an info notice).
6. **`process_file_lock()` signature & Windows contention test seam (`src/config.py`, `tests/test_dataminer_planners.py:83-99`):**
   - Existing test calls `process_file_lock(path)` with 1 positional arg, patches `msvcrt.locking` to raise `[EACCES, EAGAIN, EDEADLK, None, None]` and `src.config.time.sleep`, and asserts `sleep.call_count == 3` and `[LK_NBLCK]*4 + [LK_UNLCK]`.
   - **Lock:** Add keyword-only defaults `*, timeout: float | None = 30.0, cancel_event: threading.Event | None = None`. Keep the exact `LK_NBLCK` / `LOCK_EX | LOCK_NB` retry loop; raise `TimeoutError` when `time.monotonic() >= deadline`, and raise a cancellation error if `cancel_event.is_set()`.
7. **`IncompleteTransferError(DownloadIntegrityError)` retryability vs MD5 permanence & `cli_json_reports` (`src/downloader.py`, `src/cli_json_reports.py`):**
   - Both `download()` and `fetch_text()` currently raise `DownloadIntegrityError` for short-read truncation (`bytes_written < expected_size`), which `_is_retryable_error` rejects as permanent (0 retries) and `cli_json_reports.classify_exception()` labels `retryable=False`.
   - **Lock:** Define `class IncompleteTransferError(DownloadIntegrityError): pass`, raise it ONLY for short-read EOF truncation (`bytes_written < expected_size` / `len(buffer) < expected_size`), keep size-overrun (`next_size > expected_size`) and MD5 mismatch as non-retryable `DownloadIntegrityError`, return `True` for `IncompleteTransferError` in `RobustDownloader._is_retryable_error()`, AND handle `"IncompleteTransferError"` before `"DownloadIntegrityError"` in `src/cli_json_reports.py::classify_exception()` (`stage="download"`, `cause_code="transport_error"`, `retryable=True`).
8. **`SoundFile.convert()` transactional multi-WAV rollback MUST defer `note_output()` & `record_written_output()` (`src/files/sound_file.py:295-310`, `S05-02`):**
   - Calling `note_output()` (`RawCleanup`) or `record_written_output()` (`cli_json_reports`) inside the install loop leaks rolled-back paths into `RawCleanup` and JSON reports if track 2 fails!
   - **Lock:** Three-phase commit: (1) if `should_overwrite`, back up existing conflicting targets to sibling `.kconv-bkp-*` temp files; (2) install all `(source, target)` via `source.replace(target)` checking `cancel_event` before each move — on ANY failure/cancel, unlink newly installed files and restore all backups in reverse order before re-raising; (3) ONLY after all tracks succeed, unlink backups (best-effort), then invoke `note_output`, `record_written_output`, and `on_log("success", ...)` for each installed file.
9. **`bundle_renamer.py` journal durability without breaking schema v1 or `test_bundle_renamer.py` (`S05-03`):**
   - Do NOT add a WAL `pending` state machine or alter schema v1 (`schema_version == 1`, `batches: [{batch_id, created_at_utc, mode, entries}]`).
   - **Lock:** Inside `_execute()` under `process_file_lock(lock)`:
     - Preflight journal writability (`_journal(root)` + confirm staging temp file can be created/removed in `root` BEFORE the first `rename_no_clobber`!).
     - In `finally:`, if `moves` is non-empty and `_save(journal, doc)` fails with `(OSError, ValueError)`: immediately attempt reverse-order rollback (`for src, dst, _sz, _dig in reversed(moves): rename_no_clobber(dst, src)`). Track `rolled_back` vs `stuck_moves`; update `AssetInventory` ONLY for `stuck_moves` (skip if all rolled back!), set `outcome = "error"` if all rolled back cleanly (or `"partial"` if any move couldn't revert), and surface exact rollback counts + journal error in `RenameReport.error`!
10. **`Cysp2Skel._unit_class_data` class-level monkeypatch seam (`src/cysp2skel.py`, `tests/test_cysp2skel.py:117, 195`, `S05-05`):**
    - Tests patch `Cysp2Skel._unit_class_data` directly and `Dataminer.reset_database_cache()` sets `Cysp2Skel._unit_class_data = None`.
    - **Lock:** Keep class attribute `_unit_class_data: dict[str, dict[str, str]] | None = None` read-only at runtime; store real per-MDB cached data in new `__slots__` field `"_instance_unit_class_data"` (`None` in `__init__`). In `unit_data` property: if `type(self)._unit_class_data is not None`, return it; else lazily populate and return `self._instance_unit_class_data`.
11. **`usm_audio.py` 1-byte offset `header[9]` + inner-loop cancel/deadline + `frame_time` diagnostic (`S05-01`, `S05-04`, `Qwen S05 Low`):**
    - Line 45: replace `int.from_bytes(header[8:10], "big")` with `header[9]`.
    - Inside `while stream.tell() < limit:`, check `cancel_event.is_set()` and `time.monotonic() >= deadline` on every 64 KiB read chunk.
    - Track first `frame_time = int.from_bytes(header[16:20], "big")` per audio channel (`kind == 0`); if any stem has a non-zero initial `frame_time` or stems differ in initial `frame_time`, log a concise `logging.getLogger(__name__).warning(...)` diagnostic (do NOT add speculative FFmpeg `adelay` filters without real staggered game USMs).
12. **`RawCleanup` `256` cap parity & `id(item)` lifetime guard (`src/raw_cleanup.py`, `Qwen S03-11`, `S03-12`):**
    - Fix L79 `len(outputs) > _MAX_OUTPUTS` → `len(outputs) >= _MAX_OUTPUTS`.
    - Retain a strong reference to `item` inside `_Original` (bounded by `_MAX_ITEMS = 8192`) so Python GC can never recycle `id(item)` mid-run.

---

## 1. Exact File-by-File Implementation Specifications

### 1.1 `src/delta_update.py` — Generation-Aware Resolution, Partial-Manifest Guard, Lock-Hold Trim & Cleanup
1. **Content-Generation Matching (`resolve_delta_targets` & `resolve_master_translation_records` — `GPT S03-01`, `Qwen S03-14d`):**
   - Add helper `_target_generation_matches(stored: Mapping[str, Any], resolved: ManifestTarget) -> bool`:
     - Must match `ManifestTarget.from_dict(stored).identity == resolved.identity`.
     - Must match `str(stored.get("content_hash", "") or "") == resolved.content_hash` and `max(0, int(stored.get("size", 0) or 0)) == resolved.size`.
     - If BOTH stored and resolved carry a non-empty `content_md5`, they must match (future-safe).
   - In `resolve_delta_targets(plan, completed_targets, *, successful)`: remove a persisted `pending_targets` dict ONLY when `_target_generation_matches(entry, target)` is `True` for some completed target; keep newer generations pending!
   - In `resolve_master_translation_records(plan, exported_records)`: build lookup `resolved_by_key: dict[tuple[str, str], set[str]]` mapping `(table, row_key) -> {row_hash, ...}`. Remove a persisted `pending_master_translation_records` dict ONLY when `(table, row_key)` is in `resolved_by_key` AND (stored `row_hash` is empty/absent OR stored `row_hash` is in `resolved_by_key[(table, row_key)]`).
2. **Partial-Manifest Carry-Forward & Explicit Empty Baseline (`prepare_delta_plan` — `Qwen S03-01`, `GPT S03-05`, Trap 2):**
   - Add optional keyword params `present_manifest_names: Iterable[str] | None = None` and `failed_manifest_names: Iterable[str] = ()` to `prepare_delta_plan(...)`.
   - Normalize `failed_set = {str(n).strip().casefold() for n in failed_manifest_names if str(n).strip()}` and `present_set = {str(n).strip().casefold() for n in present_manifest_names if str(n).strip()} if present_manifest_names is not None else None`.
   - Helper `_manifest_is_missing(manifest_name: str) -> bool`: `folded = manifest_name.strip().casefold()`; return `folded in failed_set or (present_set is not None and folded not in present_set)`.
   - For old baseline targets where `_manifest_is_missing(old_target.manifest_name)` is `True`: do NOT count them as CDN removals, carry them forward into the saved `manifest_targets` baseline, and carry forward any matching old `pending_targets` entry verbatim (appending one concise warning summarizing carried-forward absent/failed manifests).
   - Persist `"manifest_baseline_initialized": True` when saving state; compute `manifest_baseline_available = bool(state.get("manifest_baseline_initialized")) or bool(old_targets)` (`S03-05`).
3. **Lock-Hold Trim & Indexed Verification (`prepare_delta_plan` — `Qwen S03-06`, Trap 3):**
   - Before entering `_state_transaction_lock(path)`: if `master_db_path is not None`, stat `master_db_path` (`pre_stat = (st_size, st_mtime_ns)`) and compute `pre_master = build_master_record_snapshot(master_db_path)` outside the lock (handling missing/invalid DB identically to today).
   - Inside `_state_transaction_lock(path)`: check whether `master_db_path` still matches `pre_stat`; reuse `pre_master` directly when unchanged, and re-snapshot inside the lock ONLY if `master_db_path` changed while waiting!
   - Replace the `O(changes × targets)` nested scan (`L1100-1111`) with an indexed `dict[str, set[tuple[str, str, str]]]` (token -> matching target identities) built in one linear pass over `current_list` (keeping exact matching rules and evidence wording!).
4. **Exception-Safe DB Materialization & Dead-Loop Removal (`export_changed_master_translation_entries` — `GPT S03-04`, `Qwen S03-14a`):**
   - Move `records = list(records)` BEFORE opening the SQLite connection (return `(0, None)` immediately if `not records`).
   - Remove the dead no-op translator-field loop at `delta_update.py:679-686` while keeping exact `translation`, `notes`, `previous_source_text`, and `translation_review_required` preservation semantics.

---

### 1.2 `src/manifests/{abstract,sound,movie}_manifest.py`, `src/retry_planner.py`, `src/dataminer.py` — Canonical Media Paths & Universal Destination Guard
1. **`canonical_media_storage_path(raw_path: str, subdir: str) -> PurePosixPath` (`src/manifests/abstract_manifest.py`):**
   - Normalize `\` → `/`, construct `pure = PurePosixPath(normalized)`.
   - If `pure.parent.name.casefold() == subdir.casefold()`: return `pure` (idempotent for legacy records).
   - Return `pure.parent / subdir / pure.name`.
   - Call it from `SoundManifest._read` (`"awb"`), `MovieManifest._read` (`"usm"`), and `retry_planner.build_retry_target()` (`SoundFile(..., raw_path=raw_path)` and `MovieFile(..., raw_path=raw_path)`).
2. **Universal Destination Collision Guard (`src/dataminer.py::_run_pipeline()` — `GPT S03-03`, Trap 5):**
   - Remove the `if target_identities:` gate around destination collision checking so EVERY `_run_pipeline()` call checks resolved `Path(item.path).resolve()`.
   - When `target_identities` is non-empty OR two targets map to the same resolved destination with conflicting `(kind, raw_path, hash, content_md5, size)`: raise `ValueError("Multiple manifest targets resolve to the same output file: ...")`.
   - When `not target_identities` and two targets have identical provenance `(kind, raw_path, hash, content_md5, size)`: deduplicate cleanly before worker dispatch and emit a concise info log.

---

### 1.3 `src/config.py`, `src/failed_task_store.py`, `src/downloader.py`, `src/cli_json_reports.py`, `src/raw_cleanup.py`
1. **`src/config.py` (`GPT S03-06`, `S03-07`, `Qwen S03-02`..`S03-04`, `S03-08`, Traps 6 & 9):**
   - Add `_parse_strict_int(value: object) -> int | None` (accepts `int` not `bool`, or ASCII `^[+-]?[0-9]+$` strings wrapped in `try/except ValueError`). Use it per-field for all integer fields, `version`, and `max_unknown_size_*` inside `RuntimeSettings.load()` so one malformed value resets ONLY that field.
   - Reject `"\x00"` in any string path field during `RuntimeSettings.load()` (resetting only that field to default).
   - Harden `_portable_paths()`: reject drive-relative Windows paths (`C:foo`) and `".."` traversal components; resolve before `is_relative_to` on save (`loading=False`).
   - Add Windows sharing-violation retry helpers `replace_file_with_retry(src, dst)` and `read_text_with_retry(path)` (on `os.name == "nt"`, retry `PermissionError` up to 5× with 20–50 ms backoff); use in `RuntimeSettings.save()`/`load()` (acquiring `_SETTINGS_LOCK` in `load()`!).
   - Upgrade `process_file_lock(lock_path: Path, *, timeout: float | None = 30.0, cancel_event: threading.Event | None = None)` with bounded deadline + cancellation checks on BOTH Windows (`LK_NBLCK`) and POSIX (`LOCK_EX | LOCK_NB` when `timeout is not None or cancel_event is not None`).
   - Lock legacy CWD→`APP_ROOT` migration in `runtime_state_path()` under `process_file_lock(canonical.with_name(f".{canonical.name}.lock"))`, re-check `if canonical.exists(): return canonical`, stage to `staged_path(canonical)`, and promote via no-clobber (`os.rename` on Windows / `os.link`+`unlink` on POSIX) so fresh canonical state is never overwritten!
2. **`src/failed_task_store.py` (`Qwen S03-03`):**
   - Use `read_text_with_retry` in `load_failed_records()` and `replace_file_with_retry` in `save_failed_records()` (plus brief `PermissionError` retry on Windows `unlink()` in `save_failed_records()`/`clear_failed_records()`).
3. **`src/downloader.py` & `src/cli_json_reports.py` (`Qwen S03-05`, `S03-15c`, Trap 7):**
   - Add `class IncompleteTransferError(DownloadIntegrityError): pass` in `src/downloader.py` and raise it on short-read EOF truncation (`bytes_written < expected_size` in `download()`, `len(buffer) < expected_size` in `fetch_text()`), keeping size overrun (`next_size > expected_size`) and MD5 mismatch as permanent `DownloadIntegrityError`.
   - In `RobustDownloader._is_retryable_error`: return `True` for `IncompleteTransferError` before returning `False` for `DownloadIntegrityError`.
   - In `src/cli_json_reports.py::classify_exception`: check `if "IncompleteTransferError" in names:` before `"DownloadIntegrityError"` and return `CliJsonError(stage=default_stage, cause_code="transport_error", retryable=True, message=safe_msg)`.
   - Inspect `RobustDownloader.get()` (`L360-415`) and eliminate any strong reference cycle on the response telemetry wrapper (using `weakref.finalize` + clean close release without capturing `resp` strongly inside `resp.close`).
4. **`src/raw_cleanup.py` (`Qwen S03-11`, `S03-12`, Trap 12):**
   - Fix L79 `len(outputs) >= _MAX_OUTPUTS` (consistent with `converted()`'s `256` cap).
   - Store `item: Any` reference on `_Original` so `id(item)` cannot be reused while tracked in `self.originals`.

---

### 1.4 Media Converters, Bundle Renamer & CYSP Cache (`src/files/usm_audio.py`, `src/files/sound_file.py`, `src/bundle_renamer.py`, `src/cysp2skel.py` — `S05-01`..`S05-05`)
1. **`src/files/usm_audio.py` (`S05-01`, `S05-04`, `Qwen S05 Low`):**
   - Line 45: `offset = start + 8 + header[9]`.
   - Check `cancel_event.is_set()` and `time.monotonic() >= deadline` inside the inner 64 KiB payload copy loop.
   - Capture first `frame_time = int.from_bytes(header[16:20], "big")` per audio channel; if non-zero or mismatched across stems, log a concise warning via `logging.getLogger(__name__).warning(...)`.
2. **`src/files/sound_file.py` (`S05-02`, Trap 8):**
   - Make multi-WAV installation in `SoundFile.convert()` three-phase transactional: backup pre-existing targets when `should_overwrite=True` → install all `(source, target)` checking `cancel_event` with full reverse rollback on any exception → clean backups and emit `note_output` / `record_written_output` / `on_log("success", ...)` ONLY after all tracks succeed.
3. **`src/bundle_renamer.py` (`S05-03`, Trap 9):**
   - Preflight journal directory writability (`_journal(root)` + staged temp write/unlink test) inside `process_file_lock(lock)` BEFORE the first move.
   - If `_save(journal, doc)` raises `(OSError, ValueError)` after moves occurred, immediately roll back `reversed(moves)` via `rename_no_clobber(dst, src)`, update `AssetInventory` ONLY for moves that could not be rolled back, set `outcome = "error"` when all rolled back cleanly (else `"partial"`), and include exact rollback counts in `RenameReport.error`.
4. **`src/cysp2skel.py` (`S05-05`, Trap 10):**
   - Add `"_instance_unit_class_data"` to `Cysp2Skel.__slots__` (`None` in `__init__`). Keep class-level `_unit_class_data = None` read-only at runtime (`if type(self)._unit_class_data is not None: return type(self)._unit_class_data`), caching real MDB loads strictly on `self._instance_unit_class_data`.

---

## 2. Files Strictly in Scope (Track 3 of 6)

- `src/delta_update.py`
- `src/manifests/abstract_manifest.py`, `src/manifests/sound_manifest.py`, `src/manifests/movie_manifest.py`
- `src/retry_planner.py`
- `src/dataminer.py` *(ONLY the universal destination-collision guard in `_run_pipeline()` — do NOT touch `find_cdn_asset_queries()` or unrelated pipeline logic)*
- `src/config.py`, `src/failed_task_store.py`, `src/downloader.py`, `src/cli_json_reports.py` *(4-line `IncompleteTransferError` check ONLY)*, `src/raw_cleanup.py`
- `src/files/usm_audio.py`, `src/files/sound_file.py`
- `src/bundle_renamer.py`, `src/cysp2skel.py`
- *(Optional per §3 point 4: 3-line `errno.EXDEV` miss handling in `src/local_bundle_reuse.py` if confirmed safe against `tests/test_local_bundle_reuse.py`)*

**Strictly OUT OF SCOPE for Track 3:**
- `src/gui.py`, `src/ui/*`, `src/cli.py`, `src/db_browser.py`, `src/master_db_translation.py`, `src/translation_export.py`, `src/asset_bundle.py`, `src/parser_lab.py`, `src/metadata_*`, `src/atlas_utility.py`.
- Any `tests/*` edits/runs, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect the live files and **challenge, simplify, or propose a cleaner solution** on any of these points:

1. **Delta `prepare_delta_plan()` snapshot re-check inside lock (`Trap 3`):** Inspect live `src/delta_update.py` around `prepare_delta_plan()` and verify whether `master_db_path` validation/snapshot checks anything from `old_state` (e.g., cached DB SHA-256 skip!) before scanning tables. If `old_state` already lets an unchanged DB skip scanning, preserve that fast path!
2. **`bundle_renamer.py` rollback vs `corrupt` backup interaction (`Trap 9`):** If `corrupt` was `True` and `rename_no_clobber(journal, backup)` succeeded before `_save(journal, doc)` failed, consider restoring `backup -> journal` during rollback as well (or leaving `backup` intact and reporting it clearly) so zero journal bytes are ever lost!
3. **`process_file_lock()` POSIX `LOCK_NB` polling vs `TimeoutError` in all callers:** Check every caller of `process_file_lock` (`config.py`, `failed_task_store.py`, `version_finder.py`, `delta_update.py`, `bundle_renamer.py`, `derivative_layout.py`) to confirm whether `TimeoutError` is handled cleanly (note: `TimeoutError` is a subclass of `OSError` in Python 3.10+, so existing `except OSError` blocks catch it automatically!).
4. **`local_bundle_reuse.py` `EXDEV` (`Qwen S03-07`):** Check `rename_no_clobber(temp, dest)` in `_publish()` — since `staged_path(dest)` creates `temp` in `dest.parent` (same filesystem!), `EXDEV` shouldn't occur there, though `EOPNOTSUPP`/`EPERM` on exFAT/FAT32 on POSIX could! Weigh whether `rename_no_clobber` or `_publish` needs any exFAT note while keeping `tests/test_bundle_renamer.py:157` (`OSError` propagation) intact.
5. **Downloader `RobustDownloader.get()` cycle check (`Qwen S03-15c`):** Inspect live `src/downloader.py::get()` — our ledger notes `a99faa24` ALREADY hardened `.get(stream=True)` with `weakref.finalize`; verify live whether any reference cycle still exists before modifying `.get()`!

---

## 4. Track 3 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 3.
   - Run `git diff --check` and confirm zero raw Japanese characters in all added/modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon` directly on top of `checkpoint(2/6)`:
   - `checkpoint(3/6): harden Delta generation/locks, canonical media retry paths, config/downloader resilience, and media/renamer transactions`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track3-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 4 (S02+S04) — TESTS DEFERRED]`, listing local checkpoint SHA (`3/6`), changed files, decisions on §3 critique items, and the Remaining Verification checklist for the Final Chores Session (explicitly noting the `v/awb/ready.awb` fixture alignment when restoring `tests/test_dataminer_planners.py`).
