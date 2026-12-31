# Wave 4A (`1.0.107`) — Issue #149 Part 2A (Phase C3 Expansion Across 14 Verified `0003.cdb` Text Tables)

**Date:** 2026-12-07  
**Repository:** `D:\Kyouka-Asset-Explorer-Beta` (`origin/main` baseline `1ab61777927c2db4988bb7d4a15ec585851ec7fb` / `1.0.106`)  
**Branch:** `feat/wave4a-cdb-phase-c3-tables-1.0.107` (pushed to `origin`; not merged)  
**Pushed Commit SHA:** `20e4cbf8d54b0461db03911c0f4d5ae43fd52127`

---

## 1. `git diff origin/main --stat` & Validation Results

```text
 IMPLEMENTATION_STATUS.md                 |   4 +-
 LEDGER.md                                |   2 +-
 README.md                                |   2 +-
 docs/ledger/MASTER_DB.md                 |  27 +-
 src/__init__.py                          |   2 +-
 src/cdb_anchor_map.py                    | 774 ++++++++++++++++++++++++++++---
 src/cli.py                               |  25 +-
 src/gui.py                               |  26 +-
 src/preset_store.py                      |  15 +-
 src/ui/completion_dialog.py              |  16 +-
 src/ui/download_right_panel.py           |  62 ++-
 tests/test_cdb_anchor_map.py             | 747 ++++++++++++++++++++++++++++-
 tests/test_preset_capabilities_and_ui.py | 131 ++++++
 tests/test_preset_store.py               |  90 +++-
 14 files changed, 1803 insertions(+), 120 deletions(-)
```

### Exact Validation Counts
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit 0**
- `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` -> **`GUI_IMPORT_OK` (exit 0)**
- Focused suite (`tests.test_cdb_anchor_map`, `tests.test_coneshell_v3`, `tests.test_preset_store`, `tests.test_preset_capabilities_and_ui`, `tests.test_gui_localization`) -> **`Ran 104 tests in 33.785s — OK (skipped=2)`** *(2 skips are platform FIFO and Windows unprivileged symlink tests in `tests/test_coneshell_v3.py`)*
- Full suite (`python -m unittest discover -s tests -v`) -> **`Ran 689 tests in 100.844s — FAILED (failures=1, skipped=5)`**
  - The sole failure is pre-existing external local fixture `D:\Kyouka-Reference\sample\0000011.unity3d` in `tests/test_story_sample_acceptance.py` (`test_nine_additional_story_prefix_samples_parse_without_modification`, subtest `sample='0000011.unity3d'`), whose local file on disk was modified at `2026-12-07 01:46:25` (`28ca3161...` vs pinned `4c6e682d...` in `main`; `tests/test_story_sample_acceptance.py` was not modified in this branch). All 688 other checks (including every CDB, CLI, preset, localization, and GUI test) passed.

---

## 2. Real Local JP `10071800` `0003.cdb` Resolution & Export Summary (20 Text Tables + `unit_data`)

- **Input:** `D:\Kyouka-Reference\sample\masterdata_master_0003.cdb` (SHA-256 `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`, preserved identically post-export; decoded SQLite SHA-256 `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`, `2,024` `v1_*` tables)
- **Outcome:** `partial` (`exit_code=2` with `skip_signature=True`), `anchor_resolution.status = "passed"`, `unresolved_tables = {}`, `warnings = []`, all 10 `category_statuses` = `"resolved"`

| Phase | Category | Logical Table | Twin Count | Table Rows | Exported Entries | Category Exported Total |
| :--- | :--- | :--- | :---: | ---: | ---: | ---: |
| C2 | `homescreen` | `unit_comments` | 2 | 4,659 | 4,659 | 4,659 |
| C2 | `guildhouse` | `room_unit_comments` | 2 | 9,373 | 9,373 | 9,373 |
| C2 | `skill` | `skill_data` | 2 | 8,192 | 5,821 | 19,203 |
| C2 | `skill` | `skill_action` | 2 | 24,925 | 13,382 | *(shared above)* |
| C2 | `monster` | `unit_enemy_data` | 2 | 2,482 | 4,667 | 4,928 |
| C2 | `monster` | `enemy_comment_override` | 2 | 261 | 261 | *(shared above)* |
| C3 | `item` | `item_data` | 2 | 1,817 | 3,634 | 3,634 |
| C3 | `equipment` | `equipment_data` | 2 | 1,485 | 2,970 | 3,714 |
| C3 | `equipment` | `unique_equipment_data` | 2 | 372 | 744 | *(shared above)* |
| C3 | `ex_equipment` *(opt)* | `ex_equipment_data` | 2 | 300 | 600 | 657 |
| C3 | `ex_equipment` *(opt)* | `ex_equipment_category` | 2 | 19 | 57 | *(shared above)* |
| C3 | `furniture` | `room_item` | 2 | 464 | 464 | 1,084 |
| C3 | `furniture` | `room_item_detail` | 2 | 620 | 620 | *(shared above)* |
| C3 | `caravan` *(opt)* | `caravan_dish` | 2 | 47 | 235 | 235 |
| C3 | `profile_ui` | `unit_profile` | 2 | 362 | 4,502 | 8,273 |
| C3 | `profile_ui` | `emblem_data` | 2 | 1,657 | 1,657 | *(shared above)* |
| C3 | `profile_ui` | `tips` | 2 | 191 | 191 | *(shared above)* |
| C3 | `profile_ui` | `quest_data` | 2 | 1,385 | 1,385 | *(shared above)* |
| C3 | `profile_ui` | `quest_area_data` | 2 | 187 | 374 | *(shared above)* |
| C3 | `profile_ui` | `daily_mission_data` | 2 | 164 | 164 | *(shared above)* |
| C2 | `enrichment` *(opt)* | `unit_data` | 2 | 465 | 0 *(enrichment)* | — |

---

## 3. Contract & Safety Verification (`149-F4`, `149-F5`, `149-F6`, Zero-JP)

1. **Composite-PK Anchoring on `room_item_detail` (`149-F4`):**
   - Verified locally in `0003.cdb` (`620` rows vs `464` distinct `room_item_id`s; PK order `(room_item_id, level)`).
   - Added `CompositeAnchorDigestPair` + `anchor_digest_composite()` + `_match_composite_primary()` (`src/cdb_anchor_map.py`) evaluating PK column permutations deterministically.
   - Real `0003.cdb` export produces `620` unique `entry_id`s (`room_item_detail:<room_item_id>|<level>:item_detail`) and `620` unique `record_key`s (`room_item_id=<id>,level=<lvl>`), and synthetic tests confirm multi-level `room_item_id=1` disambiguation.
2. **Optional-Missing Isolation & Fail-Closed Ambiguity (`149-F5`):**
   - Verified in `test_optional_missing_and_zero_row_tables_do_not_fail_export_and_record_status` (both absent and 0-row fixtures for `ex_equipment_data`, `ex_equipment_category`, `caravan_dish`): export completes cleanly (`outcome="complete"`), skips writing empty optional category files, and records `"optional_missing"` + warnings in `table_statuses`, `category_statuses`, `cdb_text_export_provenance.json`, `format_cdb_export_summary()`, `DatamineSummary.cdb_post_summary`, and `DownloadCompleteDialog`.
   - Verified in `test_ambiguous_optional_table_fails_closed`: ambiguous twin/column matches on `optional=True` (`caravan_dish`) fail closed (`outcome="failed"`, `exit_code=1`, `first_failed_stage="anchor_resolution"`).
3. **Category-Scoped Resolution (`149-F5`):**
   - `resolve_cdb_anchor_map(..., categories=...)` scopes table probing strictly to specs in the requested categories (plus `unit_data` only when a requested table sets `unit_id_column`). Verified in `test_category_scoped_resolution_ignores_missing_unrelated_tables` (`categories=["item"]` succeeds when `tips` is absent).
4. **CLI, Preset Store & GUI Compatibility (`149-F6`):**
   - CLI `--export-categories` supports all 10 categories plus `all` (`tests/test_cdb_anchor_map.py::test_cli_export_categories_all_and_c3_subset`).
   - Legacy 4-category `user_presets.json` recipes load non-destructively and preserve their 4 categories (`tests/test_preset_store.py::test_legacy_4_category_cdb_recipe_loads_cleanly_without_mutation`).
   - `src/ui/download_right_panel.py` renders all 10 category checkboxes in a 4-column × 3-row grid with `Select All` / `C2 Core` / `None` toggles synced with `sync_cdb_option_states()`, `_collect_cdb_panel_options()`, and `_apply_cdb_panel_fields()` (`tests/test_preset_capabilities_and_ui.py::test_real_tk_cdb_panel_renders_10_categories_toggles_and_legacy_apply`).
5. **Zero-JP Source Scan:**
   - **PASS** — `test_default_anchor_specs_contain_zero_japanese_dialogue` passes and `git diff main -- src/ tests/` shows `0` added lines containing Japanese Kana/Kanji characters.
