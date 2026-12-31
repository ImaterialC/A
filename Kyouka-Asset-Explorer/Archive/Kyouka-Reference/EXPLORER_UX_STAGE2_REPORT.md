# Explorer UX Overhaul — Stage 2 Delivery Report (`v1.0.114`)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)
- **Branch:** `feat/explorer-ux-stage2-1.0.114` (pushed to `origin`, not merged)
- **Base (`origin/main`):** `c3d0ddde7c7dcdd4f620337888e0ac30b02c2a47`
- **Branch HEAD SHA:** `a7c8a7be6f33039588fc8bda2b5486adc9459430` (`a7c8a7b`; initial Stage 2 commit `7fa49ac0` + polish commit `a7c8a7be`)
- **Target Version:** `1.0.114`
- **Plan Reference:** `EXPLORER_UX_STAGE2_PLAN.md` (`ff8087c6`) + Stage 2 implementation notes.
- **`git status --short`:** clean (only untracked `.agents/` workspace metadata).

## Changed Files (12 files: +965 / -250 vs `origin/main`)

- **Built-In Presets & CLI (`src/cli.py`):**
  - Replaced legacy 18-entry `PRESETS` with a 14-entry non-leaky, basename-anchored catalog (pinned `Master Data (CDB)` at `PRESETS[0]`, `All CDN Targets (* — clear filters)` at `PRESETS[-1]`; removed broken `hatsune`/`shiori`/`mypage` and Explorer-superseded `icon`/`unit`; tightened `storydata` (`^storydata_\d+\.unity3d$`), `storydata_still_` (`^storydata_still_`), `bg_bg_` (`^bg_bg_`), `se_` (`^se_`), `consttext`, `atlasngui`, `storydata_movie_`, `spine`, `vo_`, `bgm_`; split monolithic `movie2manifest` into `Union Burst Cut-Ins (m/ - cutin_*)`—noting per-character `3*/6*` `character_*` animations via Explorer's `UB / Char` chip in Windows `cp1252`-safe ASCII—and `Story Cutscene Videos (m/ - story_*)`).
  - Added `_compose_preset_extra_filter(base_filter, extra)` validating both `base_filter` and `extra` standalone and composing `^(?=.*?(?:{base}))(?=.*?(?:{extra}))` (final regex validated) so top-level `|`, `$`-anchored bases, and unanchored bases all compose cleanly and fail fast.
  - Updated `_preset_download_menu()` to use dynamic `f"[0-{len(PRESETS)}]"` bounds, valid manifest examples, Stage A CDB lock parity (skipping both `extra` and `except_filter` prompts and forcing `except_filter = ""` for `target_family == "cdb"`), and clean abort on invalid composed `extra` regex.
- **Filter Scope Hint & Task-First `F1` Quick Guide (`src/gui.py`):**
  - Fixed `describe_filter_scope(manifest_filter, cdn_path_filter="")` to parse `|`-separated manifest branches and respect `cdn_path_filter` (adding `cdn_path_display_var` write trace), preventing false `VIDEO MODE` on Explorer multi-manifest filters (`^(?:storydata2_assetmanifest|movie2manifest)$`) and `storydata_movie_`, reporting `MIXED / ALL CDN MODE` on cleared/`*` filters, and updating `AUDIO MODE` to `.acb/.awb`.
  - Rewrote `QUICK_GUIDE_SECTIONS` into 8 English-only Task-First sections leading with targeted Character/Event hunts in **Explorer** (Stage 1 What/Variant chips, `Alias Inspector`, `Edit Aliases...`, `Send to Download`), followed by **Delta Update**, **Master Data (CDB) & Master DB Search**, overhauled bulk Download presets (`ordinary built-in preset`, `^vo_.*1036`, ASCII `3*/6*`, reachability notes for pruned `storydata_spine_*`, `bg_still_unit_*`, and `room` / `room2_assetmanifest`), **Custom Filters, Saved Recipes & Glossary Search Aliases**, and **Other Workspaces, Settings & Shortcuts** (restoring Glossary ID Decoder).
  - Enforced strict 1:1 backtick coverage (`count == 1` each) across all 15 labels (`DELTA_PRESET` + 14 `PRESETS`).
- **Tests (`tests/test_preset_resolver.py`, `tests/test_preset_capabilities_and_ui.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_quick_guide_dialog.py`, `tests/test_gui_localization.py`):**
  - Replaced hardcoded preset indices and stale label lookups with dynamic capability/CDN lookups (including `test_real_tk_panels_switch_and_footer_constructs_cleanly_when_display_available` cycling all 6 capability kinds `DELTA -> CDB -> ASSET_BUNDLE -> SOUND -> MOVIE -> CUSTOM`).
  - Added structural filter-box discipline & `cp1252` checks, concrete matched filename assertions across all non-custom presets (including both 9-digit and 7-digit `storydata_still_*`), expanded `_compose_preset_extra_filter()` edge-case tests, CLI `_preset_download_menu()` dynamic bounds + CDB `extra`/`except_filter` lock + `a/` and `m/` narrowing happy-paths + invalid extra abort tests, `describe_filter_scope()` regression tests, non-destructive legacy `user_presets.json` coexistence tests, strict 1:1 Quick Guide backtick & Explorer/Glossary/reachability assertions, and CJK/kana localization guards.
- **Version & Owning Docs (`1.0.113` -> `1.0.114`):** `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md` (refreshed stale top baseline header to `1.0.113` / `c3d0ddde` / proposed `1.0.114`), `docs/ledger/DELTA_AND_GUI.md`.

## Verification Results

1. **Compile & Version Check:**
   - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> PASS (exit 0).
   - `python -c "import src, src.gui, src.cli; assert src.__version__ == '1.0.114'"` -> PASS (`VERSION OK: 1.0.114 PRESETS: 14`).
2. **Live Read-Only `manifests/10071800` Dry-Run (49 manifests):**
   - `13/13` non-custom `PRESETS` resolved cleanly with `0` leaks:
     - `Master Data (CDB)`: `3` files / `136.71 MiB` (`cdb`)
     - `Story Dialogue Scripts`: `9,541` files / `76.87 MiB` (`asset_bundle`)
     - `Movie Subtitles`: `477` files / `1.17 MiB` (`asset_bundle`)
     - `UI & System Text`: `1` file / `0.19 MiB` (`asset_bundle`)
     - `NGUI UI Texture Atlases`: `580` files / `138.40 MiB` (`asset_bundle`)
     - `Story & Bond CG Illustrations`: `3,232` files / `714.73 MiB` (`asset_bundle`; verified `2,904` 9-digit + `328` 7-digit `8000000`–`8000030` & `9000000`–`9000304` static CGs, `0` non-CG leakage)
     - `Visual Novel Backgrounds`: `5,638` files / `1,372.18 MiB` (`asset_bundle`)
     - `Spine2D Chibi Rigs`: `8,563` files / `856.36 MiB` (`asset_bundle`)
     - `Character Voice Audio`: `25,038` files / `30,934.89 MiB` (`sound`)
     - `Background Music / BGM`: `2,504` files / `4,083.61 MiB` (`sound`)
     - `Sound Effects / SE`: `3,345` files / `1,540.41 MiB` (`sound`)
     - `Union Burst Cut-Ins`: `375` files / `993.47 MiB` (`movie`)
     - `Story Cutscene Videos`: `1,057` files / `65,225.05 MiB` (`movie`)
3. **Polish Commit Verification (`a7c8a7b`):**
   - Focused suite (`test_preset_resolver`, `test_quick_guide_dialog`, `test_gui_settings_and_presets`, `test_preset_capabilities_and_ui`, `test_gui_localization`): **102 / 102 OK** (`2.808s`).
   - `python -m compileall -q src tests`: PASS (exit 0).
   - Invariants: `1.0.114`, `PRESETS[0]` CDB, `PRESETS[-1]` `__CUSTOM__`, 100% `cp1252` encodability across `PRESETS`, and `15/15` strict 1:1 Quick Guide preset backticks.
   - Full suite across 54/55 test files: **830 passed, 5 skipped, 0 failed** (`tests/test_story_sample_acceptance.py` has 1 unrelated local-fixture SHA-256 mismatch on staged `0000011.unity3d`, skipped in CI when external fixtures are absent).
