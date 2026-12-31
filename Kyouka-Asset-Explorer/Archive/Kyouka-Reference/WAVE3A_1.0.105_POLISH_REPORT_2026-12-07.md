# Wave 3A (`1.0.105`) Final Polish Commit Report — PR `#156`

- **Repository:** `D:\Kyouka-Asset-Explorer-Beta`
- **Branch:** `feat/wave3a-delta-settings-guide-presets-1.0.105`
- **Previous HEAD:** `d253c58bc81f4045a67eec4b79dc6d7752dda2a6`
- **New Pushed HEAD:** `58dd24251f9c8557ed43c0ef2587732044bab24e` (pushed to `origin/feat/wave3a-delta-settings-guide-presets-1.0.105`; **not merged**, version kept at `1.0.105`)

---

## Commit Diff Summary (`git show --stat --oneline -n 1`)

```text
58dd242 fix(wave3a): address P1-1 indexing NameError and P2-1/P2-2 tempering feedback
 src/dataminer.py                         |  1 -
 src/gui.py                               | 46 ++++++++++++++++-
 tests/test_inventory_scan_integrity.py   | 88 +++++++++++++++++++++++++++++++-
 tests/test_preset_capabilities_and_ui.py | 19 ++++++-
 tests/test_quick_guide_dialog.py         | 15 +++++-
 5 files changed, 162 insertions(+), 7 deletions(-)
```

---

## Applied Fixes

1. **P1-1 (Merge-Gating) — Removed stray `NameError` in `src/dataminer.py::_index_asset_inventory_only()`:**
   - Removed the misplaced `scan_failed_keys.add(_item_key("asset_bundle", item))` line inside the `except Exception as exc:` block around `inventory.has_current_text_scan()`.
   - Added `test_metadata_only_index_handles_text_scan_check_error_without_name_error` in `tests/test_inventory_scan_integrity.py` mocking `AssetInventory.has_current_text_scan()` to raise `sqlite3.OperationalError("simulated db error")` and verifying no `NameError`, `summary.asset_inventory_failures == 1`, `[ASSET INVENTORY]` `"warn"` log emission, and continued indexing of remaining bundles (`summary.asset_inventory_indexed_bundles == 1`).

2. **P2-1 — Literal Headings & Preset-Reference Count Contract (`tests/test_quick_guide_dialog.py`):**
   - Replaced dynamic `EXPECTED_SECTION_HEADINGS` derivation with the explicit literal 8-tuple of section headings from `QUICK_GUIDE_SECTIONS`.
   - Strengthened `test_quick_guide_preset_references_match_presets_and_delta_exactly` to verify both exact set equality (19 unique labels) and exact `collections.Counter(referenced)` counts (`1` per label, except `"Movie Subtitles (storydata_movie_)"` at `2`).

3. **P2-2 — Unsaved Auto-Detect Provenance in Settings Codec Hints (`src/gui.py`, `tests/test_preset_capabilities_and_ui.py`):**
   - Added `self._auto_detected_codec_paths: dict[str, str]` initialized in `__init__` / `_build_tab_settings()`, cleared in `_sync_settings_to_widgets()` and `_save_settings_from_tab()`, and pruned in `_on_codec_entry_changed()` and `_refresh_codec_status_hints()` whenever the field diverges from the auto-detected path.
   - Updated `_auto_detect_codecs()` to record `"audio"` / `"video"` before populating blank fields, and `_resolve_codec_display()` to show `Auto-detected (unsaved): <path>` until edited or saved (switching back to `Custom override: <path>` afterward).
   - Extended `test_settings_codec_auto_detect_matrix_and_non_mutation` to verify `Auto-detected (unsaved):` on freshly auto-detected paths and `Custom override:` on manual edits and persisted overrides.

---

## Validation Results (Verified on Commit `58dd242`)

1. **Compile check:**
   - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exited 0**
2. **Targeted test suite (7 modules):**
   - `python -m unittest tests.test_quick_guide_dialog tests.test_preset_capabilities_and_ui tests.test_preset_store tests.test_gui_localization tests.test_delta_update tests.test_gui_settings_and_presets tests.test_inventory_scan_integrity -v`
   - Result: **Ran 120 tests in 4.894s — OK** (`failures=0`, `errors=0`, `skipped=0`)
3. **Full test suite discovery:**
   - `python -m unittest discover -s tests -v`
   - Result: **Ran 669 tests in 101.561s — FAILED (`failures=1`, `errors=0`, `skipped=5`)**
   - Failure detail (pre-existing external local sample hash mismatch, unrelated to this commit):
     - `FAIL: test_nine_additional_story_prefix_samples_parse_without_modification (test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification) (sample='0000011.unity3d')`: `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73` != `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`
   - Skips (5, Windows platform/privilege gated): FIFO, symlinks (3), POSIX subprocess stub (1).
