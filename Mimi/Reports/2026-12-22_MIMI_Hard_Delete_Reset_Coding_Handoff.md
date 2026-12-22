# Leave-it-to-Mimi — Hard Delete / Reset Core Implementation Handoff

- **Repo / Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `62b33dc5135a29876789a653679554215f7bcf72`
- **Date:** 2026-12-22
- **Constraints honored:** Python 3.12 stdlib-only, `SCHEMA_VERSION = "2"`, `config/default_config.json` untouched, zero edits to read-only/local assets.

## Changes

- **`src/mimi/ops/reset.py`** (new):
  - `plan_reset()`, `format_reset_plan()`, `execute_reset()`, `run_reset_menu()`
  - 4 reset scopes (`RESET_SCOPES = ("db", "jobs", "masterdb", "all")`), with mandatory `[y/N]` (default `N`) or `--yes` confirmation on `masterdb` and `all` (fails closed via `ResetConfirmationError` if non-interactive without `--yes`).
  - Path confinement & anti-catastrophe guards (`_assert_safe_delete_target`, `_resolve_managed_masterdb_dir`, `_is_dangerous_root`, `_collect_agent_job_targets`, `_classify_archive_runs`).
  - Windows file-lock hygiene: deletes `mimi.db` before `-wal`/`-shm`/`-journal` sidecars; catches `PermissionError`/`OSError` per target with actionable messages; uses `pathlib`/`shutil` only under `ops_lock(manifest.operation_lock(cfg))`.
- **`src/mimi/cli.py`**:
  - Added `mimi reset` subcommand (`--scope {db,jobs,masterdb,all}`, `--yes`, `--dry-run`, `--include-skill-state`).
  - Runs prior to glossary/profile/WorkspaceStore checks so reset works on missing, corrupt, or cross-profile workspaces; interactive TTY without `--scope` opens `run_reset_menu(cfg)`; non-interactive or `--json` without `--scope` fails with exit code `2`.
  - Handles `ResetSafetyError` / `ResetConfirmationError` with exit code `5`.
- **`src/mimi/ops/auto_flow.py`**:
  - Added Option `4. Hard Delete / Reset` to `_print_banner()` and `run_launcher()` (`Select [0-4]`).
  - After a successful `db` or `all` reset inside the launcher, prompts `"Re-sync now and return to main menu? [y/N] (Enter exits cleanly): "` so exiting does not immediately re-create `mimi.db`.

## Key Design Decisions

1. **`data/skill_effects/state.json` coherence (Scope 1 `db` vs Scope 4 `all`):**
   - Scope 1 (`db`) preserves `data/skill_effects/state.json` by default (matching Scope 4's explicit `"plus state.json and archive/"`) and reports its preserved `done`/`pending` summary plus a note explaining `--include-skill-state` / `--scope all` and `bootstrap_from_managed_tree()` when `0_MasterDB/` still exists.
   - Scope 1 also deletes `data/.mimi.db.ops.json` so `auto_sync` does not crash on a dangling active dispatch pointer.
2. **`ops.agent_jobs_dir` confinement (Scope 2 `jobs` & Scope 4 `all`):**
   - Validates roots via `manifest.agent_jobs_root(cfg)` plus root/home/project-root/symlink refusal.
   - Surgically removes ONLY verified Mimi job run subdirectories (matching `^\d{8}T\d{6}Z_[0-9a-f]{12}$` with worker markers or referenced in `dispatch/*/manifest.json`), leaving `agent_jobs_dir` itself and any unrelated user items intact and reported as preserved.
3. **`data/archive/` & `managed_files` drift interaction (Scope 1 `db` & Scope 3 `masterdb`):**
   - Deleting `mimi.db` while `0_MasterDB`-only `COMMITTED` manifests remain in `data/archive/` would trigger `InterruptedApplyError` (`COMMITTED manifest missing archive_runs DB row`) on the next `auto-collect-apply`.
   - Deleting `0_MasterDB/` while `managed_files` still has `0_MasterDB/%` rows would trigger `Missing Mimi-managed file(s) on disk` on the next `auto-collect-apply`.
   - Scope 1 and Scope 3 prune `0_MasterDB`-only apply archives matching `cfg.tl_text_dir` (preserving any archive containing unmanaged duplicate-retirement backups with a warning), and Scope 3 clears `managed_files` (`0_MasterDB/%`) and pruned `archive_runs` rows in `mimi.db`. Scope 4 (`all`) clears all entries in `data/archive/` (skipping `.gitkeep`).

## Verification Performed

- `py -3.12 -m py_compile src/mimi/ops/reset.py src/mimi/cli.py src/mimi/ops/auto_flow.py` — **PASS** (`COMPILE_OK`).
- Full test suite, new unit tests, lint (`ruff`), and live smoke tests are **unverified** (handed off to Chores Agent).

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `src/mimi/ops/reset.py` (`plan_reset`, `execute_reset`, `run_reset_menu`), `src/mimi/cli.py` (`mimi reset`), `src/mimi/ops/auto_flow.py` (launcher Option 4).
- **Test Focus:**
  - All 4 scopes (`db`, `jobs`, `masterdb`, `all`) + `--dry-run` + `--include-skill-state` + `--json`.
  - Destructive confirmation: default `N` on empty Enter, fail-closed non-interactive without `--yes` (exit 5), proceeds with `--yes`.
  - Path confinement: refuses symlinks, roots, project root, `local_config.json`, `GlobalMasterData/`, `master_cdb_derived.db`, `glossary.json`, unmanaged `PriconneRe-TL` files; preserves non-Mimi items in `agent_jobs_dir` and unmanaged-retirement archives in Scopes 1 & 3.
  - Scope 2 (`jobs`) DB cleanup preserves `entries`, `translations`, `managed_files`, `archive_runs`, and `0_MasterDB/`, while clearing `OPEN` workpacks, `workpack_items`, `workpack_latest_generation`, open bindings, and `ops_receipt:v1:*`.
  - Scope 3 (`masterdb`) followed by `auto-collect-apply` succeeds without missing-file or archive drift errors; Scope 1 (`db`) followed by `auto-sync` + `auto-collect-apply` succeeds without `InterruptedApplyError`.
  - Launcher Option 4 (`mimi.bat`) interactive flow, including post-reset re-sync `[y/N]` prompt on `db`/`all`.
- **Remaining Chores:** Add focused unit tests in `tests/test_reset.py`, run full `pytest` suite and `ruff check`, and perform live `--dry-run` / isolated smoke verification.
