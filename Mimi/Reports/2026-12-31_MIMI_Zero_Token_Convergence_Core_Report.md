# Leave-it-to-Mimi — Core Implementation Report (Rev 3 Zero-Token Convergence & Isolation Fixes)

- **Date:** 2026-12-31
- **Plan:** [2026-12-31_MIMI_Zero_PingPong_Drafts_Launcher_Isolation_Plan.md](../Plans/2026-12-31_MIMI_Zero_PingPong_Drafts_Launcher_Isolation_Plan.md)
- **Workspace:** `D:\Leave-it-to-Mimi` (uncommitted working tree edits; live DB cleanup, `export --apply`, and `Data Link.txt` update **not yet executed**)

## Changes
- `src/mimi/glossary/placeholder.py`: Removed standalone `|%3D` from `STRUCTURAL_PROTECTED_RE` while keeping `%3D` protected inside `<color%3D...>`, `[size%3D...]`, and `[url%3D...]` (`PROTECTED_SPAN_RE` unchanged).
- `src/mimi/glossary/assignment.py`: Updated `Assignment.fix_name()` to skip blocking `enforce='advisory'` entries and allow canonical `avatar_name` (`enforce='error'`) replacement across `aliases_jp` and punctuation variants (e.g. `ネフィ=ネラ` / `Nephi=Nela` -> `Nephi Nela`).
- `src/mimi/workpack/validator.py`: Added `normalize_latin_middot_en()` (`M・A・O` -> `M·A·O` outside protected spans) and `auto_fix_v4_avoid_en()` (non-overlapping right-to-left replacement of context-proven Gate 5 `error`/`warning` avoid hits).
- `src/mimi/workpack/importer.py`: Separated `Self-reference drop` into non-blocking `v4_advisory_flags`; ran `normalize_latin_middot_en()` and `auto_fix_v4_avoid_en()` before Gate 5 validation with rollback on unexpected hard error and `validation_json["auto_fixes"]` logging.
- `src/mimi/workpack/materialize.py`: Allowed `V4_DETERMINISTIC_ORIGIN` to supersede non-`APPROVED`/non-`human` literal-name siblings sharing a uniquely resolved canonical v4 unit key; expanded `_ALIGN_EXACT_FIELDS` with `event_navi_comment.character_name`, `caravan_navi_comment.character_name`, `seven_navi_comment.character_name`, and `gacha_pickup.name`.
- `src/mimi/ops/retry_isolated.py`: Added `STAGE0_HOST_REVALIDATED_ORIGIN`, `_try_stage0_recover_ordinary()`, and `recover_open_isolations_stage0()` for zero-token recovery of `OPEN` isolations from live `DRAFT` or non-truncated `prior_attempt_excerpt`.
- `src/mimi/ops/auto_flow.py`:
  - Included `"DRAFT"` in `_retry` statuses (fixes ghost-isolation drop bug).
  - Added `_count_unexported_updates()`, `_reconcile_drafts_unlocked()`, and `_converge_zero_token_unlocked()` wired into `auto_sync()` (when no active dispatch) and `auto_collect_apply()` (before export).
  - Added `Unexported` drift line to `_print_banner()` and updated `Drafts` hint.
  - Upgraded Launcher Option 5 with active-job check, Stage-0 zero-token recovery, worker mode picker (`Agent`/`GitHub`/`ZIP`/`Hybrid`), clean summary output, and out-of-workspace `agent_jobs_dir` warning.
  - Preserved launcher menu `[0-5]` (menus `6–8` remain free for the Dec 30 Overhaul plan).
- `src/mimi/db/store.py`: Added `exported_ready`, `draft`, and `untranslated` columns per category in `get_status_summary()`.
- `local_config.json`: Changed `ops.agent_jobs_dir` from `D:/Mimi/jobs` to `D:/Leave-it-to-Mimi/workspace/agent_jobs`.
- **Accidental non-core edits (made before stopping):** `docs/USAGE_GUIDE.md` (1-line `agent_jobs_dir` example update) and `tests/test_zero_token_convergence_and_isolation_fixes.py` (new test file; helper typo fix applied, re-run canceled/unverified).

## Test Focus
- `STRUCTURAL_PROTECTED_RE` allowing `＝` <-> `=` (`%3D`) in math/name text while holding `<color%3D...>`, `[size%3D...]`, `[url%3D...]` mutations.
- `normalize_latin_middot_en()` (`M・A・O` -> `M·A·O`) and `auto_fix_v4_avoid_en()` (`Big Brother` -> `Onii-chan`, `Geo-Niflhel` -> `Gio Nivlhel`) preserving protected spans.
- `Assignment.fix_name()` alias/punctuation auto-fix (`Nephi=Nela` -> `Nephi Nela`) and non-blocking `enforce='advisory'` names (`Shifuna`, `Rinto`, `Narumu`, `Sumire`).
- `materialize_v4_unit_names()` breaking `worker_*` sibling deadlock while still protecting `APPROVED` and `human` rows.
- `recover_open_isolations_stage0()`, `_retry` `"DRAFT"` inclusion, Option 5 mode picker, `workspace/agent_jobs` path validation, and `get_status_summary()` `draft`/`exported_ready` fields.

## Remaining Chores
- **Unverified:** `tests/test_zero_token_convergence_and_isolation_fixes.py` has NOT been re-run after fixing the 2 test helper calls (`load_active_glossary(cache_dir=...)` and `get_status_summary()`). Full `pytest` suite has not been run (`ruff check` passed and 117 targeted existing tests passed prior to stop).
- Close stuck job `20261230T194143Z_681d40b1b99b` (release 9 `RESERVED` isolations).
- Run live zero-token convergence (`reconcile-drafts` / `auto-sync`), `prune-db --vacuum`, and `export --apply` to update `0_MasterDB/Enemies.txt` (Pecorine Princess Shadow + 27 missing enemies + unlocked playable units).
- Add the 2 missing client-UI Data Link strings to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Data Link.txt` and validate with `validate_xunity.py --git-head`.
- Commit/revert `docs/USAGE_GUIDE.md` & `tests/test_zero_token_convergence_and_isolation_fixes.py` as desired.
