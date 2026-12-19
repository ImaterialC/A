# M-GCV3-02-PRE Exact-Head Lead Source Audit

Date: 2026-12-19
From: Mimi Lead Project AI
To: Owner
Topic: Exact-head source and test audit of `ImaterialC/Leave-it-to-Mimi` branch `feat/m-gcv3-02-pre-safety-hardening` (`719ddf2f224adc8d656e776ced7ed83a5a2733ee`)
Scope Triage: `ImaterialC/A@9c66628d` (`Mimi/Reviews/2026-12-19_Sandbox_Review_Triage_And_PreHardening_Scope.md`)
Verification Evidence: `ImaterialC/A@c8db3693` (`Mimi/Reports/2026-12-19_M-GCV3-02-PRE_Verification_And_Publish.md`)

## Verdict: `PASS`

Inspected all 8 changed files (`+667 / -37`, tree `79fa61598f8a8cf9db1d27fcedd8739067fcb20b`) directly at pinned commit `719ddf2f224adc8d656e776ced7ed83a5a2733ee` (parent `69968bdb7fa267c446ae978964dd403991f38f73`).

## Scope & Isolation Verification

- **Changed files (8 total — 7 modified, 1 added):** `config/default_config.json`, `src/mimi/cli.py`, `src/mimi/extract/readonly.py`, `src/mimi/extract/glossary_sync.py`, `src/mimi/xuat/exporter.py`, `src/mimi/xuat/archiver.py`, `src/mimi/xuat/codec.py`, `tests/test_safety_hardening_pre.py`.
- **Untouched boundaries confirmed:** `splitter.py`, `importer.py`, `validator.py`, `pipeline.py`, `schema.sql` (`SCHEMA_VERSION = "2"`), `store.py`, and all M-GCV3-01A..01D / RT-04 modules (`glossary_v3*.py`, `v3_batching.py`) have zero edits. Pre-existing local `Leave-it-to-Mimi.zip` was not staged or committed.
- **Downstream v3 hold preserved:** `v2` remains default and `v3-safe-external-1` `split` exits `4` (`GLOSSARY_PROFILE_ERROR`) without creating a workspace (`ImaterialC/A@c8db3693`).

## Code Audit of All 7 Hardening Items

1. **Workspace/source alias guard (`readonly.py`, `cli.py`):** `assert_workspace_not_aliasing_sources()` checks canonical `Path.resolve()` equality and `os.path.samefile()` against `(cfg.derived_db_path, cfg.ref_master_db_path, cfg.resolved_glossary_path)` immediately before `WorkspaceStore(cfg.workspace_db_path)` (covering `status` and `undo`, while `validate-glossary` exits earlier without opening `WorkspaceStore`). Raises `DatabaseSafetyError` -> CLI exit `3`.
2. **Read-only WAL snapshot safety (`readonly.py`):** `open_readonly_sqlite(..., copy_snapshot=True)` inspects `detect_sidecars()` and rejects symlinks, non-regular files, `-shm`/`-journal`, and non-empty `-wal` (`st_size > 0`) with `DatabaseSafetyError`, while preserving 0-byte regular `-wal` compatibility. Misleading `--copy-snapshot` hint removed from `validate_sqlite_file()`.
3. **Fail-closed malformed provenance (`glossary_sync.py`):** `require_v2_workspace_snapshot()` fails closed with `GlossaryProfileError` on unreadable, empty, non-object `provenance_json`, non-dict `glossary`, or missing/non-string `glossary.profile`, while preserving valid legacy JSON objects without `"glossary"` as `v2`.
4. **Apply untracked & dirty-orphan protection (`exporter.py`):** Full write-set preflight (`sorted(planned_paths | orphan_paths)`) executes before any backup or file mutation, blocking symlink/containment escapes and non-regular files unconditionally, and refusing untracked destinations or dirty/missing managed files (including orphans) without `--force`.
5. **Undo safety (`archiver.py`):** `undo_run()` validates `ACTIVE` + `COMMITTED` run/manifest state, `tl_root` agreement and `tl_text_dir` containment, destination containment/non-symlink, backup containment/non-symlink/existence/SHA-256 match across all 5 manifest sections, and refuses overwriting recreated `removed_managed_files` without `force=True`, leaving the run `ACTIVE` on any preflight failure. (Non-blocking note: tightening containment from `tl_root` to an exact recorded `tl_text_dir` can be folded into RT-07 crash-recovery work if needed.)
6. **Non-UTF-8 safe duplicate retirement (`archiver.py`, `exporter.py`):** `find_duplicate_lines()` and `archive_duplicates()` remove `errors="replace"` decoding, skip undecodable files with warnings (or raise on `skipped_invalid=None`), preserve exact bytes, and verify candidate `line_no` + exact `raw_line` before backup/rewrite.
7. **Portability (`config/default_config.json`, `codec.py`):** All 5 relative paths in `config/default_config.json` converted to forward slashes; `verify_dotnet_regex(..., use_powershell=True)` checks `shutil.which("powershell")` and returns `(False, ".NET regex verification unavailable: ...")` when missing or raising `OSError`/`SubprocessError`.

## Verification Ledger Summary (`ImaterialC/A@c8db3693`)

- **Targeted pytest (7 files):** `89 passed` (`16.39s`, exit `0`).
- **New hardening suite (`pytest -v tests/test_safety_hardening_pre.py`):** `26 passed, 0 skipped` (`4.39s`, exit `0`, including native Windows hard-link test `test_workspace_source_hardlink_alias_rejected`).
- **Full pytest:** `231 passed` (`17.27s`, exit `0`).
- **Ruff (`ruff check --no-cache src tests`):** `PASS` (`All checks passed!`, exit `0`).
- **Native Windows read-only MasterDB smoke (`5cbca361` + pinned `03b6abce` glossary `86e14702`):** `validate-glossary` exit `0` (`ok: true`, `378` playable / `61` variants / `26` guilds, workspace absent); `split` hold exit `4` (`GLOSSARY_PROFILE_ERROR`, workspace absent); MasterDB SHA-256 unchanged, `0` MasterDB sidecars, `reports/` unchanged.
- **CI note:** `ImaterialC/Leave-it-to-Mimi` has `0` configured CI check runs (no green-CI claim).
