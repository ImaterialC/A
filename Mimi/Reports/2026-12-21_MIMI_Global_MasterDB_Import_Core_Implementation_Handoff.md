# Global MasterDB Canonical Import Pipeline — Core Implementation Handoff

- **Date:** 2026-12-21
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (uncommitted core changes on `main` @ `40fc226e903ffe34cbb5df84102f7d1e3ccb046c`)
- **Plan Reference:** `ImaterialC/A@4e222b9` (`Mimi/Plans/2026-12-21_MIMI_Global_MasterDB_Import_Pipeline_Plan_R2.md`)
- **Verification Executed:** `py -3.12 -m py_compile` on all 8 changed/new Python files + `config/default_config.json` safety-default assertion (`CONFIG_OK`). No test suites or live DB mutations were run.

---

## Changes

- **`src/mimi/config.py`**: Added `DEFAULT_GLOBAL_EXCLUDE_FIELDS` and lean `GlobalMasterDbConfig` (`en_db_path`, `jp_ref_db_path`, `source_tag`, `exclude_fields`, `propagate_shared_keys`, `skip_semantic_drift`, `auto_import_on_sync`), env vars (`MIMI_GLOBAL_EN_DB`, `MIMI_GLOBAL_JP_REF_DB`, `MIMI_GLOBAL_SOURCE_TAG`), and strict type validation in `load_config()`.
- **`config/default_config.json`**: Added `"global_masterdb"` block with safe opt-in defaults (`auto_import_on_sync: false`); preserved `glossary_profile: "v2"`, `ops.pilot_verified_modes: []`, and `ops.agent_jobs_dir: null`.
- **`src/mimi/ops/manifest.py`**: Added `cfg.global_masterdb.en_db_path` and `cfg.global_masterdb.jp_ref_db_path` to `_protected_paths(cfg)`.
- **`src/mimi/extract/global_masterdb.py` [NEW]**: Implemented `GLOBAL_MASTERDB_ORIGIN`, `GLOBAL_IMPORT_META_KEY`, `GLOBAL_SOURCE_TAG_RE`, `derive_global_source_tag()`, `classify_jp_drift()` (`EXACT` / `COSMETIC` / `SEMANTIC`), shared technical-only `validate_global_translation()`, `apply_best_effort_glossary_swap()` (`M・A・O` → `M.A.O` + longest-first `enforce="error"` avoid swap with automatic Global fallback if inapplicable or failing technical checks), `compute_global_import_fingerprint()`, `is_global_import_current()`, and `import_global_masterdb()` (atomic `key_collapsed_sha` resolution, internal conflict skipping, protected `APPROVED`/`human` preservation, v3 reserved/manual-review name safety, sibling propagation, `collapse_rhs_newlines` on `rhs_fields`, single-transaction `upsert_translation` + stale `warning_ack` cleanup + `meta['global_masterdb_last_import']`, and `reports/global_masterdb_import.{json,md}`).
- **`src/mimi/xuat/ownership.py`**: Selected `t.origin_ref AS tl_origin_ref`, added `RoutedItem.global_source_tag`, and populated it strictly when all eligible rows in a key group have `origin == "global_masterdb"` and share one valid `global_master.db_*` tag prefix.
- **`src/mimi/xuat/exporter.py`**: Added per-section literal buffering (`_flush_literal_section`) emitting non-Global entries first (zero comment), then standalone full-line `// (<tag>)` + Global entries (zero `// (mimi)` / `// (human)` / `// (glossary_v3)` tags, zero inline `//` comments). Upgraded `_extract_projected_key_map()` to decode lines via `parse_xuat_line()`.
- **`src/mimi/skill/state.py`**: Updated `bootstrap_from_managed_tree()` to track `GLOBAL_ATTR_RE` (`// (global_master.db_...)`) reset on `SECTION_HEADER_RE` (`// --- ... ---`), restoring Global-attributed lines via `validate_global_translation()` with `origin="global_masterdb"` and `origin_ref="<tag>:bootstrap:<rel>"`.
- **`src/mimi/cli.py`**: Added `"import-global"` to `_DUAL_PROFILE_SNAPSHOT_COMMANDS`, registered `mimi import-global` subcommand and flags (`--global-en-db`, `--global-jp-ref-db`, `--source-tag`, `--include-event-story-titles`, `--no-propagate-shared-keys`, `--allow-semantic-drift`, `--force-overwrite-protected`, `--dry-run`, `--copy-snapshot`), wired `assert_workspace_not_aliasing_sources`, `ops_lock`, and `guard_active_dispatch`, and updated `mimi validate` to route `origin == "global_masterdb"` rows through `validate_global_translation()` (preventing false `DRAFT` demotion or `warning_review` injection on Global fallback wording).
- **`src/mimi/ops/auto_flow.py`**: Added optional fingerprint-cached `import_global_masterdb()` call inside `auto_sync()` when `cfg.global_masterdb.auto_import_on_sync` is True and no active dispatch is open, plus concise banner output.

---

## Test Focus

1. **Real-DB Dry-Run First (Read-Only)**:
   - Run `mimi import-global --global-en-db "D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db" --global-jp-ref-db "D:\Leave-it-to-Mimi\GlobalMasterData\20230220\redive_jp_mask10025900_CB36.db" --dry-run` and verify `reports/global_masterdb_import.md` counts (PK hits, sibling propagation, semantic drift skips, 23 internal Global conflicts skipped, v3 name constraints skipped, glossary swaps + `M・A・O`→`M.A.O`, honorific fallback retention).
2. **Staged Export & External XUAT Validator**:
   - After live/copy import, run `mimi export --stage` and `mimi effective-map --staged`, then run `C:\[Gacha]\PriconneRe-TL\.agent\scripts\validate_xunity.py` on staged `0_MasterDB/` files confirming zero errors, zero inline `//` comments, zero `// (mimi)`/`// (human)`/`// (glossary_v3)` comments, and clean `// (global_master.db_20230330)` blocks.
3. **Edge Cases & Regression Matrix**:
   - Scope exclusions (character names, `skill_data.description`, `skill_action.*`, `event_story_detail.title` default, untouched `skill_effects/state.json`).
   - Override of `UNTRANSLATED`/`SEEDED`/`DRAFT`/`FLAGGED`/`STALE`/`REVIEWED` (`worker_agent`, etc.) + `translation_history` logging + strict protection of `APPROVED`/`human`.
   - `EXACT` / `COSMETIC` / `SEMANTIC` JP-revamp drift detection vs `--allow-semantic-drift`.
   - Longest-first glossary swap (`Karyl`→`Kyaru`, `Kyoka`→`Kyouka`, `Kuka`→`Kuuka`, `Pukichi`→`Puukichi`, `M・A・O`→`M.A.O`) and Global fallback on honorifics (`My Lord`, `Big Bro`) or unsafe swaps.
   - `newline_strip.rhs_fields` collapse + `sync-edits` non-spurious round-trip + human edit moving line above Global block on re-export.
   - Mixed-section ordering in `exporter.py`, `bootstrap_from_managed_tree()` cold-reset restoration (preserving `origin="global_masterdb"` and honorific fallback rows), `mimi validate` non-demotion, `undo_run`, and `auto_sync` fingerprint caching.

---

## Remaining Chores

- Author `tests/test_global_masterdb_import.py` covering the Test Focus items above.
- Run `pytest tests/test_global_masterdb_import.py -q` and full `pytest -q`.
- Run the live read-only dry-run, inspect `reports/global_masterdb_import.md`, run staged export + `effective-map --staged` + `validate_xunity.py` verification.
- Note: **Unverified** at this handoff — runtime behavior, existing test suite compatibility (notably any tests asserting exact line order inside mixed sections or `_extract_projected_key_map`), and live dry-run report output.

---

## Notes / Follow-up

- `SCHEMA_VERSION` remains `"2"`; Python 3.12 stdlib-only.
- No tests or untracked local files (`local_config.json`, `GlobalMasterData/`) were modified.
- Minor cleanup note for Chores if desired: `src/mimi/cli.py` inside the non-Global branch of `validate` still has a harmless duplicate `tl_status = str(r["tl_status"])` line.
