# Leave-it-to-Mimi — 4 Targeted Production Improvements (Coding Handoff)

- **Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` baseline `4c94e4be6dedd84dc7d1cbe3fa22119130181c57`)
- **Date:** 2026-12-21
- **Status:** Core implementation complete; `py -3.12 -m py_compile` passed on all changed files. Full test suite and live re-export verification deferred to Chores Agent.

## Summary of Implemented Improvements

### 1. Configurable Independent LHS/RHS Newline Stripping (`newline_strip`)
- Added `newline_strip` block to `config/default_config.json` (`enabled: true`, `lhs_fields: []`, `rhs_fields: ["unit_data.comment", "room_unit_comments.description"]`), overridable via `local_config.json` deep-merge.
- Added `NewlineStripConfig`, `collapse_rhs_newlines()`, and `strip_lhs_newlines()` in `src/mimi/config.py` with strict config validation.
- Applied during XUAT export (`src/mimi/xuat/exporter.py`, `src/mimi/xuat/ownership.py`) so existing DB translations take effect immediately on re-export without re-translating:
  - `rhs_fields`: collapses `\r?\n` (and adjacent spaces) in English RHS into clean single spaces (`collapse_rhs_newlines`).
  - `lhs_fields`: removes `\r?\n` in Japanese LHS with no added space (`strip_lhs_newlines`) while aligning corpus-wide 4-form key deduplication, routing, conflict detection, and `bootstrap_from_managed_tree()` lookup indexing.
- Updated `src/mimi/workpack/validator.py` (Gate 6 skips `TOO_MANY_LINES`/`LINE_TOO_LONG`/`LONG_SINGLE_LINE` on `rhs_fields`), `src/mimi/ops/manifest.py` (`project_packet` propagates `source_table`, `strip_rhs_newlines`, and `rhs_newline_strip_fields`), and `src/mimi/ops/protocol.py` (`worker.py` `check_answer`/`check_checkpoint`/`check_response` do not penalize or force `\n` on `rhs_fields`).

### 2. Configurable Switch for Standalone `skill_action` Literal Rows (`include_skill_action_literals`)
- Added `"include_skill_action_literals": false` to `config/default_config.json` and `MimiConfig.include_skill_action_literals` in `src/mimi/config.py`.
- When `false` (default), excluded standalone `skill_action` literal rows (`source_table='skill_action'`, `field_path IN ('description', 'level_up_disp')`, `export_mode != 'skill_action_regex'`) from:
  - `compute_ordinary_mimi_delta()` (`src/mimi/db/store.py`)
  - `split_workpacks()` (`src/mimi/workpack/splitter.py`)
  - `resolve_corpus_ownership()` / `build_export_plans()` / `export_translations()` (`src/mimi/xuat/ownership.py`, `src/mimi/xuat/exporter.py`) — emits zero lines and zero `// --- skill_action.description ---` headers
  - `auto_flow.py` in-progress unit discovery and `bootstrap_from_managed_tree()` (`src/mimi/skill/state.py`).
- When `true`, previous behavior is preserved cleanly.

### 3. Closed Two Cygames Text-Revamp Re-Translation Gaps
- **Skill Effects revamps (`src/mimi/skill/state.py` — `sync_skill_state()`):** When a revamped JP lookup template mints a new `group_id` while removing the old `group_id`, removed old groups carrying `en_text`/`prior_en` are matched by overlapping `popup_ids` first (then `skill_ids` fallback, deterministically ranked: newly-removed > historically-removed, verified `en_text` > `prior_en`, larger overlap, lowest `group_id`). Matched new groups inherit the old translation as `prior_en` and are marked `STALE`; old groups stay `removed=True` so expired hooks are auto-removed on apply.
- **Ordinary drifted `origin='human'` entries (`binding.py`, `splitter.py`, `store.py`, `manifest.py`, `importer.py`, `materialize.py`, `state.py`):**
  - Updated `is_protected_translation()` to return `False` strictly when `status == "STALE"` and `source_sha256 != entry_source_sha256` (actual MasterDB source drift).
  - Updated `WorkspaceStore.upsert_translation()` to permit non-human replacement strictly when the existing row is `STALE` with `existing.source_sha256 != entry.source_sha256` and the incoming `source_sha256 == entry.source_sha256`, while archiving the prior human translation into `translation_history`. Non-drifted `APPROVED`/`human` rows remain strictly protected (`ProtectedTranslationError`).
  - Updated `manifest.project_packet()` so `STALE` entries also surface `repair.prior_english_hint` to workers.

### 4. Skill Effects Matching & Formatting Polish
- Updated `SKILL_NUMBER_CAPTURE = r"(\d+(?:\.\d+)?)"` in `src/mimi/xuat/patterns.py` (used by both `compiler.py` and `patterns.py`; existing `state.json` rules auto-upgrade via `_refresh_cached_skill_patterns()`). Updated the minimal exact-string assertion in `tests/test_phase6_regressions.py`.
- Shared `infer_verified_constant_value()` / `format_const_number()` in `src/mimi/skill/metadata.py` (reused by `reconstruct.py` with zero duplication) and surfaced `const_value` on visible `{0}` action facts (intersected across shared group owners in `extract_skill_group_metadata()` and preserved in `workflow.py`).
- Tightened `SKILL_GUIDE` in `src/mimi/ops/protocol.py`: single `\n` (not `\n\n`) directly after `Cast time: Xs.` before a conditional heading, blank line only between preceding `►` bullets and later conditional blocks, standard `PriconneRe-TL` combat abbreviations (`P.DMG`, `M.DMG`, `P.ATK`, `M.ATK`, `P.DEF`, `M.DEF`, `P.CRIT`, `M.CRIT`), and guidance to keep `{1}`..`{K}` placeholders even when `actions[].const_value` shows a fixed DB value.

## Edge Cases & Design Notes
1. **`lhs_fields` & 4-form key deduplication / bootstrap:** Single `\n` already collapses under XUnity's `perform_internal_trimming`, whereas `\n\n` does not. Computing effective LHS keys inside `resolve_corpus_ownership()` ensures `\n\n` stripping never creates silent duplicates across files or hides conflicting translations, and indexing the stripped-LHS SHA alongside the raw SHA in `bootstrap_from_managed_tree()` preserves cold-reset restoration when `lhs_fields` is non-empty.
2. **Shared-key `rhs_fields` guard:** In `exporter.py`, `collapse_rhs_newlines` runs when all backing `table.field` sources of a routed literal item are in `rhs_fields`, avoiding unintended stripping if an identical string is shared with a non-stripped dialogue table.
3. **Existing `state.json` & `const_value`:** Cached `compile_patterns`/`compiled_rules` auto-upgrade to `(\d+(?:\.\d+)?)` on next `auto_sync()`, while `const_value` is populated on fresh `sync_skill_state(force=True)` or next MasterDB update (since `level_up_disp_raw` is only in `master_cdb_derived.db`, not cached in `state.json`).

## Verification Performed & Unverified Scope
- **Verified:**
  - `py -3.12 -m py_compile` passed with exit 0 across all 22 modified Python files.
  - Parsed `config/default_config.json` and confirmed invariants (`glossary_profile == "v2"`, `ops.pilot_verified_modes == []`, `ops.agent_jobs_dir is None`, `include_skill_action_literals is False`, `newline_strip.enabled is True`).
  - `SCHEMA_VERSION` remains `"2"`; stdlib-only preserved; untracked local files untouched.
- **Unverified (for Chores Agent):** Full `pytest` suite, live re-export on local MasterDB/PriconneRe-TL, and new targeted unit tests for the 4 changes.

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- `config/default_config.json`, `src/mimi/config.py`: `newline_strip` (`NewlineStripConfig`, `collapse_rhs_newlines`, `strip_lhs_newlines`), `include_skill_action_literals`
- `src/mimi/xuat/ownership.py`, `src/mimi/xuat/exporter.py`, `src/mimi/xuat/patterns.py`: export-time LHS/RHS stripping, `include_skill_action_literals` exclusion, `SKILL_NUMBER_CAPTURE = r"(\d+(?:\.\d+)?)"`
- `src/mimi/db/store.py`, `src/mimi/workpack/binding.py`, `src/mimi/workpack/splitter.py`, `src/mimi/workpack/importer.py`, `src/mimi/workpack/materialize.py`, `src/mimi/workpack/validator.py`: standalone `skill_action` literal filtering, drifted `STALE` `origin='human'` re-queue & safe history-preserving overwrite, Gate 6 `rhs_fields` exemption
- `src/mimi/ops/protocol.py`, `src/mimi/ops/manifest.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/ops/collector.py`, `src/mimi/ops/wizard.py`, `src/mimi/cli.py`, `src/mimi/runner/pipeline.py`: worker newline exemption, `SKILL_GUIDE` polish, `STALE` hint projection, config wiring across all callers
- `src/mimi/skill/metadata.py`, `src/mimi/skill/reconstruct.py`, `src/mimi/skill/workflow.py`, `src/mimi/skill/state.py`: shared `infer_verified_constant_value()` -> `const_value` action hint, `sync_skill_state()` revamp `prior_en`/`STALE` inheritance, `bootstrap_from_managed_tree()` LHS-strip & literal filter alignment
- `tests/test_phase6_regressions.py`: minimal `SKILL_NUMBER_CAPTURE` assertion update

### Test Focus
1. **Real-program checks first:**
   - Re-export `Daring Tact_141301.txt` (via `mimi export --stage` or `auto-collect-apply` on local workspace) and verify:
     - `unit_data.comment` and `room_unit_comments.description` RHS have `\n` collapsed to single spaces (zero `\\n` in RHS).
     - Zero `// --- skill_action.description ---` or `// --- skill_action.level_up_disp ---` sections appear.
     - Skill Effects regexes in `0_MasterDB/Units/Daring Tact_141301.txt` use `(\d+(?:\.\d+)?)`.
   - Run `mimi auto-sync` and verify ordinary delta excludes standalone `skill_action` literal rows (`include_skill_action_literals=false`), and verify `state.json` auto-upgrades cached regexes to `(\d+(?:\.\d+)?)`.
   - Run a forced skill sync (`sync_skill_state(cfg, force=True)` on a temp copy or live check) to confirm `const_value` appears on fixed non-scaling `{0}` actions (e.g., Almond Eye / type 16 `v2==0` or type 10 `v3==0`).
2. **Targeted unit/regression tests:**
   - `newline_strip`: `enabled=False` toggle, `rhs_fields` single-space collapse (including `\n\n` and surrounding spaces), `lhs_fields` zero-space removal + 4-form dedup/conflict & `bootstrap_from_managed_tree()`, `validator.py` Gate 6 and `protocol.check_answer()` / `check_response()` accepting single-line EN on `rhs_fields` while still rejecting non-`rhs_fields`.
   - `include_skill_action_literals`: `False` excludes `skill_action.description`/`level_up_disp` literals in `compute_ordinary_mimi_delta`, `split_workpacks`, `resolve_corpus_ownership`, and `export_translations`; `True` restores them.
   - Revamp gaps: `sync_skill_state()` inheriting `prior_en` + `STALE` when a revamped JP template mints a new `group_id` sharing `popup_ids`/`skill_ids` (while removing old `group_id`); drifted `STALE` `origin='human'` row entering `split_workpacks`, passing `manifest.target_state`, importing cleanly via `import_responses` with prior human text archived in `translation_history`, while non-drifted `APPROVED`/`human` rows still raise `ProtectedTranslationError`.
   - Skill polish: decimal match (`12.5`) on `SKILL_NUMBER_CAPTURE`, `const_value` hint in `extract_skill_group_metadata()` (and disputed omission on shared mismatch), `SKILL_GUIDE` wording.

### Remaining Chores
- Run full `py -3.12 -m pytest` suite on `d:\Leave-it-to-Mimi` and add lean unit tests covering the 4 improvements above.
- Run linter (`ruff` if configured) on changed files.
- Execute real-program verification checks listed above and record results.
