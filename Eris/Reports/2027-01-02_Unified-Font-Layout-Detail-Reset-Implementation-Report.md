# Eris Android — Unified Font, Layout, Detail & Arrow Reset Implementation Report

- **Date:** 2027-01-02 (WIB)
- **Target Repo:** `ImaterialC/Eris` (working tree on `fix/v330-action-font-detail` @ `ab40b2b`, merged on `origin/main` as `e4d2148`)
- **Plan Reference:** [2027-01-02_Unified-Font-Layout-Detail-Reset-Architecture-Plan.md](https://github.com/ImaterialC/A/blob/7edcc94e2c470fac460f51fdc0d0a9d52e7146e6/Eris/Plans/2027-01-02_Unified-Font-Layout-Detail-Reset-Architecture-Plan.md) (`7edcc94`)
- **Status:** Core implementation complete; ready for build, automated tests, composite font rebuild, and live Android 15 QA.

---

## Summary of Changes

1. **Kana/Kanji-only `utf::ContainsJapanese` (`runtime/src/core/utf.h`, `runtime/src/core/utf.cpp`)**
   - Removed CJK Symbols and Punctuation (`0x3000..0x303F`: `【】`, `『』`, `「」`, `・`, `　`) from `utf::ContainsJapanese` and added CJK Extension A (`0x3400..0x4DBF`).
   - Resolves all 10 runtime call sites uniformly (`skill_detail_hook.cpp:539/540/672`, `ui_hook.cpp:709/1268/1319/1367`, `translation_store.cpp:917`, `db_hook.cpp:285`, `mod_ui_regex.cpp:210/267`) so translated English text carrying `【CHAIN】` (e.g., `A Sky Full of Stars`) wraps through the exact same pipeline as `Frost Fang` and is never rejected or misclassified as untranslated Japanese.

2. **Unified Lock-Free Font + Layout Lifecycle (`runtime/src/hooks/ui_hook.cpp`)**
   - **Deleted `e4d2148`'s split-brain state machines & stray symbols:** removed `Watch`, `watches`, `rotation`, `SameWatch`, `Forget`, `Observe`, `SetterScope`, `PanelCursor`, `panels`, `ScanPanel`, `TickFonts`, `committedRows`, `panelWidgets`, `widgetType`, `labelType`, `frameCount`, and `#include <list>`.
   - **Single per-label table (`g_trackedLabels` + `g_storyLabelStates`):** extended `TrackedLabelInfo` with move-safe `SavedRef stockFont`, `SavedRef appliedFont`, `appliedFontGen`, and `isTranslated`.
   - **Lock-free outer-boundary `LayoutChange` flush (`FlushLabelOuter` + `ReassertPodLayoutLocked`):** all `UILabel.set_trueTypeFont`, `Transform.set_localPosition`, and `UILabel.MarkAsChanged` calls execute outside `g_trackedMutex` / `g_storyLabelsMutex` in the outermost `~LayoutChange()` after native `set_text`/`SetText` (`SetPreinFont`) returns, re-asserting pure POD layout fields immediately before `set_trueTypeFont` so font + layout commit atomically.
   - **`OnFill` / `UIPanel.LateUpdate` deferral & UV-rebuild guard:** added optional `Hook_UILabel_OnFill`, `Hook_UIWidget_UpdateGeometry`, and `Hook_UILabel_OnFontChanged` (using metadata-resolved `UIWidget.mChanged`) plus deduplicated `t_pendingFlush` drained outside `o_UIPanel_LateUpdate`, and a one-shot `SweepOnFontGenerationChange()` triggered only when `fonts::Generation()` changes.
   - **Non-destructive `Hook_UILabel_OnDisable` & scoped `ReleaseDetailRow`:** `OnDisable` only prunes dead entries (`!GetUnityCachedPtr`) and no longer calls `ReleaseDetailRow`; `ReleaseDetailRow` only restores/erases entries with `info.detail.has_value()`, executing layout/font restore outside locks.
   - **Fixed `IsDetailRow`:** narrowed to `/DetailLabel` leaf under `PartsUnitSkillDetailTextPlate/` or `PartsMonsterDetailTextPlate/`, unblocking `PartsUnitSkillDetailTextPlate/TitleLabel` (`◆説明` / `◆スキル効果` → `◆ Desc.` / `◆ Skill effect`).
   - **Self-healing `Hook_UILabel_ProcessText2` & extended `LayoutTrace`:** committed detail rows self-heal drifted layout/face in `ProcessText2` without entering general translation; added 4th `LayoutTrace` bucket for `PartsFooter/` and `BottomRightAnchor/`.
   - **Cold-open-safe `CommitDetailRow`:** removed `ActiveLabel(label)` as a rejection gate (and made `activeEnabled` optional in `CanPositionRows()`); unconditionally validates written face/layout/position, uses `get_printedSize()` when active or immediately processed, and defers (`mShouldBeProcessed = true`, `[Detail] inactive-defer` log) rather than triggering `RestoreNative()` if an inactive cold-open label defers `ProcessText`.

3. **Monster Details Diagnostics (`runtime/src/hooks/monster_probe.cpp`)**
   - Added bounded `TraceReflow(reason, count)` debug logging across every early return in `RowPlan::Prepare()` and `Reflow()` so Monster Details cannot fail silently.

4. **PC-Matched `►` (`U+25BA`) Arrow Calibration (`compiler/eris_compiler/builders/composite_font.py`)**
   - Updated `_calibrate_arrow_glyph` and `merge_composite_ttf` to prefer equilateral `▶` (`U+25B6`) from `sym_font` (falling back to `jp_font` `U+25B6`, then `sym_font` `U+25BA`) and calibrate to `target_h = 0.68 * cap_height`, `target_w = 0.95 * target_h` (`0.95:1`, matching PC Windows `Arial`/`MS Gothic`), optically centered at `0.48 * cap_height` with `lsb = max(50, round(space_adv * 0.30))`.

5. **Preserved Untouched:** `master.py`, `validator.py`, `translation_store.cpp` (`skill_action.19` / `labyrinth_skill_action_replace.19` isolation), `text_settings.cpp` (`FitTranslatedLabel` + `StripTransitionNodes`), and `font_manager.{h,cpp}`.

---

## Verification Status & Blockers
- **Verified:** `python -m py_compile compiler/eris_compiler/builders/composite_font.py` (`PY_SYNTAX_OK`).
- **Unverified (deferred per Stop-After-Coding handoff):** C++ compilation (host CTest & Android NDK ARM64 `.so` build — no C++ compiler was on default shell `PATH` during the single syntax check), `pytest compiler/tests`, `composite-v1` font bundle rebuild (`--fetch-font-donors`), and live Android 15 MuMu QA.
- **Note on unrelated workspace file:** Pre-existing `M docs/README.md` in `D:\Eris` was left untouched.

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: runtime/src/core/utf.{h,cpp} (ContainsJapanese Kana/Kanji-only); runtime/src/hooks/ui_hook.cpp (unified g_trackedLabels, lock-free outer LayoutChange/FlushLabelOuter/ReassertPodLayoutLocked, OnFill/UpdateGeometry/OnFontChanged guards, one-shot SweepOnFontGenerationChange, non-destructive OnDisable, detail-only ReleaseDetailRow, /DetailLabel IsDetailRow, self-healing ProcessText2, cold-open-safe CommitDetailRow, PartsFooter/BottomRightAnchor LayoutTrace); runtime/src/hooks/monster_probe.cpp (TraceReflow diagnostics in Prepare/Reflow); compiler/eris_compiler/builders/composite_font.py (PC-matched U+25BA calibration from U+25B6 at 0.68x cap-height / 0.95:1)
- Test Focus: Android NDK ARM64 build & host CTest (extend test_utf_and_text.cpp / test_skill_detail.cpp for 【CHAIN】 wrapping and ContainsJapanese); pytest (assert calibrated U+25BA 0.80<=w/h<=1.15 and 0.60<=h/cap<=0.78); composite-v1 bundle rebuild + validate-pack --verify-font-objects; live Android 15 cold-start QA verifying ◆ Desc. / ◆ Skill effect, Sheffy Frost Fang & Muimi unscrolled 17px/w=538/Nunito-Bold, A Sky Full of Stars (【CHAIN】) word-wrapping, Nea effect-hit=358 + 3s invincibility + 4-line introduce width, Characters/Shop/Weakness tabs unclipped, Monster Details Christmas Troublemaker Girl [SkillProbe] tag=Monster + balanced ► arrow, Footer/BottomRightAnchor Nunito-ExtraBold [Layout] trace, zero deadlocks/crashes
- Remaining Chores: Add unit tests for ContainsJapanese/【CHAIN】 and U+25BA proportions, compile ARM64 runtime + host CTest, run pytest, rebuild/stage composite-v1 font bundles, execute live Android 15 QA, commit/PR changes in ImaterialC/Eris
```
