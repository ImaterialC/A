# Option B CLI-First Recursive `RedirectedResources/` & UX — Core Implementation Report

- **Date:** 2026-12-22
- **Target Repo / Branch:** `ImaterialC/Misora-Editor` (`fix/option-b-cli-subfolder-ux` branched from `origin/main` @ `3922b784082ec11037dc8e9fa183c5d8ee0b0d66`, working tree left **uncommitted** for Chores Agent)
- **Approved Plan:** `Misora/Plans/2026-12-22_OPTION_B_CLI_Subfolder_And_UX_Plan.md`
- **Status:** Core implementation complete; single BOM-safe in-memory `compile()` check passed (`COMPILE_OK`), public-repo hygiene check passed (`HYGIENE_OK`). Stopped before executing CLI commands, editing/running test suites, regenerating symbol index, or updating source-project docs.

## Changes

- **`core/story_workflow.py`** — Replaced flat `!!Index.md` / `.gitignore` `##CR ignore` tracking with recursive `RedirectedResources/` scanning, subfolder install targeting, zero-friction config/auto-discovery, unified CLI/GUI orchestration, and lightweight interactive launcher:
  - **Config & auto-discovery:** Added `DEFAULT_CONFIG_FILENAME` (`misora_config.json`), `DEFAULT_WORK_DIR_NAME` (`story_work`), `DEFAULT_OUTPUT_SUBDIR` (`Auto/Misora`), `output_subdir` (`MISORA_STORY_OUTPUT_SUBDIR`), `validate_output_subdir()`, `load_misora_config()` (BOM-safe `utf-8-sig`), `save_workflow_config()` (atomic read-modify-write preserving unrelated `misora_config.json` keys), and `discover_workflow_paths()` (reads `bepinex_project_folder` / `project_folder` / `last_opened_dir` / `saved_opened_files` / `recent_files` plus unique depth-1 sibling fallback; never auto-guesses `web_repo_dir` or `web_repo`).
  - **Precedence:** Updated `resolve_workflow_paths()` to `CLI > MISORA_* env > saved config > auto-discovery > defaults` with explicit source labels (`cli`/`env`/`saved`/`auto`/`default`/`unset`), plus `--config` / `MISORA_STORY_CONFIG` and `--no-config` for hermetic test/CI runs.
  - **Recursive scanner:** Removed `_GLOBAL`, `_INDEX`, `_global_ids()`, `_completed()`, `_record_install()`, and `"Translated / Not installed"`. Added `InstalledBundle`, `_classify_resource_path()`, and `_scan_redirected_resources()` (`os.walk(..., followlinks=False)`, skips dot-dirs, `_disabled`, `_backup`, symlinks/reparse points, and non-7-digit story bundles; isolates 0-byte bundles into `zero_byte_warnings`; ranks matches per `PrincessRedirector 2.0.0` default `., Manual, Global, *, Auto` + `(depth, rel_path.casefold())`; classifies `Global/` & `Legacy_Global/` as `Global`, `Manual/` as `Manual`, configured `output_subdir` as `Misora`, other `Auto/` as `Auto`, and root/`*` as `Custom`; surfaces shadowed duplicate paths in `Story.detail`).
  - **Subfolder install & eligibility:** `_eligible_reason()` skips any story already installed anywhere under active `RedirectedResources/**` and refuses to collide with 0-byte bundles; `_install_episode()` re-scans immediately before calling `rebuild_bundles(..., overwrite=False)` targeting `RedirectedResources/<output_subdir>/storydata_<ID>.unity3d` with zero index writes.
  - **Unified orchestration & CLI UX:** Consolidated CLI `send` and `install` directly onto `send_stories()` and `install_stories()` (via `_emit_batch_outcome()`), removing the duplicated `_run_episodes()` / `_send()` / `_install()` execution path. Added `config` subcommand (`--show`, `--save-detected`, `--clear`, plus path flags), compact actionable `scan` default output (`Ready to verify`, `Queued`, `Broken workpack`, duplicates, 0-byte warnings) with `--all` / `--status` / `--origin` / `--search` / `--limit` / `--summary`, and `_run_launcher()` (4-option interactive menu on TTY no-arg launch).
- **`story.bat`** — Added UTF-8 console setup (`chcp 65001 >nul 2>&1`, `set "PYTHONUTF8=1"`) matching `mimi.bat`; zero personal paths.
- **`.gitignore`** — Added `story_work/` under local Misora runtime state.
- **`ui/dialogs/story_workflow.py`** — Minimal compatibility sync (Option A): removed `"Translated / Not installed"` filter/counter, added `"Auto"`/`"Custom"` origins plus duplicate/0-byte counts, wired `_read_raw_config()` + `_REPO_ROOT` into `resolve_workflow_paths()` so the dialog inherits auto-discovery and default `work_dir`, passed `output_subdir` into `scan()`, and fixed the PR #61 audit nit restoring `ttk.Combobox` widgets to `state="readonly"` in `_set_busy(False)`.

## Design Choices & Live-Codebase Snags Flagged

1. **`misora.py` needed zero edits:** `misora.py` already round-trips `"story_workflow"` via `normalize_workflow_config()`, so adding `"output_subdir"` to `STORY_WORKFLOW_ENV_VARS` persists cleanly without touching `misora.py`.
2. **Default `story_work/` may not exist on first `scan`:** `scan()` handles a non-existent `work_dir` gracefully without creating it, keeping `scan` 100% read-only.
3. **`Legacy_Global/` rank note (outside Misora scope):** Under `PrincessRedirector 2.0.0`'s default `FolderPriorityOrder = ., Manual, Global, *, Auto`, `Legacy_Global/` sits in rank `3` (`*`) rather than rank `2` (`Global`). Misora accurately displays its origin as `Global` while preserving the redirector's exact winner rank (`Manual > Global > Legacy_Global > Auto/Misora`). Renaming `Legacy_Global/` -> `Global/` in `PriconneRe-TL` or adding `Legacy_Global` to `PrincessRedirector.cfg` remains an optional follow-up.
4. **Line-ending warning on `git diff`:** `core/story_workflow.py`, `story.bat`, and `ui/dialogs/story_workflow.py` were written with LF (git noted LF->CRLF conversion on Windows checkout). Check line endings before committing so the diff stays clean.
5. **Version & CI invariants:** `__init__.py` untouched (`__version__ = "1.4.15.38"`), `core/story_batch/` untouched, Hosted CI suite count remains `40`.

## Verification Performed & Unverified

- **Verified:**
  - `py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; [compile(Path(p).read_bytes().decode('utf-8-sig'), p, 'exec') for p in ('core/story_workflow.py', 'ui/dialogs/story_workflow.py')]; print('COMPILE_OK')"` -> `COMPILE_OK`.
  - Public-repo path/slug scan across `.gitignore`, `core/story_workflow.py`, `story.bat`, and `ui/dialogs/story_workflow.py` -> `HYGIENE_OK`.
- **Unverified (deferred to Chores Agent):**
  - No CLI invocations, live-data scans, `7023000.unity3d` E2E runs, GUI smoke checks, unit test updates/runs, or symbol index regeneration have been executed yet.

## Test Focus

- Recursive detection & winner ranking across `Legacy_Global/`, `Global/`, `Manual/**`, `Auto/Misora/`, `Auto/<other>/`, custom `*`, and flat root `.`, excluding `storydata_movie_*`, `_disabled/`, `_backup/`, dot-dirs, symlinks, and 0-byte bundles.
- Duplicate shadowing warnings in `scan` and collision blocking in `send` / `install` when an episode already exists anywhere under active `RedirectedResources/**` or as a 0-byte file.
- `CLI > env > saved > auto > default` precedence, `--no-config` hermeticity, `save_workflow_config()` preserving unrelated `misora_config.json` keys, and zero auto-guessing of `web_repo_dir` or ambiguous sibling roots.
- Consolidated `send_stories()` / `install_stories()` CLI exit codes (`0` clean/skipped, `1` error/review/broken, `2` usage) and unchanged-dialogue / soft-flag review gates.
- Fresh-process zero-Tk / lazy-UnityPy import check and strict zero-personal-paths check.

## Remaining Chores (Remaining Verification Checklist for Chores Agent)

1. **Real CLI against live read-only data first:**
   - Run `story.bat config` with no flags/env vars in `D:\Misora-Editor`; confirm `cdn_root` (`D:\CDN`), `translation_root` (`C:\[Gacha]\PriconneRe-TL`), `work_dir` (`D:\Misora-Editor\story_work`), `output_subdir` (`Auto/Misora`), and `web_repo_dir` (`unset`).
   - Run `story.bat scan` (no flags) and `story.bat scan --status Untranslated --search 7023000`; confirm `2,367` `Installed [Global]`, `4` `Installed [Manual]`, `7,163` `Untranslated`, and confirm `D:\CDN` / `C:\[Gacha]\PriconneRe-TL` remain untouched (`git status` clean).
2. **Disposable `7023000.unity3d` 3-route E2E in scratch dirs (no `!!Index.md`, no `.gitignore`):**
   - Test `local`, `zip`, and `web` (local bare git remote) routes installing to `<scratch_repo>/.../RedirectedResources/Auto/Misora/storydata_7023000.unity3d`.
   - Verify repeat install skips as `Installed [Misora]`, deleting the workpack still reports `Installed [Misora]` on `scan`, adding a `Manual/` copy causes `Manual` to win with duplicate warning, and 0-byte file blocks overwrite.
   - Smoke-check `story.bat` TTY interactive menu in Windows terminal and confirm clean exit `0`.
3. **Contract tests & repo chores:**
   - Update `tests/test_story_workflow_headless_contract.py` for recursive `RedirectedResources/`, `Auto/Misora/`, config/auto-discovery precedence, compact `scan` filters, and consolidated CLI/API behavior (remove `!!Index.md` / `##CR ignore` fixtures).
   - Run `py -3.12 -m unittest tests.test_story_workflow_headless_contract tests.test_story_batch_headless_contract -v`.
   - Update the Option B row in `docs/architecture/ARCHITECTURE.md` and regenerate/verify `docs/architecture/MISORA_SYMBOL_INDEX.md` (`py -3.12 tools/generate_symbol_index.py` + `--check`).
   - Quick GUI smoke check of `Tools -> Story Translation...` (inherits auto-discovered paths, readonly comboboxes stay `readonly` after busy cycle).
   - Run full 40-suite headless check, normalize line endings if needed, commit and push `fix/option-b-cli-subfolder-ux`, and open PR against `main`.
