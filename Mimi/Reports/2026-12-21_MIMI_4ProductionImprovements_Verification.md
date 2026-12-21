# Leave-it-to-Mimi — 4 Production Improvements (Verification Report)

- **Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` baseline `4c94e4be6dedd84dc7d1cbe3fa22119130181c57`)
- **Coding Handoff:** [2026-12-21_MIMI_4ProductionImprovements_Coding_Handoff.md](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_4ProductionImprovements_Coding_Handoff.md)
- **Date:** 2026-12-21
- **Status:** Verified — all automated tests, linter checks, and real-program read-only checks passed.

## 1. Automated Tests & Lint
- **Existing test suite:** `py -3.12 -m pytest -q` -> **342 passed in 41.36s**.
- **New regression tests** (`tests/test_production_improvements.py`): **5 passed in 1.47s**, covering:
  1. `test_newline_strip_config_helpers_and_exporters` (`enabled=True/False`, `collapse_rhs_newlines`, `strip_lhs_newlines`, export-time RHS stripping, Gate 6 exemption, `protocol.check_answer()` exemption).
  2. `test_lhs_strip_dedup_and_bootstrap_lookup` (`lhs_fields` zero-space removal with `\n\n`, `bootstrap_from_managed_tree()` matching stripped key, export emitting stripped LHS).
  3. `test_include_skill_action_literals_switch` (`False` omits standalone `skill_action.description`/`level_up_disp` from delta, splitter, and exported files including section header; `True` restores them).
  4. `test_drifted_human_stale_requeued_and_history_preserved` (drifted `STALE` `origin='human'` row re-enters `split_workpacks`, surfaces `repair.prior_english_hint` in `project_packet`, imports cleanly via `import_responses`, archives prior human text to `translation_history`, while non-drifted `APPROVED`/`human` still raises `ProtectedTranslationError`).
  5. `test_skill_revamp_prior_en_inheritance_and_polish` (`SKILL_NUMBER_CAPTURE` decimal match, `SKILL_GUIDE` wording & abbreviations, `const_value` hint + disputed omission on shared mismatch, `sync_skill_state()` revamp `prior_en` + `STALE` inheritance while marking old group `removed=True`).
- **Lint (`ruff 0.17.6`):** Caught and fixed 2 unused imports:
  - `src/mimi/skill/reconstruct.py`: removed unused `format_const_number as _format_const_number`.
  - `tests/test_production_improvements.py`: removed unused `utc_now_iso`.
  - Re-ran `py -3.12 -m ruff check` on all 23 Python files -> **All checks passed!**

## 2. Real-Program Verification Checks (Read-Only on Live DBs)
Run against `d:/Leave-it-to-Mimi/local_config.json` (`glossary_profile: "v3-safe-external-1"`, `data/mimi.db`, `D:/Kyouka-Asset-Explorer-Beta/master_cdb_derived.db`, `data/skill_effects/state.json`) without mutating live `PriconneRe-TL`:
- **Standalone `skill_action` literal switch (`include_skill_action_literals: false`):**
  - `false`: `total_ordinary=61,213`, `done_by_mimi=1,946`, `pending=59,267`.
  - `true`: `total_ordinary=63,647`, `done_by_mimi=1,992`, `pending=61,655`.
  - Excluded standalone `skill_action` literal rows: **2,434**.
- **`Daring Tact_141301.txt` export plan (`build_export_plans`, `unit_ids=[141301]`):**
  - Plan: `('0_MasterDB/Units/Daring Tact_141301.txt', 48, ['room_unit_comments', 'skill_data', 'skill_effects', 'unit_comments', 'unit_data', 'unit_profile'])`.
  - `skill_action.*` section headers: `[]` (**0**).
  - RHS `\n` hits in `unit_data.comment` / `room_unit_comments.description`: `[]` (**0**).
  - Skill regexes: **3** total, **3/3** using `(\d+(?:\.\d+)?)`.
- **`state.json` cached pattern refresh (in-memory copy):**
  - `_refresh_cached_skill_patterns()` -> `changed=True`, `active_verified=39`, `groups_with_decimal_capture=1324`.
- **`const_value` hints on live `master_cdb_derived.db`:**
  - **1,067** total `const_value` hits across `READY_FOR_1B` popups.
  - Almond Eye (`141101`): `[(141101, 1411001, 3, 10, '6'), (141101, 1411001, 5, 10, '1'), (141101, 1411001, 6, 16, '150'), (141101, 1411002, 8, 16, '100')]`.

## 3. Notes / Ready State
- Changes remain uncommitted on `ImaterialC/Leave-it-to-Mimi` (`main`) ready for owner review/commit.
- Live `PriconneRe-TL` was not overwritten during verification; running `mimi.bat` Option 2 (`Collect & Apply`) will apply the stripped newlines, remove `skill_action.description` headers, and upgrade skill regexes to `(\d+(?:\.\d+)?)` immediately.
