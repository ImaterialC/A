# Eris Android — Universal UI Wrapping, Container-Aware Sizing, Translation & Detail Parity Implementation Report

- **Date:** 2027-01-02 (WIB)
- **Branch:** `feat/universal-ui-wrap-sizing-detail-parity` (branched from `origin/main` @ `62e996441868258ea098aa10af11df9167be9d1c`)
- **Plan Reference:** [2027-01-02_Universal-UI-Wrap-Sizing-And-Detail-Parity-Plan.md](https://github.com/ImaterialC/A/blob/b9e17ed8527fa5c8ca9f38cd55ff50914451fa54/Eris/Plans/2027-01-02_Universal-UI-Wrap-Sizing-And-Detail-Parity-Plan.md) (`b9e17ed`)

## Summary of Implementation

All four universal PC-parity architectural rules from Rev 2 of the plan have been implemented with no TODOs or stubs:

1. **Rule 1 — Universal `isCorrectIllegalCharacters` / Japanese Kinsoku Bypass (`runtime/src/hooks/ui_hook.cpp`):**
   - Removed PR #40's single-path `"/Label_charaDetail"` `BioWrapScope`.
   - Added primary hook `Hook_TextUtil_CorrectIllegalCharacters` on `Elements.TextUtil.CorrectIllegalCharactersForUILabel(Elements.CustomUILabel, System.String)` (fail-open, span `>= 16`) passing through any `!utf::ContainsJapanese(...)` string untouched.
   - Added path-agnostic `KinsokuBypassScope` wrapping both `Hook_CustomUILabel_set_text` and `Hook_CustomUILabel_SetText` as an inlining safety net.
2. **Rule 2 — Container-Aware UI Sizing & Overflow Fit (`runtime/src/data/text_settings.{h,cpp}`, `runtime/src/hooks/ui_hook.cpp`, `runtime/src/il2cpp/il2cpp_api.{h,cpp}`):**
   - Added optional `il2cpp_class_get_type` and `il2cpp_type_get_object` exports in `il2cpp_api.{h,cpp}`.
   - Implemented pure unit-testable `ComputeInnerSpan` (`WidgetBox`, `InnerSpanResult`) in `text_settings.{h,cpp}` enforcing button/pill/bar background bounds (`bgH <= 96 && bgW <= 600`), vertical overlap filtering, full-span overlay skipping, `6px` obstacle gaps, dynamic sibling `UILabel` guards (`ResizeFreely`/tiny `w<=16`), pivot-aware growth, and bounded carved-span re-centering (`|offsetX| <= bgW * 0.25f`).
   - Updated `FitTranslatedLabel` to accept optional `containerWidth`/`containerOffsetX` (reusing existing `LayoutChange::Offset` + `RestoreLayout()` position restore) and tightened forced `spacingX = -1` to genuinely narrow containers (`effectiveWidth <= 96`).
   - Added `MeasureContainerSpan` (inspecting parent/sibling `UISprite` + all active sibling `UIWidget`s + 1-level child `UIWidget`s of sibling sub-containers + `TweenPosition`/`Animation`/`Animator` and anchor guards), post-`ProcessText` `ComputeResizeFreelyLimit` overflow guard for genuine frame/panel overflows on translated single-line `ResizeFreely(2)` labels, and `ViewMenuTop/`, `GUIGroup_Weak/`, `ChallengeInfo/` debug `[Layout]` trace buckets.
3. **Rule 3 — Header Hook, Short 2-Line UI Alias, & Boss Skill Parity (`runtime/src/hooks/ui_hook.cpp`, `compiler/eris_compiler/xunity_parser.py`, `compiler/eris_compiler/builders/master.py`, `runtime/src/data/translation_store.cpp`):**
   - Implemented `Hook_PartsHeader_SetTitleText` on `Elements.PartsHeaderBackButton.SetTitleText(System.String)` with per-instance `HeaderSnapshot` restoration on untranslated JP reuse, anchor-driven `TitleLabel` collapse (`mWidth = 0` + `""`, never mutating `TitleLabel_2nd.localPosition`), and `SlideRight` (`min_gx = -114.0`) right-edge caps (`maxTitleW <= 395`, `maxUnderLineW <= 430` / `<= 505`).
   - Updated `unescape_xunity` in `xunity_parser.py` for universal `%3D`/`%3d` unescaping and added low-priority short 2-line UI label fallback aliasing (`データ\n連携` → `データ連携=Data Link`).
   - Added `_lookup_boss_skill` in `master.py` for `skill_data.46` preserving `{disp_order=N}` and matching `【スキル{0}】` against `【スキル１..５】`/`1..5` while restoring `[Skill {0}]`.
   - Updated `translation_store.cpp` to strip `{disp_order=\d+}` when hashing `skill_data.46` into `monsterSkills_` and generalized `IsMonsterTranslation` to normalize `[Skill <digits>]` across all ASCII (`0..9` / multi-digit) and fullwidth (`０..９`) digits.
4. **Rule 4 — Unified Skill & Monster Details Parity (`runtime/src/hooks/monster_probe.cpp`, `runtime/src/hooks/skill_detail_hook.cpp`):**
   - Kept PR #40's `plateInfos` ownership (`ResolvePlates`/`InstalledPlates`), `kDefaultFontSize = 20`, and 2s `layoutDeadline`.
   - Replaced Monster `RowPlan::Prepare` exact hardcodes (`520x28`, `pivot==4`, `566x304`, `DetailPositionValid`) with reasonable bounds, dynamic viewport + `modules::skill::UsableWidth` / `FitWidth`, stale `_01.resizer.txt` `< 16px` guard, `layout.width - 8` wrap margin, and dynamic `plan.viewportHeight` trailing-pad check.
   - Hooked optional `colorStringToLineStringList(System.String)`, bumped capture buffers to `blocks[64]`/`lines[256]`, and added deferred `PendingReflow` 2s deadline fallback in `PanelTick()` for cold opens without an immediate sample label.
   - Unified `skill_detail_hook.cpp` `Plan::Prepare` to prefer native `origSize` (`8..48`) with `kDefaultFontSize = 20` fallback and stale `< 16px` resizer guard.

## Verification & Unverified Items

- **Verified:** `python -m py_compile compiler/eris_compiler/xunity_parser.py compiler/eris_compiler/builders/master.py` passed cleanly.
- **Unverified (deferred per Core Coding Defaults hard stop):**
  - C++ host compilation & unit tests (`cmake`/`ctest`)
  - Compiler `pytest` suite & fresh translation pack rebuild from current `PriconneRe-TL`
  - Android NDK builds (`arm64-v8a` + `x86_64`) & live Android 15 MuMu QA

## Handoff

[HANDOFF: READY FOR TESTING & CHORES]
- Changes:
  - `runtime/src/il2cpp/il2cpp_api.{h,cpp}`: optional `il2cpp_class_get_type` & `il2cpp_type_get_object` symbols
  - `runtime/src/data/text_settings.{h,cpp}`: `WidgetBox`, `InnerSpanResult`, `ComputeInnerSpan`, updated `FitTranslatedLabel`
  - `runtime/src/hooks/ui_hook.cpp`: `Hook_TextUtil_CorrectIllegalCharacters`, `KinsokuBypassScope`, `MeasureContainerSpan`, `ComputeResizeFreelyLimit`, `Hook_PartsHeader_SetTitleText`, extended `LayoutTrace`
  - `compiler/eris_compiler/xunity_parser.py`: universal `%3D` unescape in `unescape_xunity`, short 2-line `joined_ui_aliases` fallback
  - `compiler/eris_compiler/builders/master.py`: `_lookup_boss_skill` for `skill_data.46` (`{disp_order=N}` + `【スキル{0}】`)
  - `runtime/src/data/translation_store.cpp`: `StripDispOrderPrefix` in `LoadMasterJson` (`skill_data.46`) & generalized `[Skill <digits>]` matching in `IsMonsterTranslation`
  - `runtime/src/hooks/monster_probe.cpp`: dynamic `RowPlan::Prepare` (`UsableWidth`/`FitWidth`/`viewportHeight`), `width-8` wrap budget, `colorStringToLineStringList` hook, `blocks[64]`/`lines[256]`, deferred 2s `PendingReflow` in `PanelTick()`
  - `runtime/src/hooks/skill_detail_hook.cpp`: native `origSize` preference + stale `< 16px` resizer guard in `Plan::Prepare`
- Test Focus:
  - Host CTest unit tests for `ComputeInnerSpan` (ViewMenu buttons, Weakness pills, RankPlate multi-label collision, dynamic sibling label guard, `bgH>96`/`bgW>600` rejection, sub-container obstacles, `PartsFooter` full-span overlay ignore, `allowRecenter=false` symmetric fallback)
  - Host CTest for `TranslationStore` `{disp_order=N}` stripping & `[Skill 1..10]`/`[Skill １..９]` matching
  - Compiler pytest for universal `%3D` unescape, short 2-line UI key aliasing (precedence & prose exclusion), and `skill_data.46` `{disp_order=N}` + `【スキル{0}】` matching (including cross-slot `【スキル４】` → `[Skill {0}]`)
  - Android `arm64-v8a`/`x86_64` build + live QA: Maho/Nea bio & Caravan/Item dialogs kinsoku wrap; `ViewMenu` button sizing (`Settings`/`Performance`/`Data Link`) & `Menu` header (plus long English title HUD clearance and EN→JP→EN header reuse); `Weakness` pills; multi-label rows (`ViewUnitDetail`/`Shop`/`HuntDetail`); Stage 8 `Goblin Lancer` & `Mega Lapahn`/`Chimera`/EX Monster & Skill Details parity
- Remaining Chores:
  - Add unit tests listed in Section 5 of the plan (`test_monster_detail.cpp`, `test_translation_store.cpp`, `test_xunity_ui_and_credits.py`, `test_packager_and_validate.py`)
  - Run host `ctest`, `pytest compiler/tests`, Android `arm64-v8a` + `x86_64` builds, rebuild pack from current `PriconneRe-TL`, run live Android 15 QA, and commit/open PR on `ImaterialC/Eris`
