# Wave 3A (`1.0.105`) Completion Report — Issue `#152`

- **Repository:** `D:\Kyouka-Asset-Explorer-Beta`
- **Branch:** `feat/wave3a-delta-settings-guide-presets-1.0.105` (branched from `main` at `0ca904c31232aab936f798af8aef48acab2d0250`)
- **Pushed Commit SHA:** `d253c58bc81f4045a67eec4b79dc6d7752dda2a6` (pushed to `origin/feat/wave3a-delta-settings-guide-presets-1.0.105`; **not merged**, ready for Draft PR / cross-AI review)
- **Version:** `1.0.105` (updated in `src/__init__.py`, `README.md`, `LEDGER.md`)

---

## `git diff --stat`

```text
 IMPLEMENTATION_STATUS.md                 |   6 +-
 LEDGER.md                                |   2 +-
 README.md                                |   2 +-
 docs/ledger/DELTA_AND_GUI.md             |  12 +-
 src/__init__.py                          |   2 +-
 src/cli.py                               |  55 ++
 src/dataminer.py                         | 136 ++++-
 src/gui.py                               | 980 ++++++++++++++++++++++++-------
 src/preset_capabilities.py               |   9 +-
 src/ui/download_right_panel.py           | 166 +++---
 tests/test_gui_localization.py           |  22 +
 tests/test_gui_settings_and_presets.py   |  77 ++-
 tests/test_preset_capabilities_and_ui.py | 536 ++++++++++++++++-
 tests/test_preset_store.py               |  25 +
 tests/test_quick_guide_dialog.py         | 123 +++-
 15 files changed, 1801 insertions(+), 352 deletions(-)
```

Untracked pre-existing local files (`user_aliases.json`, `user_aliases.json.lock`) were left untouched outside staging.

---

## Contract Checklist (`152-F1..F9`)

- **`152-F1` (Delta content filtering & pending-queue preservation):**
  - Updated `_PROFILE_BY_KIND[PresetCapabilityKind.DELTA]` in `src/preset_capabilities.py` (`show_bundle_content_filter=True`, `allowed_conversion_fields=ALL_CONVERSION_FIELDS`), while keeping `CDB` stripped of conversions and clearing layout options (`flatten_extracted_output`, `prefix_extracted_filenames`) and manual manifest/filter overrides on `DELTA`.
  - Updated `src/dataminer.py` (`DatamineSummary.satisfied_target_keys`, `DatamineSummary.excluded_target_keys`, `_target_identity_key`, `honor_skip_unindexed` in `download_cdn_assets()`, and `_run_pipeline()`) so content-filtered or scan-failed targets remain excluded rather than silently counted as satisfied.
  - Wired `_download_delta_selection()` in `src/gui.py` to resolve **only** actually satisfied targets (`satisfied_target_keys`), leaving bundles excluded by `content_filtered_bundles` / `unknown_content_skipped` pending in `.kyouka_delta_state.json`.
- **`152-F2` (Remove `Delta Update Scope` dropdown & preserve legacy `delta_scope` compatibility):**
  - Removed `delta_scope_combo` from `src/ui/download_right_panel.py` and added hidden-by-default muted `delta_legacy_scope_label` (`grid_remove()`).
  - Kept non-destructive round-trip preservation of `delta_scope` (`all`/`event`/`unit`) in `src/preset_store.py` and wired `_delta_scope_code()`, `_delta_scope_display()`, `_set_legacy_delta_scope_badge()`, `_on_preset_selected()`, `_apply_saved_preset()`, and `_start_delta_update()` in `src/gui.py` so legacy saved Delta recipes still honor their saved `delta_scope` while displaying the badge without mutating `user_presets.json`.
- **`152-F3` (Shared Filter by Bundle Content & Download Options + authoritative refresh on changed targets):**
  - Moved `content_box` and `run_box` in `src/ui/download_right_panel.py` so both `DELTA` and `STANDARD` share them (`DELTA` hides flat/prefix layout controls; `CDB` hides conversions and bundle content filter).
  - Updated `_download_delta_selection()` in `src/gui.py` to forward user `asset_content_profile`, `skip_unindexed_content_bundles`, `enable_convert`, individual conversion flags (gating `convert_audio`/`convert_video` on `Include A/V`), and `settings.mode`, while forcing `REDOWNLOAD` for targets with `reason == "changed"` regardless of `Existing File Mode`.
  - Updated `Include A/V (.awb / .usm)` and `Run Delta Update` tooltips accurately.
- **`152-F4` (Settings: `Audio Codec` / `Video Codec` dynamic labels, hints & `Auto-Detect`):**
  - Renamed Settings labels to `Audio Codec:` and `Video Codec:` in `src/gui.py`, updating dynamically to `Audio Codec (vgmstream-cli):` / `Video Codec (UsmToolkit):` when resolved, with muted effective status hints (`Auto-detected: <path>`, `Custom override: <path>`, or `Not detected`) without mutating or saving settings on tab open.
  - Added `_auto_detect_codecs()` bound to the `Auto-Detect` button probing `resolve_vgmstream_path()` and `resolve_usmtoolkit_path()`, populating blank entries without overwriting valid manual overrides and handling missing tools cleanly.
- **`152-F5` (Explicit per-widget tooltips on Settings tab):**
  - Added `_explicit_widget_tooltips` and `_register_widget_tooltip()` in `src/gui.py`, checked first in `_tooltip_widget_text()` and bound to both companion labels and paired Settings controls so tooltips remain specific and survive dynamic label renames.
- **`152-F6` (`Help -> Quick Guide` scroll fix & clean teardown):**
  - Updated `_show_help()` in `src/gui.py` with inner frame `<Configure>` + idle `scrollregion` synchronization and a dialog-scoped bindtag (`kyouka_quick_guide_<id>`) handling `<MouseWheel>`, `<Button-4>`, and `<Button-5>` across the dialog canvas and descendants, unbound cleanly on `<Destroy>` without `bind_all`.
- **`152-F7` (1:1 Preset-First Quick Guide ↔ `PRESETS` + `DELTA_PRESET` alignment):**
  - Rewrote `QUICK_GUIDE_SECTIONS` in `src/gui.py` around Preset-First workflows from the **Download** tab, referencing all 19 labels in `PRESETS` plus `DELTA_PRESET["label"]` verbatim in backticks, enforced by `test_quick_guide_preset_references_match_presets_and_delta_exactly`.
- **`152-F8` (5 Probe-3-verified built-in presets in `PRESETS`):**
  - Added to `src/cli.py` (preserving existing indices `0..11`, placed before `All CDN Targets (* — clear filters)`):
    1. `UI & System Text (consttext)` (`consttext2_assetmanifest`, `consttext_consttext`)
    2. `NGUI UI Texture Atlases (atlasngui)` (`atlasngui2_assetmanifest`, `atlasngui`)
    3. `Movie Subtitles (storydata_movie_)` (`storydata2_assetmanifest`, `storydata_movie_`)
    4. `Character Icons & Skill Icons (icon)` (`icon2_assetmanifest`, `icon`, large-target note)
    5. `Character Unit Sprites & Models (unit)` (`unit2_assetmanifest`, `unit`, large-target note)
- **`152-F9` (Strict scope, G-01..G-12 compliance, version bump, ledger & regression tests):**
  - Strictly scoped to Issue `#152` (no `#151` PR B, no `#149` Robo Ninon flip, no `#146` Stage 3 Explorer).
  - Updated `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md`, `LEDGER.md`, `README.md`, and `src/__init__.py` (`1.0.105`).

---

## Verification Results (Run on Committed HEAD `d253c58`)

1. **Bytecode compile + GUI/assets import check:**
   - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exited 0**
   - `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` -> **`GUI_IMPORT_OK` (exited 0)**
2. **Targeted Issue `#152` test suites (6 modules):**
   - `python -m unittest tests.test_quick_guide_dialog tests.test_preset_capabilities_and_ui tests.test_preset_store tests.test_gui_localization tests.test_delta_update tests.test_gui_settings_and_presets -v`
   - Result: **Ran 117 tests in 3.970s — OK** (`failures=0`, `errors=0`, `skipped=0`)
3. **Full test suite discovery:**
   - `python -m unittest discover -s tests -v`
   - Result: **Ran 668 tests in 103.289s — FAILED (`failures=1`, `errors=0`, `skipped=5`)**
   - Failure detail (pre-existing external local sample hash mismatch, unrelated to Wave 3A):
     - `FAIL: test_nine_additional_story_prefix_samples_parse_without_modification (test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification) (sample='0000011.unity3d')`: `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73` != `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`
   - Skips (5, platform-gated):
     - `test_fifo_input_is_rejected_before_read_open` (Windows: FIFO unavailable)
     - `test_symlink_input_is_rejected` (Windows: symlink unavailable)
     - `test_local_video_conversion_uses_multiple_worker_processes` (POSIX stub skipped on Windows)
     - `test_cysp_input_symlink_cannot_escape_asset_directory` (Windows WinError 1314 symlink privilege)
     - `test_rejects_symlink_escape_when_platform_allows_symlinks` (Windows: directory symlinks unavailable)
