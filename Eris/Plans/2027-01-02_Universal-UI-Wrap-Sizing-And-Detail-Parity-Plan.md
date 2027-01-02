# Eris Android — Universal UI Wrapping, Container-Aware Sizing, Translation & Detail Parity Plan

- **Date:** 2027-01-02 (WIB)
- **Target Repo & Commits:**
  - `ImaterialC/Eris` `main` @ `2ef589540226d42d5fe76572af681cbc6230ea86`
  - PR #40 `fix/v330-detail-parity` @ `5d9cf649939bd359939aca2e2bd0c98a1d6cd09d` (merged on remote; audited in full below)
- **Forensic Sources Verified Directly:**
  - Real live v330 Unity prefabs (`UnityPy` against `LocalLow/Cygames/PrincessConnectReDive/a/*`): `bdl_viewmenutop.unity3d`, `bdl_partsheader.unity3d`, `bdl_partsdialoghuntdetail.unity3d`, `bdl_partsdomequestdetail.unity3d`, `bdl_partspartyeditmissionstar.unity3d`, `bdl_partshatsunebossquestdetail.unity3d`, `bdl_partsdialogmonsterdetail.unity3d`, `bdl_partsmonsterdetailtextplate.unity3d`, `bdl_partsdialogunitskilldetail.unity3d`, `bdl_partsunitskilldetailtextplate.unity3d`, `bdl_viewunitdetail.unity3d`, `hunt_hunt.unity3d`, plus a 947-bundle scan of all `bdl_view*` and `bdl_partsdialog*` prefabs.
  - Installed PC IL2CPP binaries: `C:\[Gacha]\priconner\BepInEx\interop\Assembly-CSharp.dll`, `XUnity.AutoTranslator.Plugin.Core.dll` (Kevga Priconne fork), `PriconneTLFixup.dll` (`1.7.0`), `PriconneSkillTLFixup.dll`, and `d:\XUAT-for-Priconne\src\PriconneBossDescFixup\`.
  - Corpus & history: `C:\[Gacha]\PriconneRe-TL` (`Menu.txt`, `Opening Screen menu.txt`, `BattleStadium.txt`, `ChallengeQuest.txt`, `_01.resizer.txt`, `_02.resizer.txt`, `0_MasterDB/Enemies.txt`, commits `f3656423` & `bfb5cfa99`).

---

## Executive Summary & Blunt Architectural Critique

Every visual defect left in Eris Android after PR #39/#40 comes from **four concrete architectural gaps** — not missing per-screen exceptions. Adding more per-path hacks (like PR #40's `"/Label_charaDetail"` check or adding `text_settings.json` overrides for individual menu buttons) is a losing whack-a-mole game.

### Blunt Criticisms of Current State & PR #40 (`5d9cf649`)

1. **PR #40's `BioWrapScope` (`"/Label_charaDetail"` hardcode) fixed 1 out of 62+ broken labels.**
   A live scan of all 947 v330 `bdl_view*` + `bdl_partsdialog*` prefabs found **62 `CustomUILabel` instances** with `isCorrectIllegalCharacters == 1` (`PartsDialogCaravanDishInfo`, `PartsDialogCaravanDishOverrideConfirm`, `PartsDialogCaravanDishUseConfirm`, `PartsDialogCharaStoryReleaseCondition`, `PartsDialogCommonItem_ILLEGAL_CHARA_TEXT`, `PartsDialogCommonItem_ITEM_DETAIL_CORRECT_ILLEGAL/ItemDetail`, `PartsDialogBattleTL/PlateHeightCalcLabel`, character bios, notices, etc.). Worse, `BioWrapScope` only wrapped `Hook_CustomUILabel_set_text` — missing `Hook_CustomUILabel_SetText` (where IL2CPP can inline `set_text`) and any direct caller of `Elements.TextUtil.CorrectIllegalCharactersForUILabel`.
2. **Our assumption about PC `XUAT` UI resizing was partly wrong — and real v330 prefabs expose why `FitTranslatedLabel` fails on `ViewMenu` and `Weakness`.**
   - In the **actual installed PC `XUnity.AutoTranslator.Plugin.Core.dll`** (`TextTranslationInfo.ResizeUI`, IL `005..1D7`), Kevga's fork checks `UILabel.IsAssignableFrom(type)` and **does NOT force `ShrinkContent`, `spacingX = -1`, or `multiLine = true`** — it *only* applies explicit `.resizer.txt` rules!
   - Instead, PC relies on **`PriconneTLFixup.dll`** (`UnclampPatch`, `SettingsButtonPatch`, `TalentWeaknessPatch`, `TitleTextPatch`).
   - On `ViewMenuTop`, **`FitTranslatedLabel` didn't even touch `Settings` or `Performance`!** Those prefab labels are *already* `mOverflow = ShrinkContent (0)` at `26px`, but Cygames authored their `mWidth` to fit 2 JP kanji (`SystemSetting` `設定` = **`w=58`**, `Achievement` `実績` = **`w=60`**, `Help` = `w=84`, `Support` = `w=108`) inside an identical **`w=276` button sprite** with a `w=76` left icon (`~175px` of clean room — matching Cygames's own `SerialCode` `w=180` and `Profile` `w=162`!). PC patched `Settings` via `SettingsButtonPatch` (`lineWidth = 115`) and never saw `Performance` because `Achievement` is Android/iOS-only!
   - On `Weakness` badges (`PartsDialogMonsterDetail`, `PartsDialogHuntDetail`, `PartsHatsuneBossQuestDetail`, `PartsTdfQuestDetail`), the label is **`w=40..42, Clamp(1)`** inside a **`w=56..58`** pill sprite (`common_texticon_difficulty_normal`). Converting `Clamp -> ShrinkContent` without expanding `mWidth` to the pill's inner width (`~50..52px`) crushes `"Weakness"` 30% smaller than necessary.
3. **`メNew` is NOT a missing `Menu` translation — it is Cygames's 2-label drop-cap header splitter.**
   `Elements.PartsHeaderBackButton.SetTitleText("メニュー")` puts `"メ"` into `titleLabel` (skipped by 1-char guard) and `"ニュー"` into `titleLabel2nd`, which matches `BattleStadium.txt:15` (`ニュー=New`) → **`メNew`**! PC prevents this globally via `TitleTextPatch` on `PartsHeaderBackButton.SetTitleText`.
4. **Stage 8 `Goblin Lancer`'s untranslated `【スキル１】` / `【スキル２】` is a triple bug (2 compiler bugs + 1 stale pack gap), NOT a `monster_probe` hook failure.**
   - `xunity_parser.py` only unescapes `%3D` inside `<tag%3D...>`, breaking `{disp_order%3D1..5}` (and 22 lines across `0_MasterDB` like `ネフィ%3Dネラ`).
   - `master.mdb` stores boss skills in `skill_data.46` as `{disp_order=N}【スキル{0}】\n...`, while `PriconneRe-TL/0_MasterDB/Enemies.txt` has **zero** `{0}` entries (PC dumps text *after* `getBossSkillDescription` expands `{0} -> １..５` and strips `{disp_order=N}`). `[Activates at battle start]` only translated because it has neither `{disp_order=...}` nor `{0}`!
   - Additionally, `Enemies.txt`'s standalone `・前から敵１体に物理／魔法ダメージ` entry wasn't added until `bfb5cfa99` (`2027-01-02 13:49`), after the `2026.12.31` pack — and was numbered `【スキル４】`, which a `{0}`-normalizing compiler automatically matches for Goblin Lancer's `【スキル２】` too!
5. **PR #40's `plateInfos` ownership and 2s `layoutDeadline` are solid, but `monster_probe.cpp` still carries 5 brittle hardcodes that diverge from `skill_detail_hook.cpp`.**
   Hardcoded `w==520`, `h==28`, `pivot==4`, `clip==566x304`, synchronous-only `Reflow()` with no retry deadline, missing `colorStringToLineStringList`, tight `blocks[32]`/`lines[128]` caps, and `IsMonsterTranslation` rejecting `[Skill 5..9]` / `{disp_order=N}`.

---

## 1. Root-Cause Forensic Evidence Table

| Issue | Observed Symptom | Verified Root Cause (Real v330 Prefabs / IL2CPP / Corpus) | Universal Permanent Fix |
| --- | --- | --- | --- |
| **1. JP Kinsoku Pre-Wrap** | Maho/Nea bio wraps early at JP width; 61+ other dialog/dish/item labels affected | `CustomUILabel` has `isCorrectIllegalCharacters == 1` on **62** v330 view/dialog prefabs, calling `Elements.TextUtil.CorrectIllegalCharactersForUILabel(CustomUILabel, string)` which runs `UILabel.Wrap` with JP rules before font binding. PR #40 only bypassed `"/Label_charaDetail"` in `set_text`. | **Rule 1:** Hook `TextUtil.CorrectIllegalCharactersForUILabel` to pass through any `!utf::ContainsJapanese(str)` text unchanged + universal `KinsokuBypassScope` (no path filter) in `CustomUILabel.set_text` & `SetText`. |
| **2A. `ViewMenu` Button Sizes** | `Settings` small, `Performance` microscopic vs `Profile`/`Code Input` normal | All `ViewMenuTop/MiddleButtonGroup` buttons have identical `common_btn_l_sub_4` (`w=276, h=70`) + left icon (`w=76, x=-93..-95`, right edge `-55`, leaving `~175px` free), all `ov=Shrink(0), pt=26`, but JP-fitted label widths: `SystemSetting` `w=58`, `Achievement` `w=60`, `Help` `w=84`, `Support` `w=108` vs `Profile` `w=162`, `SerialCode` `w=180`. | **Rule 2.1:** Container-aware sibling/parent `UISprite` inner-width expansion (carving out overlapping icon siblings) on translated single-line `Shrink`/`Clamp` labels → widens `Settings`/`Performance`/`Help`/`Support` to `~175px` automatically. |
| **2B. `Weakness` Badges** | `"Weakness"` shrinks aggressively to ~8px | `GUIGroup_Weak/GUIGroup_Difficulty_Normal/Label` is `w=40..42, h=24, pt=17, ov=Clamp(1)` inside pill sprite `common_texticon_difficulty_normal` (`w=56..58, h=26`). `FitTranslatedLabel` converts `Clamp -> Shrink` inside `40px` without using the pill's `50..52px` inner width. | **Rule 2.1 + 2.2:** Container-aware expansion widens `mWidth` to `~50..52px` (pill inner width, zero icon overlap) before `ShrinkContent`, yielding ~30% larger text (~11–12px) universally across all Boss/Hunt/TDF/Monster weakness pills. |
| **2C. `Challenge Goal` Clipping** | `"Win with a party of 5 W..."` clips on right | `PartsDialogHuntDetail/.../Challenge1..3/Description` (`w=612, ov=ResizeFreely(2), pt=18`) & `PartsDomeQuestDetail` (`w=6, ov=ResizeFreely(2)`) inside `ChallengeInfo` (`common_iframe_bg`, `w=674`); `PartsPartyEditMissionStar` (`w=500, ov=ScalingWidth(4)` inside `w=550`); `ChallengeInfo/Title/Label` (`w=80, ov=Clamp(1)` inside `w=180`). `ResizeFreely` never wraps/shrinks past container bounds (and note: if `Monster Details` modal overlays `PartsDialogHuntDetail`, `DialogCommonMiddle` left edge at `gx≈-310` naturally occludes `Challenge1/Description` at `~210px` = `"Win with a party of 5 W"`). | **Rule 2.2:** Post-`ProcessText` container-overflow guard for translated single-line `ResizeFreely` labels whose `printedSize.x` exceeds their enclosing `UISprite` frame or clipped `UIPanel` width → clamp `mWidth` to available span and switch to `ShrinkContent(0)`. Add `ChallengeInfo`/`ViewMenuTop`/`GUIGroup_Weak` to debug `[Layout]` trace to confirm any runtime C# mutation. |
| **3A. `ViewMenu` `メNew`** | Top-left header reads `メNew` | `PartsHeaderBackButton.SetTitleText("メニュー")` splits into `titleLabel` = `"メ"` (1 char → untranslated) + `titleLabel2nd` = `"ニュー"` (`BattleStadium.txt:15: ニュー=New`). | **Rule 3.1:** Hook `PartsHeaderBackButton.SetTitleText(string)` to translate the complete string first, clear `titleLabel`, put the full English title in `titleLabel2nd`, and resize `underLine` to `printedSize.x + 20 + offset` (PC `TitleTextPatch` parity). |
| **3B. `ViewMenu` `データ連携`** | Button stays JP `データ連携` | `PriconneRe-TL` has **0** `データ連携=` entries; only `Opening Screen menu.txt:6` has `データ\n連携=Data\nLink`. `TranslateUIPath` only joins `\n` on incoming runtime text, not dictionary keys. | **Rule 3.2:** Compiler synthesizes fallback single-line aliases for short 2-line UI labels (`<=16` JP chars, no sentence punctuation: `データ\n連携=Data\nLink` → `データ連携=Data Link`). Explicit keys always take precedence. |
| **3C. `Goblin Lancer` `【スキル１】`/`【スキル２】`** | JP skill bullets next to EN `[Activates at battle start]` | (1) `xunity_parser.py` fails to unescape `%3D` outside `<tag%3D...>` (breaks `{disp_order%3D1..5}` & 22 `0_MasterDB` lines); (2) `skill_data.46` stores `{disp_order=N}【スキル{0}】\n...` while `Enemies.txt` has 0 `{0}` entries; (3) `Enemies.txt:6270` (`・前から敵１体に物理／魔法ダメージ`) was added `2027-01-02` (`bfb5cfa99`, after `2026.12.31` pack) under `【スキル４】`; (4) `translation_store.cpp` doesn't strip `{disp_order=N}` in `monsterSkills_` and only normalizes `[Skill 1..4]`. | **Rule 3.3:** (1) Unescape `%3D` universally in XUnity keys; (2) In `master.py` `skill_data.46`, strip/restore `{disp_order=N}` and match `【スキル{0}】` against `【スキル１..５】`, restoring `[Skill {0}]`; (3) In `translation_store.cpp`, strip `{disp_order=N}` when hashing `monsterSkills_` and match `[Skill 1..9]` / `[Skill １..９]`; (4) Rebuild pack from current `PriconneRe-TL`. |
| **4. Skill & Monster Detail Parity** | PR #40 fixes `plateInfos` & `20px`, but Monster still has brittle hardcodes | `monster_probe.cpp` hardcodes `w==520`, `h==28`, `pivot==4`, `clip==566x304`, sync-only `Reflow()` (no deadline), misses `colorStringToLineStringList`, caps `blocks[32]`/`lines[128]`, uses `width-4` vs Skill's `width-8`. | **Rule 4:** Unify Monster & Skill `RowPlan` geometry (`UsableWidth` / dynamic viewport), add 2s `layoutDeadline` fallback to Monster, hook `colorStringToLineStringList`, raise caps to `64`/`256`, unify `width-8` budget & native `origSize` (`20px`) default. |

---

## 2. User Review Required & Open Questions

> [!IMPORTANT]
> **Key Design Decisions for Approval:**
> 1. **Rule 2.1 (Container-Aware Width Expansion) scope & re-centering:** For centered (`mPivot == Center`) single-line `ShrinkContent`/`ClampContent` labels inside a wider button/badge `UISprite` (like `ViewMenuTop`'s `w=58..108` labels inside `w=276` buttons with a `w=76` left icon), expanding `mWidth` to the obstacle-carved inner span (`~175px`) and shifting `localPosition.x` to the inner span's center (`+38.5`) matches Cygames's own `SerialCode` (`w=180, x=40.0`) and keeps `origLocalPos` saved for clean `RestoreLayout()`. **Alternative:** Expand `mWidth` symmetrically around the existing `x` without moving `localPosition.x` (simpler, zero transform mutation, yields `w=146px` on `Settings`/`Performance` instead of `175px` — still enough for `"Settings"` and `"Performance"` at `24–26px`!). Please confirm whether you prefer **symmetric-only width expansion** (zero `localPosition` shift, ultra-safe) or **carved-span re-centering** (exact match to `SerialCode`/`Profile` alignment).
> 2. **Rule 3.3 (`Goblin Lancer` pack vs runtime fallback):** Fixing `xunity_parser.py` + `master.py` + `translation_store.cpp` and rebuilding the pack resolves 100% of `{disp_order=N}` + `【スキル{0}】` boss skills at the root with zero runtime overhead. Should we **also** add a runtime boss-skill block fallback in `monster_probe.cpp` (`addBossSkillDescription` → `ui_paths["*"]`) for stale packs, or keep `monster_probe.cpp` lean and rely on clean `master.json` pack builds? (Recommended: **Keep runtime lean** — compiler + `translation_store.cpp` + fresh pack solves the root cause cleanly without adding another fragile IL2CPP boss-skill hook.)
> 3. **Confirm `Challenge Goal` screenshot context:** Real v330 `PartsDialogHuntDetail` has `ChallengeInfo` `w=674` with `Challenge1..3/Description` `w=612, ov=ResizeFreely(2)` starting at `gx=-520` — wide enough for `"Win with a party of 5 Water attribute characters"` (`~420px`), whereas `DialogCommonMiddle` (`Monster Details`) opens at `gx≈-310` (`~210px` from `-520`, matching `"Win with a party of 5 W"`). If `"Win with a party of 5 W..."` clipped *without* a modal covering it, our Rule 2.2 `ResizeFreely` container-overflow guard + `[Layout]` trace for `ChallengeInfo` will catch and fix it on live QA; please note if that screenshot was on a different screen (e.g. Party Edit `PartsPartyEditMissionStar` `w=500, ov=ScalingWidth(4)` or `PartsDialogHuntDetail` solo).

---

## 3. Target Unified Architecture

```mermaid
flowchart TD
    subgraph Compiler["Eris Compiler (Pack Build)"]
        C1["xunity_parser.py\n- Universal %3D unescape\n- Short 2-line UI key aliasing\n  (データ\\n連携 -> データ連携)"]
        C2["master.py (skill_data.46)\n- Strip & preserve {disp_order=N}\n- Match 【スキル{0}】 vs 【スキル１..５】\n- Restore [Skill {0}] parity"]
    end

    subgraph Runtime["Eris Runtime (Universal Hooks)"]
        R1["Rule 1: Universal Kinsoku Bypass\n- Hook TextUtil.CorrectIllegalCharactersForUILabel\n  (pass through any !ContainsJapanese)\n- Path-agnostic KinsokuBypassScope on\n  CustomUILabel.set_text & SetText"]
        R2["Rule 2: Container-Aware Sizing & Fit\n- Measure parent/sibling UISprite inner box\n  minus overlapping icon siblings\n- Expand JP-starved Shrink/Clamp mWidth\n- ClampContent -> ShrinkContent (keep narrow -1 spX)\n- Post-ProcessText ResizeFreely overflow guard"]
        R3["Rule 3: Header & Store Parity\n- Hook PartsHeaderBackButton.SetTitleText\n  (full-string TL in titleLabel2nd + underLine fit)\n- Strip {disp_order=N} in monsterSkills_ hash\n- Match [Skill 1..9] / [Skill １..９]"]
        R4["Rule 4: Unified Skill & Monster Details\n- Shared UsableWidth + dynamic viewport\n- 2s layoutDeadline on BOTH Skill & Monster\n- Hook colorStringToLineStringList\n- Native origSize (20px) + width-8 budget\n- Caps 64 blocks / 256 lines"]
    end

    C1 --> R3
    C2 --> R3
    R3 --> R4
```

---

## 4. Proposed Changes

### Component 1 — Universal `isCorrectIllegalCharacters` / Kinsoku Bypass

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp`
1. **Remove PR #40's single-path `BioWrapScope`** (which hardcoded `"/Label_charaDetail"`).
2. **Add primary hook on `Elements.TextUtil.CorrectIllegalCharactersForUILabel(Elements.CustomUILabel, System.String) -> System.String`:**
   - Resolve via `api::Resolve(api::GetClass("Assembly-CSharp.dll", "Elements", "TextUtil"), "CorrectIllegalCharactersForUILabel", true, "System.String", {"Elements.CustomUILabel", "System.String"})` and install if span `>= 16` bytes (fail-open if inlined/missing).
   - Detour:
     ```cpp
     Il2CppString* Hook_TextUtil_CorrectIllegalCharacters(Il2CppObject* label, Il2CppString* str, const void* method) {
         if (str && str->length > 0 && !utf::ContainsJapanese(api::StringToUtf8(str))) {
             return str; // Never run JP kinsoku line-breaking on non-Japanese text.
         }
         return o_TextUtil_CorrectIllegalCharacters ? o_TextUtil_CorrectIllegalCharacters(label, str, method) : str;
     }
     ```
3. **Add path-agnostic `KinsokuBypassScope` in BOTH `Hook_CustomUILabel_set_text` AND `Hook_CustomUILabel_SetText`** (inlining safety net):
   - No path check whatsoever. Temporarily clears `CustomUILabel.isCorrectIllegalCharacters` (`false`) for the duration of the native call whenever:
     - In `Hook_CustomUILabel_set_text`: `value` is non-empty and `!utf::ContainsJapanese(api::StringToUtf8(value))`.
     - In `Hook_CustomUILabel_SetText`: `isTranslatedTemplate && !utf::ContainsJapanese(strUtf8)`.
   - Restores `isCorrectIllegalCharacters = true` on scope exit (verifying `cachedPtr` identity), so switching a recycled label back to untranslated Japanese restores native kinsoku cleanly.

---

### Component 2 — Container-Aware UI Sizing & Overflow Fit (PC Parity Without Per-Button Hacks)

#### [MODIFY] `runtime/src/data/text_settings.h` & `runtime/src/data/text_settings.cpp`
1. **Refine `FitTranslatedLabel`:**
   - Keep `ClampContent (1) -> ShrinkContent (0)` + `ellipsis = false` (preserving `ResizeFreely (2)`, `ResizeHeight (3)`, `ScalingWidth (4)`, `Story`, `Skill`, and `Monster` rows).
   - Accept optional `int containerWidth` (computed once per label identity by `ui_hook.cpp` from enclosing parent/sibling `UISprite` geometry):
     - If `containerWidth > width + 8` and `!s.hasWidth && !s.hasWidthScale` and `(overflow == 0 || overflow == 1)` and `height <= 44` and `maxLines <= 1`: set `s.hasWidth = true; s.width = containerWidth;`!
     - Note: This handles **both** `ShrinkContent (0)` labels (`ViewMenuTop` buttons `w=58..108 -> 146..175`) **and** `ClampContent (1)` labels (`Weakness` pills `w=40 -> 50..52`, `ChallengeInfo/Title/Label` `w=80 -> 160`) through ONE uniform formula!
   - **Tighten `spacingX = -1` condition:** Only force `spacingX = -1` when `effectiveWidth <= 96` (compact pills/tabs like `Weakness` `50px` or element tabs `28px`), instead of cramping normal 100–200px buttons with `-1` kerning.
2. **Add pure helper `ComputeInnerSpan` (unit-testable on host CTest):**
   - Given label `(x, y, w, h, pivot)`, enclosing background sprite `(bgX, bgY, bgW, bgH, bgPivot)`, and obstacle list `[(ox, oy, ow, oh, opiv), ...]`:
     - Computes inner box `[bgLeft + pad, bgRight - pad]` (`pad = clamp(round(bgW * 0.05), 3, 12)`).
     - Excludes obstacles whose vertical interval does not overlap `[labelBottom + 2, labelTop - 2]` (so corner badges like `new_icon` or `common_icon_lock` at `y=+17..+30` never shrink the button width!).
     - Carves out remaining left/right obstacles with a `6px` gap.
     - Returns `{expandedWidth, offsetX}` (or symmetric `{2 * min(labelX - availLeft, availRight - labelX), 0}` if symmetric-only mode is chosen in Open Question #1).

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp`
1. **Resolve optional NGUI/Transform inspection metadata once at `Install()`:**
   - `UISprite` class (`Assembly-CSharp.dll`, `""`, `"UISprite"`), `UIWidget.mPivot`, `UIWidget.leftAnchor`/`rightAnchor` (`target` field), `Transform.get_childCount`, `Transform.GetChild(int)`, `GameObject.GetComponent(Type)` (all fail-open: if any metadata is missing, `containerWidth` simply stays `0` and legacy behavior applies).
2. **Capture `containerWidth` (and optional `containerOffsetX`) lazily once on `LabelLayoutSnapshot` (outside locks, at `EvaluateLabelText` / `ProcessText2` entry when `!origLayout.valid`):**
   - Only for translated single-line `ShrinkContent (0)` or `ClampContent (1)` labels with `height <= 44`, `maxLines <= 1`, no horizontal anchors (`leftAnchor.target == null && rightAnchor.target == null`), and not Detail/Story.
   - Check immediate parent's `UISprite` AND direct sibling `UISprite`s (bounded to `<= 16` children, zero recursive search).
   - Feed `origLayout.containerWidth` into `FitTranslatedLabel(...)`.
3. **Add Post-`ProcessText` `ResizeFreely (2)` Container-Overflow Guard:**
   - After `o_UILabel_ProcessText2` on a translated single-line `ResizeFreely (2)` label (`origLayout.overflow == 2`, `origLayout.height <= 36`, `origLayout.maxLineCount <= 1`, no `\n`, no explicit `text_settings.json` `overflow`, not Detail/Story):
     - Read `mCalculatedSize.x` (already computed by `o_UILabel_ProcessText2` — zero extra layout call!).
     - Check enclosing horizontal limit from (a) nearest ancestor `UIPanel` with active clipping (`mClipping != 0`), or (b) enclosing ancestor `UISprite` within 3 hops (e.g. `ChallengeInfo` `common_iframe_bg` `w=674`).
     - If `mCalculatedSize.x > availableRightSpan`: set `mWidth = floor(availableRightSpan)` and `mOverflow = 0 (ShrinkContent)` and request `LayoutChange::Request(self)` so it fits cleanly inside the frame without clipping on the right! (Zero impact on `PartsCommonTab` or any `ResizeFreely` label that already fits!)
4. **Extend debug `LayoutTrace` buckets:**
   - Add debug trace buckets for `ViewMenuTop/`, `GUIGroup_Weak/`, and `ChallengeInfo/` so live QA logs verify exact `width`, `fontSize`, `mFinalFontSize`, `overflow`, and `containerWidth` on all three target classes.

---

### Component 3 — Universal Header Hook (`メNew`), Short Multiline UI Alias (`データ連携`), & Boss Skill Matching (`Goblin Lancer`)

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp` — Universal `PartsHeaderBackButton.SetTitleText`
- Resolve `Elements.PartsHeaderBackButton.SetTitleText(System.String)` and fields `titleLabel`, `titleLabel2nd`, `subTitleLabel`, `underLine`, `backButton`, `leftOffset`, `rightOffset` (all verified in `Assembly-CSharp.dll`).
- Detour `Hook_PartsHeaderBackButton_SetTitleText(self, rawTitle, method)`:
  1. If `!cfg.enable_ui_translation` or `rawTitle` is null/empty → forward to `o_SetTitleText`.
  2. Read `utf8 = StringToUtf8(rawTitle)`. Collapse `\n` to `' '` and collapse double spaces.
  3. Determine if already translated (`WasTranslatedOutput(utf8)` or `!utf::ContainsJapanese(utf8)`), else look up `TranslateUIPath("*", utf8, translated)` or `ui_regex` / `TranslateStoryFallback`.
  4. If translated (or non-JP):
     - Clear `titleLabel` to `""`, assign `fullTranslatedIl2CppStr` to `titleLabel2nd` (with `RecordTranslatedOutput`), hide `subTitleLabel`, position `titleLabel2nd` cleanly (left edge after `backButton` if present), run `ProcessText` / read `printedSize.x`, and set `underLine.mWidth = round(printedSize.x + 20 + offset)` (falling back to native `o_SetTitleText` if any optional field is unresolved).
     - Result: `"メニュー"` → `"Menu"` (single clean label, never `"メNew"`), and every other view header in Priconne gets clean single-label English rendering with accurate underline width.

#### [MODIFY] `compiler/eris_compiler/xunity_parser.py`
1. **Universal `%3D` unescaping (`unescape_xunity`):**
   - Replace `_RE_RICH_TAG_PCT3D`-only substitution with full `%3D`/`%3d` → `=` unescaping in `unescape_xunity`:
     ```python
     _RE_PCT3D = re.compile(r"%3[Dd]")
     def unescape_xunity(raw: str) -> str:
         s = raw.replace(r"\=", "=").replace(r'\"', '"')
         s = s.replace(r"\n", "\n").replace(r"\r", "\r").replace(r"\t", "\t")
         s = _RE_PCT3D.sub("=", s)
         return s
     ```
   - Fixes all 8 `{disp_order%3D...}` lines in `Enemies.txt` PLUS 14 other `0_MasterDB` lines (`ネフィ%3Dネラ`, `トキ×メキ%3DCAUTION!!`, etc.) in one line!
2. **Short 2-line UI label fallback aliasing (`_register_pair` / `build_ui_paths`):**
   - When registering a tier `< 5` UI key that contains `\n`, has no double-newline paragraph break, has `len(key_no_nl) <= 16`, contains no sentence-ending punctuation (`。！？`), and has no `{` placeholder mismatch:
     - Synthesize `joined_key = key.replace("\n", "")` → `joined_val = re.sub(r"\s+", " ", val.replace("\n", " ")).strip()` into a low-priority `joined_ui_aliases` map (only used if `joined_key` is NOT already in `ui_map`).
     - Automatically maps `データ\n連携=Data\nLink` → `データ連携=Data Link` (and any similar 2-line button label across the game) without touching explicit entries or prose paragraphs.

#### [MODIFY] `compiler/eris_compiler/builders/master.py`
- Add a clean boss-skill description lookup helper `_lookup_boss_skill(jp_text, corpus, regex_matcher)` invoked for `tbl_name == "skill_data" and str(col_str) == "46"`:
  1. Match optional leading `^(\{disp_order=\d+\})` (`disp_prefix`, `body`).
  2. First try normal `corpus.lookup(jp_text, ...)` and `corpus.lookup(body, ...)`:
     - If matched on `body` (no `{0}` in `body`, e.g. `{disp_order=1}【ユニオンバースト】\n...`), re-attach `disp_prefix` if not already present on `tr`.
  3. If `body` starts with `【スキル{0}】`:
     - Try substituting `{0}` with each of `("１", "２", "３", "４", "５", "1", "2", "3", "4", "5")` and calling `corpus.lookup(probe, primary_map=corpus.master_map, regex_matcher=regex_matcher)`.
     - On hit, replace leading `r"^\[Skill\s+[0-9０-９]+\]"` (or `r"^【スキル[0-9０-９]+】"`) in `tr` with `"[Skill {0}]"` and re-attach `disp_prefix` (`{disp_order=N}`).
     - Verify `_valid_translation(jp_text, result)` (which confirms exact `{0}` placeholder parity!).
  - **Result:** Every modern multi-skill boss (`Goblin Lancer`, `Sagittarius`, `Wild Griffon`, `Chimera`, Event Bosses, EX) matches `skill_data.46` cleanly, preserves `{disp_order=N}` ordering, and lets Cygames's `getBossSkillDescription` fill the exact skill slot number!

#### [MODIFY] `runtime/src/data/translation_store.cpp`
1. In `LoadMasterJson` (`tableName == "skill_data" && colIdx == 46`):
   - Strip optional leading `{disp_order=\d+}` before hashing `skill` and its `\n`-split lines into `monsterSkills_` (since `getBossSkillDescription` strips `{disp_order=N}` before passing lines to `noColorStringToLineStringList`).
2. In `IsMonsterTranslation`:
   - Generalize `[Skill <digit>]` → `[Skill {0}]` normalization from `1..4` to **all digits `1..9` and `１..９`** (and also support `[Skill 10]`+ via simple digit-run scan before `]`).

---

### Component 4 — Unified, Permanent Skill & Monster Details Parity (Hardening PR #40)

#### [MODIFY] `runtime/src/hooks/monster_probe.cpp`
1. **Keep PR #40's `ResolvePlates` / `InstalledPlates` (`plateInfos` ownership)** — verified working against v330 `PartsMonsterDetailTextController`.
2. **Replace hardcoded geometry in `RowPlan::Prepare` with `skill::UsableWidth` parity:**
   - Remove brittle exact checks `mWidth != 520`, `mHeight != 28`, `pivot != 4`, `!ui::DetailPositionValid(label)`, and `range.width != 566 || range.height != 304`.
   - Validate reasonable bounds (`origWidth >= 200 && origWidth <= 2048`, `origHeight >= 20 && origHeight <= 40`).
   - When `panel` is non-null: validate `range.width in [100, 4096]`, `range.height in [24, 4096]`, store `viewportHeight = static_cast<int>(range.height)`, and compute `usableW = skill::UsableWidth(range.x, range.width, softX, pv, posX, scaleX)` using `ComputePanelRelativeX` (falling back to `policy::Fit(range.width, ...)` if `ComputePanelRelativeX` fails).
   - When `panel` is null (cold open): use `viewportHeight = 304` and `policy::Fit(566, ...)` (preserving cold-open safety!).
   - Replace `out.count * 24 > 304` with `out.count * 24 > plan.viewportHeight`.
   - Use `layout.width - 8` wrap margin (matching `skill_detail_hook.cpp`) instead of `layout.width - 4`.
   - Ignore stale `_01.resizer.txt` `ChangeFontSize(14)` if a legacy `PartsMonsterDetailTextPlate/DetailLabel` path ever fires without `TextPlate/` (keep `20px` native unless explicit `>= 16`).
3. **Hook `colorStringToLineStringList(System.String)` alongside `noColorStringToLineStringList`:**
   - Resolve optionally (fail-open if absent) and route into the same block-capture buffer (`indent = false`), preventing `bad-block-span` or missed colored boss descriptions.
4. **Raise static capture buffers & add deferred `layoutDeadline` fallback:**
   - Bump `blocks` from `32` → `64` and `lines` from `128` → `256` (so long multi-skill EX/Abyss bosses never trip `truncated`).
   - If `trace.sampleLabel` is not yet captured synchronously inside `Initialize()`, record pending reflow state with a 2s `steady_clock` deadline (matching `skill_detail_hook.cpp`) and invoke `Reflow()` from `PanelTick()` once the first `SetText()` provides a live label.
5. **Emit `[SkillProbe] tag=Monster` unconditionally in debug mode** (keep PR #40's probe + `TraceReflow` diagnostics).

#### [MODIFY] `runtime/src/hooks/skill_detail_hook.cpp` & `runtime/src/modules/mod_skill_detail.h`
1. Keep PR #40's `kDefaultFontSize = 20` and 2s `layoutDeadline`.
2. Prefer native `origSize` when `origSize >= 8 && origSize <= 48` (which is `20` on v330 prefabs) and fall back to `kDefaultFontSize = 20` only when `origSize <= 0`, ensuring Skill Details and Monster Details share the exact same sizing contract.

---

## 5. Verification Plan

### Automated Tests (Host CTest + Compiler Pytest)
1. **Runtime host CTest (`cmake -S runtime -B build-test -DERIS_BUILD_TESTS=ON && cmake --build build-test && ctest --test-dir build-test --output-on-failure`):**
   - `test_monster_detail.cpp`:
     - Add unit tests for `ComputeInnerSpan` + `FitTranslatedLabel` with real v330 numbers:
       - `ViewMenuTop/SystemSetting` (`w=58, x=24.4`, bg `w=276, x=0`, icon `w=76, x=-93`) → expands cleanly to `~175px` (or `146px` symmetric), ignores top-corner `new_icon` (`y=+29.5`).
       - `ViewMenuTop/Achievement` (`w=60, x=23.7`, bg `w=276, x=0`, icon `w=68, x=-95`) → expands identically!
       - `Weakness` pill (`w=40, x=0`, bg `w=58, x=0`, no obstacles) → expands to `52px`, `overflow=0`, `spacingX=-1`.
       - `ChallengeInfo/Title/Label` (`w=80`, parent bg `w=180`) → expands to `160px`, no `-1` spacing cramp.
       - `PartsCommonTab` (`ov=2`) without overflow stays `ResizeFreely(2)` untouched.
   - `test_translation_store.cpp`:
     - Verify `LoadMasterJson` strips `{disp_order=2}` before indexing `skill_data.46` into `monsterSkills_`.
     - Verify `IsMonsterTranslation` matches `[Skill 1]` through `[Skill 9]` and `[Skill １]` through `[Skill ９]` against `[Skill {0}]` templates.
   - `test_skill_detail.cpp`:
     - Verify `kDefaultFontSize == 20`, `UsableWidth` across arbitrary viewports (e.g. `566x304`, `566x380`, `620x320`), and word wrapping at 20px.
2. **Compiler pytest (`pytest compiler/tests -v`):**
   - `test_xunity_ui_and_credits.py`:
     - Verify `unescape_xunity("{disp_order%3D2}【スキル１】")` → `"{disp_order=2}【スキル１】"` and `"ネフィ%3Dネラ"` → `"ネフィ=ネラ"`.
     - Verify short 2-line UI key `データ\n連携=Data\nLink` generates `データ連携=Data Link` in `ui_paths["*"]` without overriding explicit keys and without flattening long prose.
   - `test_packager_and_validate.py`:
     - Verify `build_master` translates `skill_data.46` `"{disp_order=2}【スキル{0}】\n・前から敵２体に魔法ダメージ\n・前から敵２体に火傷（必中）"` → `"{disp_order=2}[Skill {0}]\n► Deals magic damage..."` and `"{disp_order=3}【スキル{0}】\n・前から敵１体に物理／魔法ダメージ"` (from `Enemies.txt`'s `【スキル４】`) → `"{disp_order=3}[Skill {0}]\n► Deals physical/magic damage..."`!
3. **Android ABI link checks (`arm64-v8a` + `x86_64`)** and **pack rebuild** from current `PriconneRe-TL` (`bfb5cfa99`+).

### Manual / Live Android 15 QA (MuMu #0, Cold Start, Fresh Pack)
1. **Universal Kinsoku Bypass:**
   - `Chara Details` (Maho & Nea bios): full-width wrapping, no early JP-width line breaks.
   - Caravan Dish Info / Chara Story Release Condition / Item Detail dialogs (`isCorrectIllegalCharacters == 1`): clean full-width English wrapping.
2. **Uniform UI Sizing & Overflow:**
   - `ViewMenu`: `Settings`, `Performance`, `Help`, `Support`, `Friend`, `Profile`, `Code Input`, `4-koma Manga` all render at **uniform readable font size** (no tiny `Settings` or microscopic `Performance`).
   - `Weakness` badges (Boss Details, Hunt Detail, Monster Details): crisp, comfortably sized `"Weakness"` inside the pill with zero bleed onto element icons.
   - `Challenge Goal` (`PartsDialogHuntDetail` + `PartsPartyEditMissionStar`): full lines visible with zero right-edge clipping (`Win with a party of 5 Water attribute characters` completely legible); confirm `[Layout]` debug log.
   - Regression check: Home footer (`Nunito-ExtraBold`), Characters element tabs (`Fire/Water/Wind/Light/Dark`), Shop `Normal`/`Bonus` + `PartsCommonTab` (`ResizeFreely`) all remain intact.
3. **Menu & Monster Translations:**
   - `ViewMenu` top-left header reads **`Menu`** (no `メNew`) with balanced underline; **`Data Link`** button translated (no `データ連携`).
   - Stage 8 **`Goblin Lancer`** `Monster Details`: all sections (`[Special Effects]`, `[Union Burst]`, `[Skill 1]`, `[Skill 2]`, `[Activates at battle start]`) 100% English in proper order, emitting `[SkillProbe] tag=Monster` at `20px Nunito-Bold`.
4. **Skill & Monster Details Parity:**
   - Spot-check `Mega Lapahn`, `Goblin Lancer`, `Chimera`, Event Boss, EX, and Skill Details (`Nea`, `Sheffy`, `Muimi`, `Djeeta 【CHAIN】`): identical `20px Nunito-Bold` look, clean word-boundary wrapping, balanced `►` arrows, zero clipping or `reflow=` aborts.
