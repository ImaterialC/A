# Leave-it-to-Mimi — PR 4A Execution Report (Curated Regex Consolidation + `template_regex` Compiler)

**Date:** 2026-12-24  
**Branch:** `feat/kyouka-v3-regex-templates-p4a` (branched from `main` @ `3aa97757bd7a3a1fb164e347303cbff766fd40ac`)  
**Plan Reference:** `Mimi/Plans/2026-12-24_MIMI_PR4_Minigames_And_Final_Table_Capture_Plan.md` (Rev 4 @ `d5ddb9ae3feb3953221eae5fede7f85781d7c197`)  
**Scope:** PR 4A only (core implementation + `py_compile` + read-only live sanity check; stopped for Chores handoff).

---

## Changes

- **`src/mimi/xuat/patterns.py`**
  - Added `ENEMY_LITERAL_ONLY_TABLES`, `TEMPLATE_REGEX_BLOCKED_TABLES`, and `pattern_specificity_key()`.
  - Extended `PatternRule` + `load_pattern_rules()` with optional `target_fields: tuple[str, ...] = ()`.
  - Added `compute_pattern_known_literal_shas()` (shared across `splitter.py`, `ownership.py`, `auto_flow.py`, and `cli.py status`) enforcing `t.source_sha256 = e.source_sha256` and `allowed_statuses`.
  - Hardened `preflight_pattern_rules()` to accept `store` or read-only `conn`, scope by `target_fields`, and unconditionally disable any rule targeting or matching `ENEMY_LITERAL_ONLY_TABLES` or enemy-only `skill_data`.
  - Added `load_template_regex_field_specs()`, `compile_template_regex_pattern()`, `build_template_regex()`, and `template_regex_replacement_to_en()` (supporting `r`/`sr`, `number`/`text`/`auto` captures, arbitrary `{N}` slot indices, repeated backreferences, literal `$` escaping, newline preservation, and bare-placeholder refusal).
- **`config/pattern_rules.json`**
  - Expanded from `3` to `47` enabled curated rules covering Missions, Deep Quest 5 realms (using established `PriconneRe-TL` `Talent.txt` names), Story Titles, Luna Tower, Knight Missions, Content Release, Training Quests, Event/Seven Quests, and `quest_stage_area_num` (`sr:` with `requires_group1_dict: true`).
  - Applied plural-`1` guards (`([2-9]|[1-9][0-9]+)`) on all plural-noun mission templates (`mission_clear_rank_stars`, `mission_pk_nodes`, `mission_chara_rank`, `mission_chara_recruit`, `mission_stars_total`, `mission_coop_players`).
- **`config/extraction_schema.json`**
  - Configured `"export_mode": "template_regex"` (+ `template_regex_kind`, `template_regex_capture`) on the 9 registered non-skill placeholder fields: `caravan_buddy.{description,effect_description1,effect_description2}`, `season_pack.receive_text`, `shop_item_description.description`, `gift_message.discription` (`sr`/`auto`), `hatsune_unlock_unit_condition.{top_description,description_2}`, `sd_navi_comment.description`.
- **`src/mimi/extract/extractor.py`**
  - Rejected `export_mode="template_regex"` on `TEMPLATE_REGEX_BLOCKED_TABLES`; downgraded rows lacking `{N}` placeholders to `"literal"`.
  - Recorded `snapshot_provenance["extraction_schema_sha256"] = sha256_file(schema_path)` for automatic `auto_sync()` schema refresh.
- **`src/mimi/xuat/ownership.py`** & **`src/mimi/xuat/exporter.py`**
  - Added `RoutedItem.kind == "template_regex"` + `source_sha256`, hard-blocked `template_regex` routing to `0_MasterDB/Enemies.txt`, and switched regex sorting to descending specificity (`pattern_specificity_key`) for first-match-wins XUAT order.
  - Emitted `template_regex` rules inside owning catalog files under `// --- <table>.<field> (template regex) ---` with `// mimi:tr=<eid16>:<sha16>` stamps and optional `// (<global_source_tag>)` attribution.
- **`src/mimi/db/store.py`**, **`src/mimi/ops/auto_flow.py`**, **`src/mimi/workpack/splitter.py`**, **`src/mimi/cli.py`**
  - Wired `covered_entry_ids` into `compute_ordinary_mimi_delta()`, `auto_sync()` banner (`+N via pattern rules`), and `mimi status` (`get_status_summary()`).
  - Wired `extraction_schema_sha256` refresh detection in `auto_sync()` so existing `mimi.db` workspaces automatically re-extract when `config/extraction_schema.json` changes.
  - Unified `splitter.py` onto `compute_pattern_known_literal_shas()`.
- **`src/mimi/skill/state.py`** & **`src/mimi/xuat/simulator.py`**
  - Taught `bootstrap_from_managed_tree()` to restore `template_regex` rules via `// mimi:tr=` stamp or compiled `(kind, pattern)` match without leaking Global attribution across non-global rules.
  - Added `covered_by_regex_keys` + `covered_by_regex_samples` to `diff_effective_maps()` so regex-retired literals are distinguished from true `removed_keys`.

---

## Verification Performed (Syntax + Read-Only Sanity Only)

- `python -m py_compile` on all 10 modified `.py` files: **PASS**.
- Read-only sanity check against local `data/mimi.db` (pre-PR2/3 snapshot): **PASS** (`active=24/47`, `disabled=0`, `covered_entries=3,403`, `0` enemy hits, all 6 plural-`1` probes rejected).
- Read-only in-memory 256-table sanity check against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`: **PASS** (`active=47/47`, `disabled=0`, `covered_rows=15,460`, `template_regex` round-trip `46/46` ok / `0` fail, `gift_message` specificity ordering `PASS`).
- **Unverified (deferred to Chores):** Full `pytest` suite, new unit tests (`tests/test_pr4a_regex_and_templates.py`), PowerShell `.NET` regex compile verification (`verify_dotnet=True`), live `auto_sync` re-extract + `mimi export --stage` + `mimi effective-map --staged` end-to-end check, and git push/PR creation for `Leave-it-to-Mimi`.

---

## Test Focus

1. `preflight_pattern_rules()`: enemy-table hard block (`ENEMY_LITERAL_ONLY_TABLES` & enemy-only `skill_data`), `target_fields` scoping, and `compute_pattern_known_literal_shas()` parity across `splitter.py`, `ownership.py`, `auto_flow.py`, and `cli.py status`.
2. `build_template_regex()` & `template_regex_replacement_to_en()`: numeric `r:`, mixed `sr:` (`gift_message`), non-zero-based `{1}` (`season_pack`), repeated `{0}`, NGUI tags (`[FFBB00,CE4F00]{0}[-]`), embedded `\n`, literal `$` escaping, bare `'{0}'` refusal, and `.NET` `verify_dotnet=True`.
3. `ownership.py` / `exporter.py`: descending specificity ordering (first-match-wins), `Enemies.txt` refusal for `template_regex`, and `_assert_unique_section_headers()` with mixed literal + `template_regex` + `pattern_rule` sections.
4. `auto_flow.py`: `extraction_schema_sha256` change triggering `needs_extract = True` on existing `mimi.db`, plus `compute_ordinary_mimi_delta()` excluding `covered_entry_ids` from `pending`.
5. `state.py` & `simulator.py`: `bootstrap_from_managed_tree()` cold-reset round-trip for `// mimi:tr=` (both ordinary and Global-tagged, ensuring Global tag does not bleed onto subsequent non-global rules) and `diff_effective_maps()` reporting `covered_by_regex_keys` with `removed_keys == 0`.
6. Plural-`1` guards on `config/pattern_rules.json` (confirming `1` stays literal on all 6 plural-noun rules).

---

## Remaining Chores

- Author `tests/test_pr4a_regex_and_templates.py` covering the Test Focus items above.
- Run full `pytest -q` suite on `feat/kyouka-v3-regex-templates-p4a` and verify zero regressions.
- Run live `mimi export --stage` + `mimi effective-map --staged` check (and PowerShell `.NET` regex smoke check on all 47 `pattern_rules.json` rules + 46 `template_regex` rows).
- Push `feat/kyouka-v3-regex-templates-p4a` and open/merge PR 4A before starting PR 4B.
