# Misora v1.6.13 (Rev 2) — Forensic Post-Mortem & Complete Bugfix Plan

- **Date:** 2027-01-02
- **Target Repo:** `D:\Misora-Editor` (`main @ b6b62837`, bumping to `v1.6.13`)
- **Supersedes:** Rev 1 plan (`6801a2e`) — expanded after repo-wide `ruff E9/F821..F823/B`, 27-module AST call-site audit, and live-config tracing.

## 1. Honest Post-Mortem: Why Bugs Escaped After v1.6.11's "29 Bugs Fixed" Claim

1. **Tests mocked isolated helpers instead of executing the full user lifecycle:** `tests/test_integrity_global_repair_redesign.py` never ran `prepare -> send -> collect -> install -> undo`, leaving a literal `NameError` in `core/story_packet.py:434-436` (`family`, `_number`) undetected.
2. **Ruff was only run on a subset of files, not repo-wide `core/`:** running `ruff --select E9,F821,F822,F823 core/` caught both `NameError`s in 120 ms.
3. **Live read-only verification stopped at `Session` scan counts:** never pressed `Queue` on `love_1033`, never pressed `Dispatch` against real `misora_config.json` (`master_db=None, no_db=False`), and never ran `preview_reset("all")` against the real 108k-file `work_dir`.
4. **Partial cross-file migrations:** `regional_merge.stage_values()` still checked raw `staged.warnings` instead of `structural_warnings(staged, jp)`; `_try_base_l_translate()` forgot to clear stale `d.review = b""`; `batch_park` bypassed `lock()` and `Ledger.invalidate()`.
5. **Scale & Windows OS reality untested:** `story_reset.py` was only tested on 5-file temp folders, never on 108,150 files / 4.55 GB with 74,129 read-only (`0444`) Windows Git objects in `.local/web_cache/`.

## 2. All 7 Verified Bugs to Fix in v1.6.13

1. **BUG-1 (`core/story_reset.py`):** 8–30+ min freeze hashing 108,150 work/cache files (4.55 GB) 3× single-threaded + ~3M ancestor `lstat()` calls behind an indeterminate spinner.
   - **Fix:** Verify ancestor reparse chain once per tree root + `os.scandir()` per-child `lstat` symlink/reparse & `st_nlink == 1` check; keep strict SHA-256 for `Auto/Misora` bundles, receipts & active run JSONs; use stat-only `(st_dev, st_ino, st_size, st_mtime_ns)` for throwaway work/cache trees; parallelize work-tree scan with live `Spinner` item counts; parallelize leaf file unlink in `execute_reset()`.
2. **BUG-2 (`core/story_reset.py:486`):** Windows `PermissionError` crash deleting read-only (`0444`) `.local/web_cache/*.git/objects/*` files (`180/200` sampled read-only).
   - **Fix:** After identity & non-symlink verification, catch `PermissionError` on `unlink()`/`rmdir()`, clear read-only bit (`os.chmod(path, stat.S_IWRITE | stat.S_IREAD)`), and retry.
3. **BUG-3 (`core/story_packet.py:434-436`):** Fatal `NameError` (`family` and `_number` undefined) crashing EVERY Option 7 Repair Dispatch (`repair_story.send`).
   - **Fix:** Add `_NUMERIC_RE`/`_is_numeric()` and check `not isinstance(loaded.doc, (LipSyncOthersDocument, SubtitleDocument))`.
4. **BUG-4 (`core/repair_plan.py:202`):** `lipsync/love_1033` failed `Queue Untranslated JP` due to stale `d.review` from `preview_merge()`.
   - **Fix:** Clear `d.review = b""` in `_try_base_l_translate()` *(already applied locally)*.
5. **BUG-5 (`core/repair_story.py:92-94`):** Option 7 Repair Dispatch crashes with `configure --master-db or explicitly select --no-db` when `master_db` is unset (`misora_config.json` live state), even for LipSync/Movie batches.
   - **Fix:** Non-ADV batches always use `no_db=True`; ADV/mixed batches auto-fallback to `no_db=True` when `master_db` is unset and default `master_cdb_derived.db` is absent (still raising if an explicit `master_db` path is broken).
6. **BUG-6 (`core/regional_merge.py:334`):** `stage_values()` rejects raw `staged.warnings` instead of `structural_warnings(staged, jp)`, breaking ADV repair on bundles with benign Cygames quirks.
   - **Fix:** Use `structural_warnings(staged, jp)`.
7. **BUG-7 (`core/story_launcher.py:2383-2396`):** `_review_unresolved_cli` `batch_park` bypasses `lock()`, `Ledger.invalidate()`, and corrupt-file raw-bytes fallback.
   - **Fix:** Acquire workflow lock, handle empty `r.sha`, invalidate `Ledger`, and clean up unused `actionable_n` (`F841`).

## 3. Mandatory Verification Gates (Zero Claims Without Full-Lifecycle Proof)

1. **Repo-wide Ruff gate:** `py -3.12 -m ruff check --select E9,F821,F822,F823 core tools misora.py __init__.py` -> **0 errors**.
2. **Tier 2 suite + new regression tests:** `tests.run_tier --tier 2 -v` + `test_integrity_global_repair_redesign` -> **0 fail, 0 error**.
3. **Full Repair Lifecycle E2E (`%TEMP%` copy of live `love_1033`, `love_1016`, and 1 ADV bundle, real `master_db=None, no_db=False` config):** `Scan -> Session -> Queue -> Dispatch (send) -> Mock Reply -> Collect & Apply (install) -> Re-scan (0 JP, HEALTHY) -> Undo (byte-exact SHA)`.
4. **Live Read-Only Reset Benchmark:** `preview_reset(paths, "all", include_remote=False)` on real 108,150-file `D:\Reference\Misora-Reference` (<15s, 0 writes) + disposable `%TEMP%` `execute_reset("all")` with `0444` read-only `.local/web_cache/` files (0 `PermissionError`).
