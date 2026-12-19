# `M-GCV3-02-PRE` Core Implementation Report — Core Pipeline Safety Hardening

- **Date:** 2026-12-19
- **Repository:** `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`)
- **Base commit:** `origin/main@69968bdb7fa267c446ae978964dd403991f38f73`
- **Local branch:** `feat/m-gcv3-02-pre-safety-hardening` (all changes left uncommitted per scope; no commit, push, PR, or merge performed)
- **Triage source:** `ImaterialC/A@9c66628d` — `Mimi/Reviews/2026-12-19_Sandbox_Review_Triage_And_PreHardening_Scope.md`
- **Sandbox reference:** `Mimi/20261219_sandbox/` (adapted cleanly for Windows + Linux; no blind file copies)

## Changed Files & SHA-256 Digests

| Status | Path | SHA-256 |
|---|---|---|
| Modified | `config/default_config.json` | `00a9d9595bdf5db9e847f62c6c858583e85e03b17d6f33570282f146a36de12e` |
| Modified | `src/mimi/cli.py` | `fff518d13bd33dba3bcddfd1ceeaab7a31c40e0d81f83737ca2b91c18471b046` |
| Modified | `src/mimi/extract/readonly.py` | `1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871` |
| Modified | `src/mimi/extract/glossary_sync.py` | `5ae40ebeb3fb1e043a694b2425a666b3cc120bfd29851530ec3bc3a5e9f262e1` |
| Modified | `src/mimi/xuat/exporter.py` | `f201a0bc4627db4443838b443b1c510b0afc54025118301a8da8b76e2e55dd26` |
| Modified | `src/mimi/xuat/archiver.py` | `932fc57929afb09444cf84857c162e75e6e40890ee1ef0c2074eb9c55dc376b3` |
| Modified | `src/mimi/xuat/codec.py` | `ad43f29e4a448d2a5b681d58ba1bbfe16a407bebbde6620d435cb272b6e8a594` |
| Added | `tests/test_safety_hardening_pre.py` | `f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e` |

`git diff --stat`: `7 files changed, 178 insertions(+), 37 deletions(-)` plus new `tests/test_safety_hardening_pre.py`. Pre-existing untracked `Leave-it-to-Mimi.zip` was untouched.

### Invariants Preserved

- Untouched: `src/mimi/workpack/splitter.py`, `src/mimi/workpack/importer.py`, `src/mimi/workpack/validator.py`, `src/mimi/runner/pipeline.py`, `src/mimi/db/schema.sql` (`SCHEMA_VERSION = "2"`), `src/mimi/db/store.py`, and all M-GCV3-01A..01D / RT-04 modules (`glossary_v3*.py`, `v3_batching.py`).
- Default glossary profile remains `v2`; all 13 `v3-safe-external-1` downstream holds remain intact.

## Summary of the 7 Safety Fixes

1. **Workspace/source alias guard (P0 #1 — `src/mimi/extract/readonly.py`, `src/mimi/cli.py`):** Added `assert_workspace_not_aliasing_sources(workspace_db_path, source_paths)` checking both canonical `Path.resolve()` equality and `os.path.samefile()` when both files exist (covering symlinks, hard links, and path traversal). Invoked in `cli.main()` against `(cfg.derived_db_path, cfg.ref_master_db_path, cfg.resolved_glossary_path)` immediately before `WorkspaceStore(cfg.workspace_db_path)` (including `status`), raising `DatabaseSafetyError` and exiting `3` (`DATABASE_SAFETY_ERROR`) before WAL mode or DDL can touch a source file.
2. **Read-only WAL snapshot safety (P1 #7 — `src/mimi/extract/readonly.py`):** In `open_readonly_sqlite(..., copy_snapshot=True)`, inspect `detect_sidecars(db_path)` and refuse any symlink, non-regular file, non-`-wal` sidecar (`-shm`, `-journal`), or non-empty `-wal` (`st_size > 0`) with `DatabaseSafetyError`. Regular 0-byte `-wal` remains permitted for existing `tests/test_extract_and_delta.py` compatibility. Updated the `validate_sqlite_file()` error hint to point to a clean, checkpointed snapshot instead of suggesting `--copy-snapshot` as a workaround.
3. **Fail-closed malformed provenance (P1 #11 — `src/mimi/extract/glossary_sync.py`):** In `require_v2_workspace_snapshot()`, removed silent fallback to `{}` / `v2` on JSON errors, missing/empty values, or non-dict payloads. Valid legacy JSON objects without a `"glossary"` key continue to be treated as `v2`; malformed JSON, non-object JSON, non-dict `"glossary"`, or missing/non-string `"glossary.profile"` now raise `GlossaryProfileError`.
4. **Apply untracked & dirty-orphan protection (P0 #4 — `src/mimi/xuat/exporter.py`):** Moved and expanded destination preflight after orphan calculation so the full write set (`planned_paths | orphan_paths`) is checked before any backup or file mutation. Refuses symlink escapes, paths outside `tl_text_dir.resolve()`, non-regular files, untracked existing destinations (without `--force`), and dirty or missing managed files including orphans (without `--force`).
5. **Undo safety (P0 #5 — `src/mimi/xuat/archiver.py`):** In `undo_run()`, before any file or DB mutation: verify `row["status"] == "ACTIVE"`, `manifest["run_id"] == rid`, `manifest["state"] == "COMMITTED"`, `manifest["tl_root"]` matches `row["tl_root"]`, and `tl_text_dir.resolve().is_relative_to(root)`; for every applicable manifest section (`created_managed_files`, `updated_managed_files`, `removed_managed_files`, `archived_files`, `archived_empty_files`), verify destination containment/non-symlink, backup containment/non-symlink/existence/SHA-256 match, and that pruned orphans have not been recreated (unless `force=True`). Any failure raises before writes, leaving the run `ACTIVE`.
6. **Non-UTF-8 safe duplicate retirement (P1 #12 — `src/mimi/xuat/archiver.py`, `src/mimi/xuat/exporter.py`):** In `find_duplicate_lines()`, decoded strictly with `utf-8-sig` (no `errors="replace"`); added optional `skipped_invalid: list[str] | None = None` so callers can skip undecodable files cleanly while direct callers with `None` fail loudly with `UnicodeDecodeError`. Wired `skipped_invalid` through `export_translations()` to emit warnings and preserve exact bytes. In `archive_duplicates()`, replaced `errors="replace"` with strict decoding (skipping with a warning on `UnicodeDecodeError`) and verified each candidate's line number and exact `raw_line` before backup/rewrite.
7. **Portability (P2 — `config/default_config.json`, `src/mimi/xuat/codec.py`):** Converted all 5 backslash relative paths in `config/default_config.json` (`workspace_db_path`, `archive_dir`, `staging_dir`, `extraction_schema_path`, `pattern_rules_path`) to forward-slash relative paths. In `verify_dotnet_regex(..., use_powershell=True)`, resolved PowerShell via `shutil.which("powershell")` and returned `(False, ".NET regex verification unavailable: ...")` when missing or when `subprocess.run()` raises `OSError`/`SubprocessError` instead of silently returning `(True, "")`.

## Test Coverage Added (`tests/test_safety_hardening_pre.py`)

Offline, pure-synthetic regression tests (Windows + Linux compatible; skips hard-link test cleanly if unsupported by filesystem):
- Item 1: hard-link alias refusal via CLI `status` (exit `3`, `DATABASE_SAFETY_ERROR`, unchanged source bytes); canonical `..` traversal check + CLI `--ref-master-db` and `--glossary-path` alias checks.
- Item 2: non-empty active `-wal` refused in `copy_snapshot=True`; 0-byte regular `-wal` allowed; `-shm` and `-journal` refused.
- Item 3: 8 malformed/invalid `provenance_json` cases raise `GlossaryProfileError`; valid legacy JSON objects without `"glossary"` pass as `v2`.
- Item 4: untracked destination and dirty managed orphan refused without `--force` with untouched bytes; multi-file preflight prevents creating sibling files when one target fails.
- Item 5: recreated orphan preserved and run remains `ACTIVE`; missing/tampered backup refused with run `ACTIVE`; wrong `Text` root refused; non-`COMMITTED` manifest refused.
- Item 6: end-to-end `export_translations(..., retire_duplicates="identical")` skips non-UTF-8 file with warning and preserves exact bytes; `find_duplicate_lines()` both `skipped_invalid` list mode and strict raise mode; `archive_duplicates()` skips non-UTF-8 candidate without rewriting.
- Item 7: `config/default_config.json` forward-slash relative path check; `verify_dotnet_regex()` reports unavailability when `shutil.which("powershell")` returns `None` or `subprocess.run` raises `FileNotFoundError`.

## Syntax Verification

- Command: `py -3.12 -m py_compile src/mimi/cli.py src/mimi/extract/readonly.py src/mimi/extract/glossary_sync.py src/mimi/xuat/exporter.py src/mimi/xuat/archiver.py src/mimi/xuat/codec.py tests/test_safety_hardening_pre.py`
- Result: **`PY_COMPILE_EXIT=0`**
- `config/default_config.json` parsed cleanly with `json.loads()`.

## Unverified / Remaining Chores

- **Unverified:** Runtime execution of `pytest` (both new and existing suites), `ruff check`, native Windows/Linux cross-OS execution, and real MasterDB checks (not run per core-implementation hard stop).
- **Test note for Chores Agent:** Confirm `tests/test_safety_hardening_pre.py` uses `--glossary-path` (verified in `cli.py`) and check whether any existing test expects `verify_dotnet_regex(..., use_powershell=True)` to return `(True, "")` when PowerShell is absent. Also verify line-ending warning observed on `src/mimi/extract/readonly.py` (`LF will be replaced by CRLF the next time Git touches it`) if repo formatting conventions matter.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: config/default_config.json; src/mimi/cli.py; src/mimi/extract/readonly.py (assert_workspace_not_aliasing_sources, open_readonly_sqlite); src/mimi/extract/glossary_sync.py (require_v2_workspace_snapshot); src/mimi/xuat/exporter.py (export_translations preflight & skipped_invalid); src/mimi/xuat/archiver.py (find_duplicate_lines, archive_duplicates, undo_run); src/mimi/xuat/codec.py (verify_dotnet_regex); tests/test_safety_hardening_pre.py
- Test Focus: full offline suite (especially test_safety_hardening_pre.py, test_extract_and_delta.py, test_glossary_profile_and_readonly.py, test_exporter_archive_and_undo.py, test_phase6_regressions.py); verify Windows hard-link test, Linux/POSIX path portability, and missing-PowerShell behavior
- Remaining Chores: run pytest, ruff check, review LF/CRLF diff on src/mimi/extract/readonly.py, and handle commit/PR/merge decisions
```
