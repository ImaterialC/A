# Misora v1.6.13 — Reset Speed, Read-Only Cache Cleanup, Repair Dispatch `NameError` & `lipsync/love_1033` Fix Plan

- **Date:** 2027-01-02
- **Target Repo:** `D:\Misora-Editor` (`main @ b6b62837`, bumping to `v1.6.13`)
- **Scope:** 4 verified live production bugs in `core/story_reset.py`, `core/story_packet.py`, and `core/repair_plan.py`.

## Root Causes Verified Live

1. **BUG-1 (`core/story_reset.py`) — 8–30+ Minute Freeze on `Reset All` / `Clear Work`:**
   - Live `D:\Reference\Misora-Reference` has **~108,150 target files / ~4.55 GB** (`.local/web_cache`: 74,129 files / 900.5 MB; `.local/IntegrityReports`: 6 files / 2.72 GB; `jobs/`: 22,572 files / 697.2 MB; `exchange/`: 8,691 files / 129.8 MB; `zips/`: 2,658 files / 80.1 MB).
   - `_entry()` ran full single-threaded SHA-256 + per-ancestor `assert_no_reparse_in_path()` on every file **3 times** (preview, execute re-preview, pre-unlink), totaling ~3M `lstat()` calls and ~13.65 GB of reads with an indeterminate spinner.
2. **BUG-2 (`core/story_reset.py:486`) — Windows `PermissionError` on `.local/web_cache/` Git Objects:**
   - Live sampling confirmed **180/200 (90%)** of Git loose object files in `.local/web_cache/*.git/objects/` are read-only (`0444`), which crashes `Path.unlink()` with `[WinError 5] Access is denied` on Windows.
3. **BUG-3 (`core/story_packet.py:434-436`) — `NameError` Crash on Every Repair Dispatch:**
   - `story_packet.build(..., selected=...)` references undefined `family` and `_number` (confirmed by both disposable `repair_story.send()` probe and repo-wide `ruff --select E9,F821,F822,F823`).
4. **BUG-4 (`core/repair_plan.py:202`) — `lipsync/love_1033` Fails During `Queue Untranslated JP`:**
   - `_try_base_l_translate()` did not clear stale `d.review = b""` left by `merge.preview_merge()`, causing `repair_state.prepare()` -> `verify()` to bypass the Base-L fallback.

## Implementation Design

1. **`core/story_reset.py`:**
   - Add `hashed: bool = True` to `_Entry`; verify ancestor reparse chain once per tree root + per-child `os.lstat()` `is_reparse_or_symlink` & `st_nlink == 1` check inside `os.scandir()` recursion.
   - Keep strict SHA-256 for installed bundles (`Auto/Misora`), undo receipts, and active run JSONs; use fast stat-only identity `(st_dev, st_ino, st_size, st_mtime_ns)` for throwaway work/cache trees.
   - Parallelize independent work subdirectories in `_work_entries()` with live `Spinner` item/folder progress; preserve deterministic ordering for `plan == preview`.
   - In `execute_reset()`: keep `receipts` undo and `remaining` (`Auto/Misora`) deletion strictly sequential with `strict_hash=True`; delete `plan.work` leaf files in parallel (`min(16, workers)`) after identity check, with `PermissionError` -> `os.chmod(S_IWRITE | S_IREAD)` -> retry for read-only Windows cache files, then remove `plan.work` directories in strict postorder.
2. **`core/story_packet.py`:**
   - Add `_NUMERIC_RE` / `_is_numeric()` and replace `if family is ADV:` with `if not isinstance(loaded.doc, (LipSyncOthersDocument, SubtitleDocument)):`.
3. **`core/repair_plan.py`:**
   - Clear `d.review = b""` in `_try_base_l_translate()` *(already staged locally)*.
4. **Tests, Version & Docs:**
   - Bump `__init__.py` to `1.6.13`, add regression tests in `tests/test_integrity_global_repair_redesign.py`, run repo-wide Ruff `E9,F821,F822,F823` + Tier 2 (`tests.run_tier --tier 2`), run live read-only `preview_reset` benchmark + disposable `%TEMP%` read-only reset & `love_1033` `send()` E2E proofs, and sync `CHANGELOG.md`, `PROJECT_STATE.md`, and `docs/architecture/MISORA_SYMBOL_INDEX.md`.
