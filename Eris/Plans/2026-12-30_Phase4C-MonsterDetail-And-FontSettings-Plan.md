# Phase 4C — `mod_monster_detail` Layout, `►` Arrow Bullets, and Font Override / Font Resize Plan

- **Date:** 2026-12-30 (WIB)
- **Author:** Lead Web AI (locked to `ImaterialC/Eris` `main@e298c4925fff720453f77048a73430b7e0b66b42` after PR #28 + PR #29)
- **Verified Live Evidence:**
  - Tower of Luna `EX` Monster (`unit=260301`, `listMatch=1`, `blocks=1`, `rows=33`, `plateSizes=33`, `lastPitch=24`) & `779F` Shadow (`unit=604701`, `listMatch=1`, `blocks=4`, `rows=17`, `plateSizes=17`, `lastPitch=24`): `ImaterialC/A@33e7ced7` (`Eris/Reports/2026-12-30_Phase4C-W5-W2-Consolidated-QA/r3-eris.log`)
  - Stock `DetailLabel` metrics: `size=520x28`, `pt=20`, `spacing=0.00,3.00`, `ScrollView` `clip=566.0x304.0`, stock font `A=1 U25BA=1`.
  - PC Rev 4 contract (`ImaterialC/PriconneRe-TL`): `src/BepInEx/plugins/2026-12-24_PriconneBossDescFixup_Rev4_Investigation_And_Contract.md`, `Text/_01.resizer.txt`, `Text/_02.resizer.txt`, `Text/_01.font.txt`.
  - Existing Phase 4C design baseline: `ImaterialC/A@ede09cf8` (`Eris/Plans/2026-12-29_Phase4C-Monster-and-Shadow-Descriptions.md`).

---

## 1. Root Causes Confirmed (Why Monster Details Look Cramped & Why Fonts/Resizes Miss)

1. **22-Character Native Chopping (`noColorStringToLineStringList`):**
   - Priconne JP chops every Boss comment, Boss skill, and Shadow skill at 22 fullwidth-equivalent characters before passing the `List<string>` to `PartsMonsterDetailTextController.Initialize`.
   - For proportional Latin/English text inside a `566×304` `ScrollView` (`DetailLabel` width `520px`, `pt=20`), 22 characters only fill ~55% of the white text box, leaving ~40% wasted blank space on the right and splitting English words mid-word (`bea / ring`, `resemb / lance`, `skil / ls`, `d / amage`).
2. **Broken Provenance for Font Override & Font Resize (`ui_hook.cpp`):**
   - `db_hook.cpp` records the **unchopped** translated string in `TranslationStore::RecordTranslatedOutput(...)`.
   - When `noColorStringToLineStringList` chops that string into 22-char substrings, none of those fragments match `WasTranslatedOutput(...)`, so `EvaluateLabelText` treats `DetailLabel` as **untranslated** and skips `ApplyTextSettingsToLabel(...)` — meaning `text_settings.json` **font override AND font resize (`ChangeFontSize`) never apply** to Monster Detail rows.
   - Similarly, `_01.resizer.txt` and `_02.resizer.txt` in `PriconneRe-TL` both target `.../PartsDialogMonsterDetail/GUIPanel_DialogCommonSmall/GUIGroup_DialogContents/ScrollContent/ScrollView/WrapContent/PartsMonsterDetailTextPlate/TextPlate/DetailLabel=ChangeFontSize(20)` (plus an older `DialogCommonMiddle/.../DetailLabel=ChangeFontSize(14)` rule).
3. **Android Custom Font Bundle Status (`assets.py` + `font_manager.cpp`):**
   - `compiler/eris_compiler/builders/assets.py` currently requires `targets == {13}` (Android) in `_inspect_font_objects`, whereas `PriconneRe-TL/src/BepInEx/Translation/en/Font/` ships PC Windows (`target 19`) bundles (`font_base.unity3d`, `font_nunitoextrabold.unity3d`, legacy Unity 2018 `font_nunitobold.unity3d`). As a result, Android packs currently ship `0` fonts and omit all `font` entries from `text_settings.json`.
   - Furthermore, the Nunito font bundles lack `►` (`U+25BA`) in their cmap, whereas the stock JP font has `A=1 U25BA=1` (verified on MuMu `#0`).

---

## 2. Locked Goals for This Delivery (`mod_monster_detail` + Font Override / Resize)

### A. `mod_monster_detail` Runtime Module & Wider, Cleanly Wrapped Layout (`runtime/`)
1. **Dedicated Module & Config (`modules.mod_monster_detail`):**
   - Register `mod_monster_detail` in `runtime/src/modules/registry.{h,cpp}` alongside `mod_story_instant_auto` with its own isolated config block in `config.json` (and matching Kotlin `RuntimeConfigStore.kt` + settings card in `patcher/app`):
     - `enabled` (default `true` — zero-config out of the box, independently toggleable/resettable to revert cleanly to stock JP behavior).
     - `shadow_bullet_symbol` (default `"►"`, U+25BA; trimmed, rejects blank/control/markup/multiline; invalid manual values fall back to `"►"` in memory without corrupting saved config).
     - `font_size` (optional override or default respecting `text_settings.json` / user tuning, e.g., `0` = follow `text_settings.json` / prefab default `20`, or clamped `14..26` so users/pack authors can adjust readability cleanly).
2. **Wider Usable Text Width & Word-Boundary Wrapping (Fixing "Sempit" + Mid-Word Breaks):**
   - Promote the verified probe scopes (`createDetailStringList`, `createShadowSkillDescription`, `noColorStringToLineStringList`, `PartsMonsterDetailTextController.Initialize`, `PartsMonsterDetailTextPlate.SetText`) into production `mod_monster_detail` hooks (keeping the temporary opt-in `monster_detail.trace` diagnostic safe/clean or retiring duplicate detours).
   - Capture the **uncut** translated blocks before native 22-char chopping (preserving JP-only/untranslated blocks untouched so JP comments keep native wrapping cleanly!).
   - Expand usable row width from the cramped 22-char native output to **full scroll-viewport width** (e.g., widening `DetailLabel` width safely within the `566px` `UIPanel.mClipRange` — target ~`536–544px` inside `566px`, leaving clean margin for the right scrollbar without clipping — and computing word-wrapped lines against the **actual live font & effective `fontSize`** rather than a hardcoded 22-char cap!).
   - Preserve explicit `\n` paragraph/section breaks, ASCII headings (`[Skill 1]`, `[All Phases]`), and word boundaries (no mid-word splits like `bea/ring` or `skil/ls`; hyphen/space break with safe long-token fallback).
   - Ensure `DetailLabel` uses clean non-shrinking wrapping/overflow (no forced `ShrinkContent` squishing when line fits width), consistent row pitch matching the effective font size + `spacingY`, and valid `plateSizeList` / scroll bounds so the last line scrolls cleanly into view with zero overlap or cutoff.
3. **`►` Arrow Bullets (Consistent Convention):**
   - For dynamic Shadow skills (where Priconne JP prepends `・` `U+30FB` inside `createShadowSkillDescription`), strip the game-synthesized `・` and render the configured `shadow_bullet_symbol` (default **`►`**) cleanly with hanging indent alignment so wrapped continuation lines align neatly under the text, not under the arrow.
   - For authored Boss descriptions that already contain `►` (or `・` on translated EN text if any), preserve authored `►` cleanly without double-bulleting.
   - **Glyph safety for `►`:** Verify `Font.HasCharacter(0x25BA)` on the active `DetailLabel` font before drawing `►`. If a custom override font (like Nunito) lacks `►`, keep/fallback to the verified stock JP font for the marker (or fallback glyph) so `►` is ALWAYS visibly rendered as an arrow and never a missing tofu box `□`.

### B. Font Override & Font Resize End-to-End Audit & Fix (`runtime/` + `compiler/` + `patcher/app`)
1. **Fix Provenance & `text_settings.json` Application in `ui_hook.cpp`:**
   - Ensure every wrapped row emitted by `mod_monster_detail` is recorded/recognized as translated provenance so `ApplyTextSettingsToLabel` properly applies `text_settings.json` **font override** AND **font resize** (`font_size`, `font_size_scale`, `font_size_delta`, `spacing_y`, `width`) to Monster Detail labels (and never overrides `mod_monster_detail`'s owned width/overflow destructively).
   - Audit `ApplyTextSettingsToLabel` and `ApplyFontToLabel` in `runtime/src/hooks/ui_hook.cpp` + `runtime/src/unity/font_manager.cpp` for any case where `text_settings.json` font override or `ChangeFontSize` fails to stick (e.g., `CustomUILabel` resetting `mFontSize` / `mTrueTypeFont` during `ProcessText`, case-insensitive font filename/stem resolution in `FontManager::GetFont`, or `mShouldBeProcessed` / `MarkAsChanged`).
2. **Audit Compiler Font Override & Resizer Pipeline (`compiler/`):**
   - Inspect `PriconneRe-TL`'s actual `Font/*.unity3d`, `_01.font.txt`, `_01.resizer.txt`, and `_02.resizer.txt` handling in `compiler/eris_compiler/builders/assets.py`, `builders/ui_and_const.py`, and `xunity_parser.py`:
     - Check whether `PriconneRe-TL`'s Unity 6000 font bundles (`font_base.unity3d`, `font_nunitoextrabold.unity3d`) fail `_inspect_font_objects` solely due to `target_platform == 19` (Windows) vs `13` (Android) and whether Unity 6000 Android can safely load TTF-based `Font` assets or if an Android target-13 font bundle / safe retargeting is needed (do NOT ship anything that risks native crashes on Android — report exact findings clearly if an Android target-13 font bundle asset is required).
     - Verify `_01.resizer.txt` / `_02.resizer.txt` `ChangeFontSize(...)` rules (including both `DialogCommonBig/.../TextPlate/DetailLabel` and general UI paths) compile cleanly into `text_settings.json` without being silently dropped or clobbered by `global` defaults.

### C. Patcher Settings UI (`patcher/app`)
- Add a clean **Monster Details** section in `RuntimeConfigStore.kt` & Settings UI (`HomeScreen` / `AdvancedScreen`) matching `Story` module UX:
  - Toggle `Enable improved Monster Details` (`modules.mod_monster_detail.enabled`, default `true`)
  - Single-line `Shadow bullet symbol` input (default `►`) with validation, reset-this-module-only, and save/undo consistency.

---

## 3. Verification Gates (1 Consolidated Chores Run After Coding)

1. **Host & CI Tests:**
   - C++ host unit tests (`test_monster_detail` / `test_story_modules` / `test_config_and_manifest`) covering word-wrapping width calculations, `\n` preservation, `►` stripping/hanging indent, `mod_monster_detail` config validation/fallback, and `text_settings` font/resize precedence.
   - Python compiler pytest (`compiler/tests`) verifying `.font.txt` & `.resizer.txt` emission and `UnityPy<1.26.0`.
   - `Runtime CI`, `Pack CI` (also refreshing `pack-en-latest` cleanly after PR #29!), and signed `Patcher CI`.
2. **Live MuMu `#0` Visual QA (`Quests → エクストラ → Tower of Luna`):**
   - **`EX` Monster (`Kyaru (Princess)'s Shadow` Lv.999):** Text spans the full usable white box cleanly (no narrow 22-char column, zero mid-word breaks, readable size, smooth scroll to bottom).
   - **`779F` Shadow (`Jun's Shadow` Lv.331):** Every skill starts with visible `►` arrow (no tofu `□`, no leftover `・`), hanging indent aligned, full box width used, zero mid-word splits.
   - **Font Override & Font Resize Check:** Verify `text_settings.json` font resize & font override rules actually take effect on live `DetailLabel` (and general UI labels) with zero crashes and clean fallback when `mod_monster_detail.enabled = false`.
