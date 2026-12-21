# LipSyncOthers Core Implementation Handoff Report

**Date:** 21 December 2026  
**Plan:** [2026-12-21-lipsyncothers-dialogue-export-rev2.md](../Plans/2026-12-21-lipsyncothers-dialogue-export-rev2.md) (commit `e7b20d6`)  
**Worktree:** `D:\Kyouka-Asset-Explorer-Beta-lipsync`  
**Branch:** `feat/lipsyncothers-dialogue-export` (branched from `origin/main` at `9c82cffcb3c39dbbfc0400885097427b091a2636`, `v1.0.131`; `D:\Kyouka-Asset-Explorer-Beta` left untouched)  
**Status:** Core implementation complete; stopped before tests, isolated real-sample checks, docs, and version bump for model switch.

## Changes

- `src/monobehaviour_extractors.py`
  - Added `LIPSYNCOTHERS_SCHEMA_VERSION = 1`, `MAX_LIPSYNCOTHERS_RECORDS`, `MAX_LIPSYNCOTHERS_TEXT_LENGTH`, `MAX_LIPSYNCOTHERS_TOTAL_TEXT_BYTES`, `MAX_LIPSYNCOTHERS_FACE_ITEMS`, `_LIPSYNCOTHERS_PROFILES` (`_CONSTTEXT_PROFILES`), and frozen `LipSyncOthersExtractionResult`.
  - Implemented pure `extract_lipsyncothers_records(tree, ...)` preserving serialized order, verbatim `lines` (literal `\n`, CR/LF, empty strings, duplicates, disabled records), and observed sibling types (`voice_id`, `time`, `is_enable` preserving `int`/`bool`, bounded `face` entries with finite `Time` and bounded `Skin`).
  - Implemented `_is_lipsyncothers_enabled()` (`enable_convert and convert_text`), `_build_lipsyncothers_payload()` (Schema v1 `<m_Name>.lipsync.json` with string `path_id` and `veto_cleanup()` on invalid shape, truncation, or malformed rows), and dispatcher wiring in `extract_monobehaviour_structures()` using exact `Elements.LipSyncOthersData` script identity and existing atomic `_write_json_atomic` + `note_output()` flow.
  - Extended `_split_compound_ext()` with `".lipsync.json"` and exported new symbols in `__all__`.
- `src/derivative_layout.py`
  - Extended `_split_derivative_name()` with `".consttext.json"`, `".uitext.json"`, and `".lipsync.json"`.
- `src/unity_text_export.py`
  - Imported `extract_lipsyncothers_records`, added `"lipsyncothers": 0` to `category_counts` in `_base_failed_report()` and `export_unity_bundle_texts()`, and added a structured `Elements.LipSyncOthersData` branch emitting `source_table="unity_lipsyncothers"`, `category_key="lipsyncothers"`, `full_field_path="recordList[i].lines"`, verbatim `source_text`, and `voice_id`/`time`/`is_enable`/`face` in `context`.
- `src/cli.py`
  - Added ASCII/`cp1252`-safe preset `Bond Dialogue (lipsync_love_)` (`^lipsyncothers2_assetmanifest$`, `^lipsyncothers_lipsync_love_\d+\.unity3d$`, `cdn: "a/"`) immediately after `UI & System Text (consttext)` (15 presets total).
- `src/cdn_explorer_tree.py`
  - Added `lipsyncothers` group to `_ASSET_PREFIX_GROUPS` (`a/lipsyncothers_*`).
- `src/gui.py`, `src/ui/download_right_panel.py`, `src/ui/quick_guide_dialog.py`
  - Updated `convert_text` tooltips to mention `.lipsync.json` and added the Quick Guide bullet for `` `Bond Dialogue (lipsync_love_)` `` (keeping backticks exclusively on the preset label).

## Verification Performed & What Is Unverified

- **Verified:** Single syntax check `py -3.12 -m py_compile` passed on all 8 modified files in `D:\Kyouka-Asset-Explorer-Beta-lipsync`.
- **Unverified (deferred to Testing & Chores pass):**
  - No unit or integration tests authored or executed yet.
  - No isolated real-sample run against cached `lipsync_love_1413`, `gacha`, or `home` bundles yet.
  - No source-project docs or version files updated yet.

## Test Focus

- `tests/test_monobehaviour_extractors.py`: pure `extract_lipsyncothers_records()` (verbatim `lines`, literal `\n` vs CR/LF, empty `""`, `is_enable` `int` `1`/`0` and `bool`, disabled + duplicate preservation, empty `recordList`, invalid shape, bounds/truncation, `face` bounds), `AssetBundle.extract_matching()` integration (script-identity gating, unrelated script in matching filename, stripped TypeTree `veto_cleanup()`, `enable_convert`/`convert_text`/profile/File Filter gating, `note_output()` vs `veto_cleanup()` parity, flatten/prefix/Skip/Overwrite/260-char `.lipsync.json` layout, cancellation/write error), and `BundleContentSummary.matches()` regression for `parsed_script_objects=1, text_assets=0` under `TEXT_ONLY`/`TEXT_AND_STORY`.
- `tests/test_unity_text_export.py`: structured `unity_lipsyncothers` rows, `category_counts["lipsyncothers"]`, `context` fields, `--include-non-japanese`, and zero-JP `unity_jp_coverage.json` / report dict.
- Preset, Quick Guide, Localization, and Explorer tests: update preset count (`14 -> 15`) and add assertions in `tests/test_preset_resolver.py`, `tests/test_preset_capabilities_and_ui.py`, `tests/test_quick_guide_dialog.py`, `tests/test_gui_localization.py`, and `tests/test_cdn_explorer_tree.py` (keep synthetic test strings ASCII / `\uXXXX`-escaped).
- Isolated real-sample verification: copy cached `lipsync_love_1413`, one `gacha`, and one `home` bundle to a temp folder; verify raw SHA-256 unchanged, `.lipsync.json` output, `--export-unity-text` output, and manifest `10071810` preset preview counts (356 `love`, 1 for `1413`).

## Remaining Chores

- Author and run focused tests:
  `py -3.12 -m unittest tests.test_monobehaviour_extractors tests.test_unity_text_export tests.test_preset_resolver tests.test_preset_capabilities_and_ui tests.test_quick_guide_dialog tests.test_gui_localization tests.test_cdn_explorer_tree`
- Run full test suite (`py -3.12 -m unittest discover -s tests`) and compile check (`py -3.12 -m compileall -q src tests`).
- Run isolated real-sample verification (`love 1413` + `gacha` + `home`).
- Update `docs/ledger/UNITY_PIPELINE.md` (document `Elements.LipSyncOthersData` and `unity_lipsyncothers`).
- Bump version (`1.0.131 -> 1.0.132`, rechecked against live `main`) in `src/__init__.py`, `README.md`, and `LEDGER.md` when opening the PR.
