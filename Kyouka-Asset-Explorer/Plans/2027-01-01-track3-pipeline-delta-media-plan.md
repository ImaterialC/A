# Implementation Plan — Marathon Track 3 of 6
## Pipeline, Delta Generation Safety, Retry Canonical Paths, Config/Lock Resilience & Media/Renamer Transactions (`S03` + `S05`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 2 `checkpoint(2/6)`).
- **Audit Evidence Closed by Track 3:**
  - `S03`: `GPT S03-01`..`S03-07`, `Qwen S03-01`..`S03-08`, `S03-11`, `S03-14a`, `S03-14d`.
  - `S05`: `GPT S05-01`..`S05-05` (with `S05-04` guarded/documented honestly), `Qwen Low` (`usm_audio` inner cancel).
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - Qwen S05 `CRITICAL` (`cysp2skel`) & `HIGH` (`atlas_utility` `offsets:`) — adjudicated FALSE POSITIVES.
  - Qwen S05 `MEDIUM` (`bundle_renamer._canonical` uppercase preservation) — adjudicated BY-DESIGN (`tests/test_bundle_renamer.py:64`).
  - `tests/test_local_bundle_reuse.py` deliberate `OSError("Concurrent destination")` check on competing mismatched bytes (see §3 Open Critique before altering `local_bundle_reuse.py`).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 1. Live-Verified Defects, Compatibility Traps & Exact Design Specifications

### 1.1 Generation-Aware Delta Completion, Partial-Manifest Protection & Lock-Hold Trim (`src/delta_update.py` — `GPT S03-01`, `S03-04`, `S03-05`, `Qwen S03-01`, `S03-06`, `S03-14a/d`)
**Live evidence (`src/delta_update.py` @ `cf4348af`):**
1. **Stale-plan lost update (`GPT S03-01 High` + `Qwen S03-14d`):** `resolve_delta_targets()` removes persisted `pending_targets` matching `ManifestTarget.identity` (`(kind, manifest_name, raw_path)`) alone without verifying the completed content generation (`content_hash`, `content_md5`, `size`, `truth_version`). A stale run finishing after Process B prepared a newer generation silently deletes Process B's undownloaded entry. Same flaw in `resolve_master_translation_records()` keyed only by `(table, row_key)`.
2. **Partial manifest drop (`Qwen S03-01 High`):** In `prepare_delta_plan()`, old `pending_targets` survive carry-forward only when `current_by_key.get(old_target.identity)` is not `None`. If an upstream caller passes a partial manifest set (e.g., sound/movie fetch failed), queued entries for absent manifests are silently dropped and the baseline overwritten.
3. **Lock hold & quadratic verification (`Qwen S03-06 Med`):** `prepare_delta_plan()` computes the full-DB SHA-256, `PRAGMA quick_check`, and 30-table snapshot *inside* `_state_transaction_lock`, then runs an `O(changes × targets)` nested verification loop (`L1100-1111`).
4. **Resource leak on failing iterable (`GPT S03-04 Low`):** `export_changed_master_translation_entries()` calls `records = list(records)` *after* opening SQLite and *before* `try/finally`.
5. **Empty baseline misclassified as uninitialized (`GPT S03-05 Low`):** `manifest_baseline_available = bool(old_targets)` treats a genuinely empty prior baseline as uninitialized, dropping all additions on the next pass.
6. **Dead translator-field loop (`Qwen S03-14a Low`):** `delta_update.py:679-686` is a no-op loop after `refreshed = {**old_item, **item}`.

**Exact specification (`src/delta_update.py`):**
1. **Content-Generation Matching in `resolve_delta_targets()` & `resolve_master_translation_records()`:**
   - Define a clean helper `_target_generation_key(target_or_dict)` capturing `(identity, content_hash_or_pool, content_md5, expected_size, truth_version)` (handling legacy state dicts that may omit `content_md5` or `truth_version` cleanly by matching when the stored field is empty/absent OR equals the completed target's value!).
   - In `resolve_delta_targets()`: remove a persisted pending item ONLY when its generation matches the resolved target's generation (if the persisted entry has a newer hash/size/md5/version, **keep it pending**!).
   - In `resolve_master_translation_records()`: include the record's persisted `row_hash` / content digest alongside `(table, row_key)` when checking whether a pending record was satisfied; preserve newer generations with a different `row_hash` (backward-compatible when legacy dicts lack `row_hash`).
2. **Protect Unseen Pending Targets on Partial Manifest Input:**
   - In `prepare_delta_plan()`, inspect which manifest kinds/names are present in `current_targets` (or accept an optional `present_kinds` / infer from `current_targets`).
   - If a persisted pending target belongs to a manifest kind/name that is completely absent from `current_targets` (e.g., sound/movie manifest omitted/failed upstream), **carry it forward** into `pending_targets` (rather than dropping it) and append a clear warning, and preserve prior baseline entries for the absent manifest kind so the next full scan doesn't fabricate spurious additions!
   - When a manifest IS present and an old pending path genuinely vanished from that manifest (genuine CDN removal), dropping it remains valid.
3. **Explicit Empty-Baseline Flag (`S03-05`):**
   - Persist `"manifest_baseline_initialized": True` (and `"truth_version"` presence) when saving a completed manifest baseline; compute `manifest_baseline_available = bool(state.get("manifest_baseline_initialized")) or bool(old_targets)` so legacy state files remain compatible AND a valid empty baseline is recognized accurately.
4. **Exception-Safe DB Materialization & Lock-Hold Trim (`S03-04`, `S03-06`, `S03-14a`):**
   - Move `records = list(records)` *before* opening the SQLite connection in `export_changed_master_translation_entries()` (and return `(0, None)` immediately if empty without opening SQLite).
   - Compute the read-only Master DB snapshot (SHA-256 + `quick_check` + table hashes) **outside** `_state_transaction_lock` so the OS lock is held only for the fast state load → diff/merge → atomic save critical section!
   - Replace the `O(changes × targets)` nested verification scan with an indexed token lookup map (reusing the same token index built during classification).
   - Remove the dead no-op loop at `delta_update.py:679-686` while preserving exact `translation` / `notes` / `translation_review_required` preservation semantics.

---

### 1.2 Canonical Sound/Movie Retry Paths & Universal Duplicate-Destination Guard (`src/retry_planner.py`, `src/manifests/{sound,movie}_manifest.py`, `src/dataminer.py` — `GPT S03-02`, `S03-03`)
**Live evidence (`73607697`, `PR #196`, `src/retry_planner.py:167-174`, `src/dataminer.py:2140-2162, 3041-3051`):**
1. `SoundManifest._read()` builds `SoundFile(new_path.parent / "awb" / new_path.name, new_hash, size, base_dir=self._base_dir, raw_path=path)` and `MovieManifest._read()` inserts `"usm"` identically.
2. `retry_planner.build_retry_target()` constructs `SoundFile(raw_path, hash_, size, base_dir=base_dir)` and `MovieFile(raw_path, hash_, size, base_dir=base_dir)` directly — omitting `awb/` and `usm/`, causing `_raw_is_current()` to miss valid local files and re-download into the wrong folder (`S03-02`)!
3. `_run_pipeline()` only runs its duplicate-output-path collision guard when `if target_identities:` is truthy, leaving ordinary filter-based `datamine()` open to concurrent `os.replace` destination races (`S03-03`).

**Exact specification:**
1. **Shared Canonical Local-Path Helper (`src/manifests/abstract_manifest.py` or `src/files/file_container.py`, imported by `sound_manifest.py`, `movie_manifest.py`, and `retry_planner.py`):**
   - `canonical_media_storage_path(raw_path: str, subdir: str) -> PurePosixPath`:
     - Normalize `\` → `/`, parse via `PurePosixPath`.
     - If `pure.parent.name.casefold() == subdir.casefold()` (idempotent guard for legacy records whose `local_path` already contains `awb/` or `usm/`): return `pure`.
     - Else return `pure.parent / subdir / pure.name`.
   - Use this helper in `SoundManifest._read` (`subdir="awb"`), `MovieManifest._read` (`subdir="usm"`), and `retry_planner.build_retry_target`:
     - `SoundFile(canonical_media_storage_path(raw_path, "awb"), hash_, size, base_dir=base_dir, raw_path=raw_path)`
     - `MovieFile(canonical_media_storage_path(raw_path, "usm"), hash_, size, base_dir=base_dir, raw_path=raw_path)`
   - Also record `local_path` alongside `raw_path` in `failed_record_for_target()` (`src/failed_task_store.py`) ONLY if compatible with `failed_record_identity()` — **CAREFUL SEAM CHECK:** `failed_record_identity()` computes `target = str(record.get("local_path") or record.get("raw_path") or "")`! Adding `"local_path"` to CDN failed records would change their identity vs legacy records that only stored `"raw_path"`! Therefore keep `failed_record_for_target()`'s existing CDN schema (`raw_path` without `local_path`) and derive the canonical local path deterministically in `build_retry_target()` via `canonical_media_storage_path`!
2. **Universal Duplicate-Destination Guard in `Dataminer._run_pipeline()` (`src/dataminer.py:3041-3051`):**
   - Run the destination-path uniqueness check for **every** `_run_pipeline()` call (not only when `target_identities` is non-empty!).
   - Before scheduling workers, map resolved `str(item.path.resolve()).casefold()` across all `(kind, item)` targets:
     - If two targets resolve to the same destination path with **conflicting** `(kind, expected_size, content_md5, pool_token)`: fail closed with a clear `ValueError` (never allow concurrent workers to race `os.replace` with conflicting content!).
     - If two manifest rows resolve to the exact same destination path with **identical** provenance (`kind`, `size`, `content_md5`, `hash`): deduplicate cleanly before worker dispatch (logging a concise notice) rather than crashing a benign duplicate manifest row.

---

### 1.3 Config Hardening, Bounded `process_file_lock`, Windows Replace Resilience & `RawCleanup` Nit (`src/config.py`, `src/failed_task_store.py`, `src/raw_cleanup.py`, `src/downloader.py` — `S03-02`, `S03-03`, `S03-04`, `S03-05`, `S03-06`, `S03-07`, `S03-08`, `S03-11`, `S03-12`)
**Live evidence (`PR #200` `cf4348af`, `PR #209` `0bd7099f`):**
1. **`config.py:563-577` (`Qwen S03-02 Med`):** `value.strip().lstrip("+-").isdigit()` accepts `"²"` and `"+-5"`, raising `ValueError` outside the per-field loop and resetting the entire `kyouka_config.json` to defaults at `L628-629`!
2. **`config.py:509-527` (`GPT S03-07 Low`):** Path fields containing embedded `"\x00"` survive load sanitization and crash later at `Path.resolve()`.
3. **`config.py:107-118` (`Qwen S03-08 Low`):** `_portable_paths` uses purely lexical `is_relative_to`, allowing `".."` escapes and Windows drive-relative strings (`"C:foo"`) to escape `APP_ROOT`.
4. **`config.py:246-288` (`GPT S03-06 Low`):** Non-frozen `runtime_state_path()` legacy migration runs unlocked and can overwrite freshly written canonical state.
5. **`config.py:32-62` (`Qwen S03-04 Med`):** `process_file_lock` has no `timeout` or `cancel_event`, and on Windows spins forever on non-contention `EACCES` (ACL errors).
6. **`config.py:485-629` & `failed_task_store.py:86-171` (`Qwen S03-03 Med`):** `RuntimeSettings.load()` takes no `_SETTINGS_LOCK`; on Windows, concurrent `os.replace` / read can fail with transient `PermissionError` (sharing violation), resetting settings or triggering false queue-corruption `RuntimeError`.
7. **`downloader.py:573-577, 276-285` (`Qwen S03-05 Med`):** Truncated close-delimited transfers (`bytes_written < expected_size` without `Content-Length`) raise `DownloadIntegrityError`, which `_is_retryable_error` treats as permanent (0 retries).
8. **`raw_cleanup.py:79` (`Qwen S03-11 Low`):** `len(outputs) > _MAX_OUTPUTS` permits 257th append while `converted()` at `:158` rejects `> 256` (`<= _MAX_OUTPUTS`).

**Exact specification:**
1. **`src/config.py`:**
   - **Per-field safe integer parsing:** Add `_parse_strict_int(raw) -> int | None` accepting `int` (not `bool`) or ASCII `[+-]?[0-9]+` strings wrapped in `try/except ValueError`. Use it for both integer fields and `version`, resetting **only** the malformed field to its default (never wiping unrelated valid settings!).
   - **NUL-free path sanitization:** Reject any string path field containing `"\x00"` (resetting only that field to its default).
   - **Portable path hardening (`_portable_paths`):** Reject drive-relative Windows strings (e.g. `C:foo` where `len >= 2`, `s[1] == ":"`, and `s[2:3]` not in `("\\", "/")`); resolve before containment check and reject any relativized path containing `".."` components.
   - **Locked legacy-state migration (`runtime_state_path`):** Acquire `process_file_lock(canonical.with_name(f".{canonical.name}.lock"))` around the legacy CWD→`APP_ROOT` copy branch, re-check `if canonical.exists(): return canonical` inside the lock, and never overwrite an existing canonical file!
   - **Bounded, cancellable `process_file_lock(lock_path, *, timeout: float | None = 30.0, cancel_event: threading.Event | None = None)`:**
     - **COMPATIBILITY CHECK (`tests/test_dataminer_planners.py`):** Existing tests call `process_file_lock(path)` with 1 arg and mock 3× `(EACCES, EAGAIN, EDEADLK)` retries. Keep default `timeout: float | None = 30.0` (so 3 mocked sleeps pass in 0 ms when `time.sleep` is patched, while real production hangs / ACL `EACCES` errors fail cleanly with `TimeoutError` after 30s instead of spinning forever!).
     - Poll `cancel_event.is_set()` in both Windows `LK_NBLCK` loop and POSIX `LOCK_EX | LOCK_NB` loop (raising a clear cancellation/interrupted error when set).
     - Acquire `_SETTINGS_LOCK` in `RuntimeSettings.load()`, and add a small Windows `os.replace` retry helper (e.g., 5 retries × 20–50 ms on `PermissionError` when `os.name == "nt"`) for `RuntimeSettings.save` and `failed_task_store.save_failed_records`.
2. **`src/failed_task_store.py`:**
   - Retry transient `PermissionError` reads briefly on Windows inside `load_failed_records()` before raising the fail-closed unreadable `RuntimeError`, and use the same Windows `PermissionError` retry on `os.replace` / `unlink` inside `save_failed_records()` / `clear_failed_records()`.
3. **`src/downloader.py`:**
   - Introduce `IncompleteTransferError(DownloadIntegrityError)` (or subclass/flag `retryable=True`) specifically for short-read truncation (`bytes_written < expected_size` on stream EOF), and include it in `_is_retryable_error()` so transient close-delimited network drops get retried while true MD5 content mismatches (`DownloadIntegrityError`) remain fail-fast!
   - Check `RobustDownloader.get()` telemetry wrapper (`L360-415`, `Qwen S03-15c`): ensure closing the response does not create a strong reference cycle delaying gauge decrement (use a clean weakref/context wrapper or explicit close proxy).
4. **`src/raw_cleanup.py`:**
   - Fix L79 boundary: `len(outputs) >= _MAX_OUTPUTS` so capture and `converted()` both agree on `256`.
   - Keep `item` reference (or `(id(item), weakref/token)`) inside `_Original` so GC can never reuse `id(item)` mid-run (`Qwen S03-12`).

---

### 1.4 Media Converters (`usm_audio.py`, `sound_file.py`), Bundle Renamer WAL/Rollback (`bundle_renamer.py`) & MDB-Scoped `Cysp2Skel` Cache (`cysp2skel.py` — `S05-01`..`S05-05`)
**Live evidence (`PR #212` `usm_audio.py:45-57`, `sound_file.py:188-196, 298-307`, `PR #207` `bundle_renamer.py:486-535`, `PR #201` `cysp2skel.py:37-38, 166-170`):**
1. **`src/files/usm_audio.py:45-48` (`GPT S05-01 Med [SANDBOX-PROVEN]`):**
   - Currently computes `offset = start + 8 + int.from_bytes(header[8:10], "big")`, erroneously combining unknown byte `header[8]` with the 1-byte payload offset `header[9]`.
   - **Fix:** Compute `offset = start + 8 + header[9]` (matching CRI USM spec & WannaCRI).
   - **Inner-loop cancellation (`Qwen S05 Low`):** Check `cancel_event.is_set()` and `time.monotonic() >= deadline` inside the inner `while stream.tell() < limit:` payload copy loop as well.
   - **Frame-time check (`GPT S05-04 Med [UNVERIFIED-RUNTIME]`):** Inspect bytes `16:20` (`frame_time` big-endian uint32) of `@SFA` data blocks; do NOT invent untested silence-padding math without real staggered fixtures, but record/verify whether the first data block of any stem has a non-zero `frame_time` offset vs other stems and log a clear diagnostic warning (or expose cleanly) so future real staggered USMs are never silently desynced!
2. **`src/files/sound_file.py:188-196, 298-307` (`GPT S05-02 Med [SANDBOX-PROVEN]`):**
   - Multi-subsong AWB conversion currently installs WAVs in a loop `source.replace(target)` with no rollback; if track 2 fails to install, track 1 stays in the destination and future non-overwrite runs see track 1 and falsely return `"skipped"`.
   - **Fix:** Make multi-WAV installation transactional:
     - Track `installed: list[tuple[Path, Path | None]]` (each installed destination and any pre-existing overwritten backup temp file if `overwrite=True`).
     - If any `replace()` fails (or `cancel_event` fires), roll back every already-installed destination (unlink newly created targets, restore any backed-up overwritten targets) before re-raising so a failed multi-subsong install NEVER leaves a partial WAV set!
3. **`src/bundle_renamer.py:486-535` (`GPT S05-03 Med [SANDBOX-PROVEN]`):**
   - Currently moves files with `rename_no_clobber` first and persists `.kyouka_bundle_rename_journal.json` only in `finally` — if `_save()` fails or crashes, files remain renamed with no durable undo journal.
   - **Fix (clean rollback OR write-ahead without hurting batch speed):**
     - **Preflight journal writability BEFORE the first move:** verify `len(_encode(doc))` budget and write a staging test / write-ahead pending batch OR pre-persist the batch record before moves and finalize it in `finally`; AND if final `_save(journal, doc)` fails after moves occurred, attempt best-effort rollback of completed `moves` in reverse order (`rename_no_clobber(dst, src)`) before reporting `error`, recording accurately in `RenameReport` which moves were rolled back vs still moved!
     - Smart Agent should critically compare **write-ahead per-batch journal** (1 extra atomic save before the move loop + 1 final save after the loop — zero per-file fsync storm, survives crash mid-batch!) vs rollback-on-save-error (or both together!). Write-ahead batch header + final commit + rollback-on-save-error gives crash durability AND fast batch throughput.
4. **`src/cysp2skel.py:37-38, 166-170` (`GPT S05-05 Low [SANDBOX-PROVEN]`):**
   - `_unit_class_data` is a process-global class attribute; opening a second `MDB` in-process reuses the first DB's unit metadata.
   - **CRITICAL COMPATIBILITY SEAM (`tests/test_cysp2skel.py:117, 195`):** Existing tests do `with patch.object(Cysp2Skel, "_unit_class_data", units):`!
   - **Fix:** Keep `_unit_class_data: dict[str, dict[str, str]] | None = None` as a class attribute (NEVER mutate `Cysp2Skel._unit_class_data` inside `unit_data`!). Add an instance slot `"_instance_unit_class_data"` initialized to `None` in `__init__`. In `unit_data` property:
     - If `type(self)._unit_class_data is not None`: return it (preserves `patch.object(Cysp2Skel, "_unit_class_data", ...)` 100%!).
     - Else populate and cache on `self._instance_unit_class_data = self.get_unit_data()`, cleanly scoped to this instance & its `self.mdb`!

---

## 2. Files Strictly in Scope (Track 3 of 6)

- `src/delta_update.py`
- `src/manifests/abstract_manifest.py` (or `src/files/file_container.py` for shared `canonical_media_storage_path`)
- `src/manifests/sound_manifest.py`
- `src/manifests/movie_manifest.py`
- `src/retry_planner.py`
- `src/dataminer.py` (universal duplicate-destination guard in `_run_pipeline()` ONLY — do not refactor unrelated sections)
- `src/config.py`
- `src/failed_task_store.py`
- `src/downloader.py`
- `src/raw_cleanup.py`
- `src/files/usm_audio.py`
- `src/files/sound_file.py`
- `src/bundle_renamer.py`
- `src/cysp2skel.py`

**Strictly OUT OF SCOPE for Track 3:**
- `src/gui.py`, `src/ui/*`, `src/cli.py`, `src/db_browser.py`, `src/master_db_translation.py`, `src/translation_export.py`, `src/asset_bundle.py`, `src/parser_lab.py`, `src/metadata_*`, `src/atlas_utility.py`.
- Any `tests/*` edits/runs, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly invited to inspect live code and **challenge, simplify, or propose a cleaner solution** on any of these trade-offs:

1. **Delta partial-manifest carry-forward (`prepare_delta_plan`):** Check live `src/gui.py` caller (`_start_delta_update`) to see how `current_targets` is constructed and whether `prepare_delta_plan` should take an explicit optional `present_manifest_kinds` or safely infer from `current_targets` without breaking empty-manifest tests (`S03-05`: valid empty baseline when 0 targets exist vs omitted sound/movie manifest!). Make sure `S03-01` (partial manifest carry-forward) and `S03-05` (valid empty baseline) do not fight each other!
2. **`bundle_renamer.py` write-ahead vs rollback-on-save-failure:** Weigh write-ahead batch persistence (recording planned entries *before* moving, or saving only completed entries on failure) against reverse-rollback when `_save()` fails — keep `.kyouka_bundle_rename_journal.json` schema 100% compatible with existing `_load()` validation (`schema_version == 1`, valid `sha256`, `size_bytes >= 0`)! Note: if pre-writing planned moves before hashing, you'd need their `sha256` first, or use a clean two-phase journal vs rollback-on-save-error. Pick the cleanest schema-compatible design!
3. **`local_bundle_reuse.py` `EXDEV` & concurrent winner mismatch (`Qwen S03-07`):** Notice `tests/test_local_bundle_reuse.py:92` explicitly tests `OSError("Concurrent destination")` on mismatched concurrent destination — preserve that deliberate contract, and evaluate whether catching `errno.EXDEV` on POSIX `os.link` (returning `False`/miss gracefully) is a worthwhile 3-line addition without changing the mismatched-destination behavior.
4. **Delta lock-hold trim (`Qwen S03-06`):** Verify that computing the Master DB snapshot *before* entering `_state_transaction_lock` cannot violate any existing Delta state consistency invariant (e.g., check if `prepare_delta_plan` reads `old_state` before deciding whether to snapshot the DB, or if the DB snapshot is independent of `old_state`).
5. **`process_file_lock` default timeout:** Verify all callers of `process_file_lock` (`config.py`, `failed_task_store.py`, `version_finder.py`, `delta_update.py`, `bundle_renamer.py`, `derivative_layout.py`) to confirm a 30s default timeout (with explicit override) cannot prematurely abort legitimate long operations once Delta's DB hash is moved outside the lock.

---

## 4. Track 3 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 3.
   - Confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(3/6): harden Delta generation/locks, retry media paths, config/downloader resilience, and media/renamer transactions`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track3-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 4 (S02+S04) — TESTS DEFERRED]`, listing local checkpoint SHA (`3/6`), changed files, design calls on §3 critique items, and Remaining Verification checklist for Final Chores Session.
