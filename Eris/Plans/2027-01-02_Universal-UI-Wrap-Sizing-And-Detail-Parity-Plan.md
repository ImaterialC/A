# Eris Android — Universal UI Wrapping, Container-Aware Sizing, Translation & Detail Parity Plan

- **Date:** 2027-01-02 (WIB)
- **Revision:** Rev 2 (post-review refinements incorporating 1,713-bundle `ComputeInnerSpan` collision/tween audit, `PartsHeader` NGUI anchor + `SlideRight` bounds verification, and confirmed `origin/main` `62e9964` baseline)
- **Target Repo & Baseline:**
  - `ImaterialC/Eris` `origin/main` @ `62e996441868258ea098aa10af11df9167be9d1c` (merge of PR #40 `fix/v330-detail-parity` `5d9cf649` onto `2ef58954`).
  - Implementation will fast-forward/branch cleanly off `origin/main` (`62e9964`) and replace PR #40's `/Label_charaDetail`-only `BioWrapScope`.
- **Forensic Sources Verified Directly:**
  - Real live v330 Unity prefabs (`UnityPy` against `LocalLow/Cygames/PrincessConnectReDive/a/*` + `manifest.db` table `t`):
    - **1,713-bundle full scan** of all `a/bdl_view%.unity3d` + `a/bdl_parts%.unity3d` prefabs (`3,127` single-line `Shrink`/`Clamp` candidates) for obstacle widgets, sibling sub-containers, pivots, anchors, and `TweenPosition`/`Animation`/`Animator` components.
    - **947-bundle scan** of `isCorrectIllegalCharacters == 1` across `bdl_view*` + `bdl_partsdialog*`.
    - Deep hierarchy & anchor audits of `bdl_viewmenutop.unity3d`, `bdl_partsheader.unity3d` (both `PartsBackButton` & `PartsTitleOnly` + all 4 `SlideRight` HUD variants), `bdl_partsdialoghuntdetail.unity3d`, `bdl_partsdomequestdetail.unity3d`, `bdl_partspartyeditmissionstar.unity3d`, `bdl_partshatsunebossquestdetail.unity3d`, `bdl_partsdialogmonsterdetail.unity3d`, `bdl_partsmonsterdetailtextplate.unity3d`, `bdl_partsdialogunitskilldetail.unity3d`, `bdl_partsunitskilldetailtextplate.unity3d`, `bdl_viewunitdetail.unity3d`, `hunt_hunt.unity3d`.
  - Installed PC IL2CPP binaries: `C:\[Gacha]\priconner\BepInEx\interop\Assembly-CSharp.dll`, `XUnity.AutoTranslator.Plugin.Core.dll` (Kevga Priconne fork), `PriconneTLFixup.dll` (`1.7.0`), `PriconneSkillTLFixup.dll`, and `d:\XUAT-for-Priconne\src\PriconneBossDescFixup\`.
  - Corpus & history: `C:\[Gacha]\PriconneRe-TL` (`Menu.txt`, `Opening Screen menu.txt`, `BattleStadium.txt`, `ChallengeQuest.txt`, `_01.resizer.txt`, `_02.resizer.txt`, `0_MasterDB/Enemies.txt`, commits `f3656423` & `bfb5cfa99`).

---

## Executive Summary & Blunt Architectural Critique

Every visual defect left in Eris Android after PR #39/#40 comes from **four concrete architectural gaps** — not missing per-screen exceptions. Adding more per-path hacks (like PR #40's `"/Label_charaDetail"` check or adding `text_settings.json` overrides for individual menu buttons) is a losing whack-a-mole game.

### Blunt Criticisms of Current State & PR #40 (`62e9964`)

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
| **2A. `ViewMenu` Button Sizes** | `Settings` small, `Performance` microscopic vs `Profile`/`Code Input` normal | All `ViewMenuTop/MiddleButtonGroup` buttons have identical `common_btn_l_sub_4` (`w=276, h=70`) + left icon (`w=76, x=-93..-95`, right edge `-55`, leaving `~175px` free), all `ov=Shrink(0), pt=26`, but JP-fitted label widths: `SystemSetting` `w=58`, `Achievement` `w=60`, `Help` `w=84`, `Support` `w=108` vs `Profile` `w=162`, `SerialCode` `w=180`. | **Rule 2.1:** Container-aware inner-width expansion on button/pill `UISprite`s (`bgH <= 96 && bgW <= 600`), carving out **all** vertically overlapping sibling `UIWidget`s (`UISprite`/`UILabel`/`UITexture`/plain `UIWidget`) + 1-level child `UIWidget`s of sibling sub-containers, with safe carved-span re-centering for `Center`-pivoted labels (`0` `TweenPosition`/anim conflicts across 1,713 bundles). |
| **2B. `Weakness` Badges** | `"Weakness"` shrinks aggressively to ~8px | `GUIGroup_Weak/GUIGroup_Difficulty_Normal/Label` is `w=40..42, h=24, pt=17, ov=Clamp(1)` inside pill sprite `common_texticon_difficulty_normal` (`w=56..58, h=26`). `FitTranslatedLabel` converts `Clamp -> Shrink` inside `40px` without using the pill's `50..52px` inner width. | **Rule 2.1 + 2.2:** Container-aware expansion widens `mWidth` to `~50..52px` (pill inner width, zero icon overlap) before `ShrinkContent`, yielding ~30% larger text (~11–12px) universally across all Boss/Hunt/TDF/Monster weakness pills. |
| **2C. `Challenge Goal` Clipping** | `"Win with a party of 5 W..."` clipped on right in Stage 7/8/9 screenshot | Confirmed from Stage 7/8/9 screenshots: the open `Monster Details` (`DialogCommonMiddle`) modal's left border (`gx ≈ -310`) physically occluded `Challenge1/Description` (`gx = -520`, `w = 612, ov = ResizeFreely(2)`). Separately, `ResizeFreely(2)` has no frame/panel overflow fallback if any translated single-line label genuinely exceeds its frame. | **Rule 2.2:** Keep post-`ProcessText` container-overflow guard strictly for genuine frame/panel overflows on translated single-line `ResizeFreely(2)` labels (zero effect on `PartsCommonTab` or fitting labels). Keep `ChallengeInfo`/`ViewMenuTop`/`GUIGroup_Weak` `[Layout]` trace buckets. |
| **3A. `ViewMenu` `メNew`** | Top-left header reads `メNew` | `PartsHeaderBackButton.SetTitleText("メニュー")` splits into `titleLabel` = `"メ"` (1 char → untranslated) + `titleLabel2nd` = `"ニュー"` (`BattleStadium.txt:15: ニュー=New`). `TitleLabel_2nd` is NGUI-anchored (`leftAnchor = TitleLabel@1.0+0`, `updateAnchors = OnUpdate`) across **both** `PartsBackButton` (`TitleLabel` `w=14, ov=2`) and `PartsTitleOnly` (`TitleLabel` `w=50, ov=1`), and `SlideRight` HUD starts at `min_gx = -114.0`. | **Rule 3.1:** Hook `PartsHeaderBackButton.SetTitleText(string)`: collapse `TitleLabel.mWidth = 0` + `""` so NGUI's own anchor slides `TitleLabel_2nd` left (never touch `localPosition`), clamp `TitleLabel_2nd.rightAnchor.absolute` (`<= 395px`, `ShrinkContent`) and `underLine.mWidth` (`<= 430` / `<= 505`, `>= 12px` clear of `SlideRight` `gx = -114`), and restore per-instance snapshot on untranslated JP reuse. |
| **3B. `ViewMenu` `データ連携`** | Button stays JP `データ連携` | `PriconneRe-TL` has **0** `データ連携=` entries; only `Opening Screen menu.txt:6` has `データ\n連携=Data\nLink`. `TranslateUIPath` only joins `\n` on incoming runtime text, not dictionary keys. | **Rule 3.2:** Compiler synthesizes fallback single-line aliases for short 2-line UI labels (`<=16` JP chars, no sentence punctuation: `データ\n連携=Data\nLink` → `データ連携=Data Link`). Explicit keys always take precedence. |
| **3C. `Goblin Lancer` `【スキル１】`/`【スキル２】`** | JP skill bullets next to EN `[Activates at battle start]` | (1) `xunity_parser.py` fails to unescape `%3D` outside `<tag%3D...>` (breaks `{disp_order%3D1..5}` & 22 `0_MasterDB` lines); (2) `skill_data.46` stores `{disp_order=N}【スキル{0}】\n...` while `Enemies.txt` has 0 `{0}` entries; (3) `Enemies.txt:6270` (`・前から敵１体に物理／魔法ダメージ`) was added `2027-01-02` (`bfb5cfa99`, after `2026.12.31` pack) under `【スキル４】`; (4) `translation_store.cpp` doesn't strip `{disp_order=N}` in `monsterSkills_` and only normalizes `[Skill 1..4]`. | **Rule 3.3:** Root fix (no fragile runtime boss-skill fallback): (1) Universal `%3D` unescape in `xunity_parser.py`; (2) `master.py` `skill_data.46` strips/restores `{disp_order=N}` and matches `【スキル{0}】` against `【スキル１..５】`, restoring `[Skill {0}]`; (3) `translation_store.cpp` strips `{disp_order=N}` when hashing `monsterSkills_` and matches `[Skill 1..9]` / `[Skill １..９]`; (4) Fresh pack rebuild. |
| **4. Skill & Monster Detail Parity** | PR #40 fixes `plateInfos` & `20px`, but Monster still has brittle hardcodes | `monster_probe.cpp` hardcodes `w==520`, `h==28`, `pivot==4`, `clip==566x304`, sync-only `Reflow()` (no deadline), misses `colorStringToLineStringList`, caps `blocks[32]`/`lines[128]`, uses `width-4` vs Skill's `width-8`. | **Rule 4:** Unify Monster & Skill `RowPlan` geometry (`UsableWidth` / dynamic viewport), add 2s `layoutDeadline` fallback to Monster, hook `colorStringToLineStringList`, raise caps to `64`/`256`, unify `width-8` budget & native `origSize` (`20px`) default. |

---

## 2. Review Decisions & Forensic Resolution of Open Concerns

All review points have been resolved against the live 1,713-bundle v330 corpus and `bdl_partsheader.unity3d`:

1. **Rule 2.1 sibling-label & sub-container collision risk (Confirmed & Resolved — 1,713-bundle scan):**
   - Scanning all **1,713** `bdl_view*` + `bdl_parts*` bundles (`3,127` candidates) confirmed the concern: `296` labels sit inside large card frames (`bgH > 96`), and even among `2,831` `bgH <= 96` candidates, **`458`** have a vertically overlapping sibling `UILabel` (e.g., `RankPlate/RankNum` + `RankLabel`, `ChargeNumInfo/InfoLabel` + `NumLabel`, `totalPower/Label` + `value`, `PartsScrollItemSelectLimitup` `1140x70` 4-column bar), **`125`** have a vertically overlapping sibling sub-container containing a child widget (e.g., `ButtonUnitDetailFilter/Label` + `NumIconNode/text`, `TalentFormationBonus/Label` + `TalentIcons/*`), and **`27`** have a plain `UIWidget` sibling.
   - **Design refinement (cleaner than blanket multi-label exclusion):**
     1. Restrict enclosing background `UISprite` to button/pill/badge/bar size: **`bgH <= 96 && bgW <= 600`** (drops all `296` card panels AND wide multi-column list bars like `1140x70` `PartsScrollItemSelectLimitup`).
     2. Treat **all active sibling `UIWidget`s** (`UISprite`, `UILabel`, `UITexture`, plain `UIWidget` — one uniform `GetComponent(UIWidget)` check) **and 1-level active child `UIWidget`s of non-widget sibling sub-containers** (capped at `<= 16` siblings, `<= 8` children per container) as obstacles. Widgets that enclose our label's horizontal center (backgrounds/full-button overlays like `PartsFooter`'s `IconParent/home_icon_*`) are skipped; only widgets strictly left (`ox1 <= lx0 + 8`) or strictly right (`ox0 >= lx1 - 8`) that overlap vertically (`min(ly1, oy1) - max(ly0, oy0) > 2`) carve the span with a `6px` gap.
     3. **Dynamic sibling `UILabel` guard:** If an active vertically overlapping sibling (or 1-level child) `UILabel` inside the same `bg` has `mOverflow == ResizeFreely (2)` or `mWidth <= 16` (unpopulated value label like `Lv` + `""`), clamp that side at the sibling's origin `x` (or bail out on that side) so expansion can never invade an unpopulated value slot.
     4. **Why not blanket-exclude all multi-label containers?** Blanket exclusion would unnecessarily discard rows where a short header label (`w=80`) sits far left of a right-aligned value label with generous empty space between them. Carving out all sibling `UIWidget` bounds + guarding dynamic sibling labels is strictly safer and more general.
2. **Rule 2.1 Q1 (`localPosition.x` carved-span re-centering vs symmetric-only) — Resolved: Carved-Span Re-Centering IS Safe:**
   - Across all **2,831** `bgH <= 96` candidates in 1,713 v330 bundles, **`0` (literally ZERO)** have a `TweenPosition`, `Animation`, or `Animator` on the label GameObject (`54` animate the *parent* container, which never mutates the child label's `localPosition.x`; `10` have anchors, already excluded).
   - `ui_hook.cpp` **already** implements `TrackedLabelInfo::{origLocalPos, hasOrigLocalPos, hasAppliedOffset}`, `LayoutChange::Offset(...)`, and full `RestoreLayout()` position restoration! Routing `containerOffsetX` through `TextSetting::{hasOffsetX, offsetX}` reuses the exact existing lifecycle with zero new transform state.
   - **Guards enforced:**
     - Shift `localPosition.x` **only** when `mPivot == Center (4)` (non-centered `Left`/`Right` pivots expand purely in their growth direction with `offsetX = 0`).
     - Require `leftAnchor.target == null && rightAnchor.target == null`.
     - Fail-open component check: if label has `TweenPosition`/`Animation`/`Animator`, fall back to symmetric-only expansion (`offsetX = 0`).
     - Sanity clamp: `|offsetX| <= bgW * 0.25f` and ignore sub-2px shifts.
   - **Exact `ViewMenuTop` result:** `SystemSetting` (`58px → 175px`, `x: 24.4 → 38.5`), `Achievement` (`60px → 181px`, `x: 23.7 → 35.5`) — matching Cygames's own `SerialCode` (`180px`, `x = 40.0`)!
3. **Rule 3.1 `PartsHeaderBackButton.SetTitleText` reuse & right-side HUD bounds (Confirmed & Resolved — `bdl_partsheader.unity3d`):**
   - Inspecting `bdl_partsheader.unity3d` uncovered **two critical prefab facts**:
     1. **`TitleLabel_2nd` has live NGUI anchors (`leftAnchor = TitleLabel@1.0+0`, `rightAnchor = TitleLabel@1.0+origW`, `updateAnchors = OnUpdate`)!** Mutating `TitleLabel_2nd.localPosition` would be overwritten by NGUI every frame. Instead, collapsing `TitleLabel.mWidth = 0` + `""` lets NGUI's own anchor pull `TitleLabel_2nd` seamlessly to `TitleLabel`'s left edge on **both** `PartsBackButton` (`TitleLabel` `w=14, ov=2`) and `PartsTitleOnly` (`TitleLabel` `w=50, ov=1`)!
     2. **All 4 `SlideRight` HUD variants** (`PartsPlayerInfoSimple`, `PartsPlayerInfoRoom`, `PartsPlayerInfoEventShiori`, `PartsPlayerInfoEventHatsune`) have leftmost boundary **`min_gx = -114.0`**.
        - `PartsBackButton`: `TitleLabel` at `gx = -555`, `underLine` (`hud_state_bg_sub`) at `gx = -560` → hard safe cap **`maxTitleW = 395px`**, **`maxUnderLineW = 430px`** (`-560 + 430 = -130`, `16px` clear of `-114`).
        - `PartsTitleOnly`: `TitleLabel` at `gx = -564`, `underLine` (`hud_state_bg_main`) at `gx = -636` → hard safe cap **`maxTitleW = min(360, 395) = 360px`**, **`maxUnderLineW = 505px`** (`-636 + 505 = -131`, `17px` clear of `-114`).
   - **Reuse safety (EN → untranslated JP):** Per-`PartsHeaderBackButton` `HeaderSnapshot` (`origTitleWidth`, `origTitle2Overflow`, `origTitle2RightAbs`, `origUnderLineWidth`) is fully restored before forwarding to `o_SetTitleText` whenever an untranslated JP title arrives. No `localPosition` mutation, no stuck offset, no `subTitleLabel` tampering.
4. **Confirmed from User Review (No Remaining Open Questions):**
   - **Rule 3.3 (`Goblin Lancer`):** Keep `monster_probe.cpp` lean; fix at the root in compiler (`xunity_parser.py` + `master.py`) + `translation_store.cpp` + fresh pack rebuild.
   - **Rule 2.2 (`Challenge Goal`):** Stage 7/8/9 clipping confirmed as `Monster Details` modal occlusion; retain `ResizeFreely` container-overflow guard strictly for genuine frame/panel overflows.
   - **Baseline:** Branch cleanly off `origin/main` (`62e9964`).

---

## 3. Target Unified Architecture

```mermaid
flowchart TD
    subgraph Compiler["Eris Compiler (Pack Build)"]
        C1["xunity_parser.py\n- Universal %3D unescape\n- Short 2-line UI key aliasing\n  (データ\\n連携 -> データ連携)"]
        C2["master.py (skill_data.46)\n- Strip & preserve {disp_order=N}\n- Match 【スキル{0}】 vs 【スキル１..５】\n- Restore [Skill {0}] parity"]
    end

    subgraph Runtime["Eris Runtime (Universal Hooks, branched off main 62e9964)"]
        R1["Rule 1: Universal Kinsoku Bypass\n- Hook TextUtil.CorrectIllegalCharactersForUILabel\n  (pass through any !ContainsJapanese)\n- Path-agnostic KinsokuBypassScope on\n  CustomUILabel.set_text & SetText\n  (replaces PR #40 /Label_charaDetail)"]
        R2["Rule 2: Container-Aware Sizing & Fit\n- Button/pill bg UISprite (h<=96, w<=600)\n- Carve ALL sibling UIWidgets + 1-lvl sub-containers\n- Guard dynamic (ResizeFreely/tiny) sibling labels\n- Carved-span re-center Center labels (tween/anchor safe)\n- Tight -1 spX (<=96px) + ResizeFreely overflow guard"]
        R3["Rule 3: Header & Store Parity\n- Hook PartsHeaderBackButton.SetTitleText\n  (anchor-driven collapse + SlideRight -114px cap\n   + full snapshot restore on JP reuse)\n- Strip {disp_order=N} in monsterSkills_ hash\n- Match [Skill 1..9] / [Skill １..９]"]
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
   - No path filter. Temporarily clears `CustomUILabel.isCorrectIllegalCharacters` (`false`) for the duration of the native call whenever:
     - In `Hook_CustomUILabel_set_text`: `value` is non-empty and `!utf::ContainsJapanese(api::StringToUtf8(value))`.
     - In `Hook_CustomUILabel_SetText`: `isTranslatedTemplate && !utf::ContainsJapanese(strUtf8)`.
   - Restores `isCorrectIllegalCharacters = true` on scope exit (verifying `cachedPtr` identity), so recycled labels switching back to untranslated JP keep native kinsoku.

---

### Component 2 — Container-Aware UI Sizing & Overflow Fit (PC Parity Without Per-Button Hacks)

#### [MODIFY] `runtime/src/data/text_settings.h` & `runtime/src/data/text_settings.cpp`
1. **Add pure geometry helper `ComputeInnerSpan` (unit-testable on host CTest):**
   ```cpp
   struct WidgetBox {
       float x = 0.0f;
       float y = 0.0f;
       int width = 0;
       int height = 0;
       int pivot = 4; // NGUI UIWidget.Pivot (0..8)
       bool isDynamicLabel = false; // ResizeFreely(2) or tiny (w<=16) sibling UILabel
   };

   struct InnerSpanResult {
       int width = 0;       // 0 if no safe expansion
       float offsetX = 0.0f; // 0 for non-Center pivots or allowRecenter == false
   };

   InnerSpanResult ComputeInnerSpan(const WidgetBox& label,
                                    const WidgetBox& bg,
                                    const std::vector<WidgetBox>& obstacles,
                                    bool allowRecenter);
   ```
   - Rejects background sprites outside button/pill/badge/bar bounds: `bg.height <= 0 || bg.height > 96 || bg.width <= 0 || bg.width > 600`.
   - Computes label `[lx0, lx1] × [ly0, ly1]` and inner background `[bgLeft + pad, bgRight - pad]` (`pad = clamp(round(bg.width * 0.05f), 3, 12)`).
   - For each obstacle `ob`:
     - Skip if `ob` does not overlap vertically (`min(ly1, oy1) - max(ly0, oy0) <= 2.0f`).
     - Skip if `ob` encloses/spans across the label horizontally (`ox0 < lx0 + 4.0f && ox1 > lx1 - 4.0f`, e.g., background/border/hover overlays like `PartsFooter`'s `IconParent/home_icon_*`).
     - If `ob` is to the left (`ox1 <= lx0 + 8.0f`):
       - If `ob.isDynamicLabel`: clamp `availLeft = max(availLeft, lx0)` (do not expand leftward into an unpopulated dynamic label).
       - Else: `availLeft = max(availLeft, ox1 + 6.0f)`.
     - If `ob` is to the right (`ox0 >= lx1 - 8.0f`):
       - If `ob.isDynamicLabel`: clamp `availRight = min(availRight, lx1)` (do not expand rightward into an unpopulated dynamic label).
       - Else: `availRight = min(availRight, ox0 - 6.0f)`.
   - Compute `{width, offsetX}` by pivot column (`col = label.pivot % 3`):
     - **`col == 1` (Center, e.g. `piv == 4`):**
       - If `allowRecenter`: `newW = floor(availRight - availLeft)`, `dx = (availLeft + availRight) * 0.5f - label.x`. Clamp `dx` to `[-bg.width * 0.25f, +bg.width * 0.25f]`; if `|dx| < 2.0f`, `dx = 0.0f` and recompute symmetric `newW = floor(2.0f * min(label.x - availLeft, availRight - label.x))`.
       - Else (symmetric fallback when tween/anim present): `newW = floor(2.0f * min(label.x - availLeft, availRight - label.x))`, `dx = 0.0f`.
     - **`col == 0` (Left, e.g. `piv == 3`):** grow rightward only: `newW = floor(availRight - lx0)`, `dx = 0.0f`.
     - **`col == 2` (Right, e.g. `piv == 5`):** grow leftward only: `newW = floor(lx1 - availLeft)`, `dx = 0.0f`.
   - Return `{newW, dx}` only if `newW > label.width + 8`, else `{0, 0.0f}`.
2. **Refine `FitTranslatedLabel`:**
   - Accept `int containerWidth = 0` and `float containerOffsetX = 0.0f` (default `0` so existing callers remain source-compatible).
   - Keep `ClampContent (1) -> ShrinkContent (0)` + `ellipsis = false` (preserving `ResizeFreely (2)`, `ResizeHeight (3)`, `ScalingWidth (4)`, `Story`, `Skill`, and `Monster` rows).
   - If `containerWidth > width + 8` and `!s.hasWidth && !s.hasWidthScale` and `(overflow == 0 || overflow == 1)` and `height <= 44` and `maxLines <= 1`:
     - Set `s.hasWidth = true; s.width = containerWidth;`
     - If `std::abs(containerOffsetX) >= 2.0f && !s.hasOffsetX`: set `s.hasOffsetX = true; s.offsetX = containerOffsetX;` (automatically picked up by `ApplyTextSettingsToLabel`'s existing `LayoutChange::Offset` + `RestoreLayout()`!).
   - **Tighten `spacingX = -1` condition:** Only force `spacingX = -1` when `effectiveWidth <= 96` (compact pills/tabs like `Weakness` `50px` or element tabs `28px`), instead of cramping normal 100–200px buttons with `-1` kerning.

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp`
1. **Resolve optional NGUI/Transform inspection metadata once at `Install()`:**
   - Classes: `UIWidget`, `UISprite`, `UILabel`, `TweenPosition`, `UnityEngine.Animation`, `UnityEngine.Animator` (via `api::GetClass` + `il2cpp_type_get_object`, all fail-open).
   - Fields: `UIWidget.mPivot`, `UIWidget.leftAnchor`/`rightAnchor` (`UIRect.AnchorPoint.target`, `relative`, `absolute`).
   - Methods: `Transform.get_childCount`, `Transform.GetChild(int)`, `GameObject.GetComponent(System.Type)`.
2. **Capture `containerWidth` + `containerOffsetX` lazily once on `LabelLayoutSnapshot` (outside locks, before `ApplyTextSettingsToLabel`):**
   - Only for translated single-line `ShrinkContent (0)` or `ClampContent (1)` labels with `height <= 44`, `maxLines <= 1`, `leftAnchor.target == null && rightAnchor.target == null`, and not Detail/Story.
   - Inspect parent's `UISprite` and direct active siblings (`<= 16` siblings) to find the tightest enclosing `UISprite` with `bgH <= 96 && bgW <= 600`.
   - Collect obstacle `WidgetBox`es from all other active siblings (`GetComponent(UIWidget)` — covering `UISprite`, `UILabel`, `UITexture`, plain `UIWidget`) PLUS 1 level of active children (`<= 8` per sub-container, total `<= 24` widgets) for any active sibling that has no `UIWidget` itself (e.g., `NumIconNode/text`, `TalentIcons/TalentIcon_*`). Mark any `UILabel` obstacle with `mOverflow == 2 || mWidth <= 16` as `isDynamicLabel = true`.
   - Check `allowRecenter = !HasAnyComponent(labelGo, {TweenPosition, Animation, Animator})`.
   - Store `origLayout.containerWidth` and `origLayout.containerOffsetX` and pass them into `FitTranslatedLabel(...)`.
3. **Add Post-`ProcessText` `ResizeFreely (2)` Container-Overflow Guard:**
   - After `o_UILabel_ProcessText2` on a translated single-line `ResizeFreely (2)` label (`origLayout.overflow == 2`, `origLayout.height <= 36`, `origLayout.maxLineCount <= 1`, no `\n`, no explicit `text_settings.json` `overflow`, not Detail/Story):
     - Read `mCalculatedSize.x` (already computed by `o_UILabel_ProcessText2`).
     - Check enclosing horizontal limit from (a) nearest ancestor `UIPanel` with active clipping (`mClipping != 0`), or (b) enclosing ancestor `UISprite` within 3 hops.
     - Only if `mCalculatedSize.x > availableRightSpan`: set `mWidth = floor(availableRightSpan)`, `mOverflow = 0 (ShrinkContent)`, and `LayoutChange::Request(self)`. Zero effect on `PartsCommonTab` or any `ResizeFreely` label that already fits!
4. **Extend debug `LayoutTrace` buckets:**
   - Add debug trace buckets for `ViewMenuTop/`, `GUIGroup_Weak/`, and `ChallengeInfo/` logging `width`, `fontSize`, `mFinalFontSize`, `overflow`, `containerWidth`, and `containerOffsetX`.

---

### Component 3 — Universal Header Hook (`メNew`), Short Multiline UI Alias (`データ連携`), & Boss Skill Matching (`Goblin Lancer`)

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp` — Universal `PartsHeaderBackButton.SetTitleText`
- Resolve `Elements.PartsHeaderBackButton.SetTitleText(System.String)` and fields `titleLabel`, `titleLabel2nd`, `underLine`, `leftOffset`, `rightOffset`, plus `UIWidget.rightAnchor` (`UIRect.AnchorPoint.absolute`) and `UILabel.get_printedSize` / `mCalculatedSize`.
- Maintain a small mutex-guarded `std::unordered_map<void*, HeaderSnapshot>` keyed by `PartsHeaderBackButton` `cachedPtr` (with dead-ptr sweep):
  ```cpp
  struct HeaderSnapshot {
      int32_t origTitleWidth = 0;
      int32_t origTitle2Overflow = 1;
      int32_t origTitle2RightAbs = 360;
      int32_t origUnderLineWidth = 346;
      bool modified = false;
  };
  ```
- Detour `Hook_PartsHeaderBackButton_SetTitleText(self, rawTitle, method)`:
  1. If `!cfg.enable_ui_translation` or `rawTitle` is null/empty → restore snapshot if `modified`, then forward to `o_SetTitleText`.
  2. Read `utf8 = StringToUtf8(rawTitle)`. Collapse `\n` to `' '` and collapse double spaces.
  3. Determine if already translated (`WasTranslatedOutput(utf8)` or `!utf::ContainsJapanese(utf8)`), else look up `TranslateUIPath("*", utf8, translated)` / `ui_regex` / `TranslateStoryFallback`.
  4. **If NOT translated (untranslated JP title):**
     - If `self` has `snap.modified`: restore `titleLabel.mWidth = snap.origTitleWidth`, `titleLabel2nd.rightAnchor.absolute = snap.origTitle2RightAbs`, `titleLabel2nd.mOverflow = snap.origTitle2Overflow`, `underLine.mWidth = snap.origUnderLineWidth`, mark both labels and `underLine` changed, clear `snap.modified = false`.
     - Forward cleanly to `o_SetTitleText(self, rawTitle, method)` (zero stuck state on header reuse!).
  5. **If translated (or non-JP):**
     - Capture `HeaderSnapshot` once if not yet recorded (or if `cachedPtr` changed).
     - Never touch `titleLabel2nd.localPosition` (respects `updateAnchors = OnUpdate` anchored to `TitleLabel@1.0+0`)!
     - Collapse `titleLabel`: set `titleLabel.mWidth = 0` (eliminates `PartsTitleOnly`'s `50px` fixed gap too!) and `titleLabel.text = ""` (via `o_UILabel_set_text` / `MarkChanged`).
     - Compute right-side HUD-safe caps (guaranteeing `>= 12px` clearance before `SlideRight` `min_gx = -114.0`):
       - `const bool isTitleOnly = (snap.origTitle2RightAbs <= 400);`
       - `const int32_t maxTitleW = std::min<int32_t>(snap.origTitle2RightAbs > 0 ? snap.origTitle2RightAbs : 395, 395);`
       - `const int32_t maxUnderLineW = isTitleOnly ? 505 : 430;`
     - Configure `titleLabel2nd`: set `rightAnchor.absolute = maxTitleW`, `mWidth = maxTitleW`, `mOverflow = 0 (ShrinkContent)`, record `translated` in `WasTranslatedOutput`, and assign `translated` to `titleLabel2nd` (allowing normal font binding & `ProcessText`).
     - Size `underLine`: read `printedW = std::min<float>(printedSize.x, static_cast<float>(maxTitleW))`, compute `ulW = std::clamp<int32_t>(leftOffset + static_cast<int32_t>(std::ceil(printedW)) + rightOffset, std::min<int32_t>(snap.origUnderLineWidth, 160), maxUnderLineW)`, write `underLine.mWidth = ulW`, mark `underLine` changed, and set `snap.modified = true`.
     - Leave `subTitleLabel` untouched (subtitles remain owned by `SetSubTitleText`).

#### [MODIFY] `compiler/eris_compiler/xunity_parser.py`
1. **Universal `%3D` unescaping (`unescape_xunity`):**
   - Replace `_RE_RICH_TAG_PCT3D`-only substitution with full `%3D`/`%3d` → `=` unescaping:
     ```python
     _RE_PCT3D = re.compile(r"%3[Dd]")
     def unescape_xunity(raw: str) -> str:
         s = raw.replace(r"\=", "=").replace(r'\"', '"')
         s = s.replace(r"\n", "\n").replace(r"\r", "\r").replace(r"\t", "\t")
         s = _RE_PCT3D.sub("=", s)
         return s
     ```
   - Fixes all 8 `{disp_order%3D...}` lines in `Enemies.txt` PLUS 14 other `0_MasterDB` lines (`ネフィ%3Dネラ`, `トキ×メキ%3DCAUTION!!`, etc.).
2. **Short 2-line UI label fallback aliasing (`_register_pair` / `build_ui_paths`):**
   - When registering a tier `< 5` UI key that contains `\n`, has no `\n\n` paragraph break, has `len(key_no_nl) <= 16`, contains no sentence-ending punctuation (`。！？`), and has no `{` placeholder mismatch:
     - Synthesize `joined_key = key.replace("\n", "")` → `joined_val = re.sub(r"\s+", " ", val.replace("\n", " ")).strip()` into a low-priority `joined_ui_aliases` map (only emitted if `joined_key` is NOT already in `ui_map`).
     - Maps `データ\n連携=Data\nLink` → `データ連携=Data Link` automatically without overriding explicit keys or flattening prose.

#### [MODIFY] `compiler/eris_compiler/builders/master.py`
- Add boss-skill description lookup helper `_lookup_boss_skill(jp_text, corpus, regex_matcher)` invoked for `tbl_name == "skill_data" and str(col_str) == "46"`:
  1. Match optional leading `^(\{disp_order=\d+\})` (`disp_prefix`, `body`).
  2. First try normal `corpus.lookup(jp_text, ...)` and `corpus.lookup(body, ...)`:
     - If matched on `body` (no `{0}` in `body`, e.g. `{disp_order=1}【ユニオンバースト】\n...`), re-attach `disp_prefix` if not already present on `tr`.
  3. If `body` starts with `【スキル{0}】`:
     - Try substituting `{0}` with each of `("１", "２", "３", "４", "５", "1", "2", "3", "4", "5")` and calling `corpus.lookup(probe, primary_map=corpus.master_map, regex_matcher=regex_matcher)`.
     - On hit, replace leading `r"^\[Skill\s+[0-9０-９]+\]"` (or `r"^【スキル[0-9０-９]+】"`) in `tr` with `"[Skill {0}]"` and re-attach `disp_prefix` (`{disp_order=N}`).
     - Verify `_valid_translation(jp_text, result)` (exact `{0}` placeholder parity).

#### [MODIFY] `runtime/src/data/translation_store.cpp`
1. In `LoadMasterJson` (`tableName == "skill_data" && colIdx == 46`):
   - Strip optional leading `{disp_order=\d+}` before hashing `skill` and its `\n`-split lines into `monsterSkills_`.
2. In `IsMonsterTranslation`:
   - Generalize `[Skill <digits>]` → `[Skill {0}]` normalization from `1..4` to **all digits `1..9`, `１..９`, and multi-digit runs (`[Skill 10]`+)** before `]`.

---

### Component 4 — Unified, Permanent Skill & Monster Details Parity (Hardening PR #40)

#### [MODIFY] `runtime/src/hooks/monster_probe.cpp`
1. **Keep PR #40's `ResolvePlates` / `InstalledPlates` (`plateInfos` ownership)** — verified working against v330 `PartsMonsterDetailTextController`.
2. **Replace hardcoded geometry in `RowPlan::Prepare` with `skill::UsableWidth` parity:**
   - Remove brittle exact checks `mWidth != 520`, `mHeight != 28`, `pivot != 4`, `!ui::DetailPositionValid(label)`, and `range.width != 566 || range.height != 304`.
   - Validate reasonable bounds (`origWidth >= 200 && origWidth <= 2048`, `origHeight >= 20 && origHeight <= 40`).
   - When `panel` is non-null: validate `range.width in [100, 4096]`, `range.height in [24, 4096]`, store `viewportHeight = static_cast<int>(range.height)`, and compute `usableW = skill::UsableWidth(range.x, range.width, softX, pv, posX, scaleX)` using `ComputePanelRelativeX` (falling back to `policy::Fit(range.width, ...)` if `ComputePanelRelativeX` fails).
   - When `panel` is null (cold open): use `viewportHeight = 304` and `policy::Fit(566, ...)` (preserving cold-open safety).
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
2. Prefer native `origSize` when `origSize >= 8 && origSize <= 48` (which is `20` on v330 prefabs) and fall back to `kDefaultFontSize = 20` only when `origSize <= 0`, unifying the sizing contract across Skill Details and Monster Details.

---

## 5. Verification Plan

### Automated Tests (Host CTest + Compiler Pytest)
1. **Runtime host CTest (`cmake -S runtime -B build-test -DERIS_BUILD_TESTS=ON && cmake --build build-test && ctest --test-dir build-test --output-on-failure`):**
   - `test_monster_detail.cpp`:
     - Unit tests for `ComputeInnerSpan` + `FitTranslatedLabel` with real v330 geometries:
       - `ViewMenuTop/SystemSetting` (`w=58, x=24.4`, bg `276x70`, icon `76x76` at `-93`) → `w=175, offsetX=+14.1` (re-centered), ignores top-corner `new_icon` (`y=+29.5`).
       - `ViewMenuTop/Achievement` (`w=60, x=23.7`, bg `276x70`, icon `68x50` at `-95`) → `w=181, offsetX=+11.8`; with `allowRecenter=false` → symmetric fallback `w=157, offsetX=0`.
       - `Weakness` pill (`w=40, x=0`, bg `58x26`, no obstacles) → `w=52, offsetX=0, overflow=0, spacingX=-1`.
       - Multi-label collision tests: `RankPlate/RankNum` (`w=34, x=42, piv=5`, bg `98x28`, sibling `RankLabel` `w=52, x=-42, piv=3`) → `w=0` (no expansion, zero collision); dynamic sibling label (`isDynamicLabel=true`) blocks expansion on its side; `bgH > 96` card frame and `bgW > 600` (`1140x70`) bar rejected cleanly.
       - Sibling sub-container obstacle test: `ButtonUnitDetailFilter/Label` (`w=104, x=-8`, bg `144x42`, child `NumIconNode/text` at `49..77`) carves out right side cleanly without colliding; full-span overlay (`PartsFooter`'s `IconParent/home_icon_*` at `-53..+55`) ignored as enclosing overlay.
       - `PartsCommonTab` (`ov=2`) without overflow stays `ResizeFreely(2)` untouched.
   - `test_translation_store.cpp`:
     - Verify `LoadMasterJson` strips `{disp_order=2}` before indexing `skill_data.46` into `monsterSkills_`.
     - Verify `IsMonsterTranslation` matches `[Skill 1]`..`[Skill 10]` and `[Skill １]`..`[Skill ９]` against `[Skill {0}]` templates.
   - `test_skill_detail.cpp`:
     - Verify `kDefaultFontSize == 20`, `UsableWidth` across arbitrary viewports (`566x304`, `566x380`, `620x320`), and word wrapping at 20px.
2. **Compiler pytest (`pytest compiler/tests -v`):**
   - `test_xunity_ui_and_credits.py`:
     - Verify `unescape_xunity("{disp_order%3D2}【スキル１】")` → `"{disp_order=2}【スキル１】"` and `"ネフィ%3Dネラ"` → `"ネフィ=ネラ"`.
     - Verify short 2-line UI key `データ\n連携=Data\nLink` generates `データ連携=Data Link` in `ui_paths["*"]` without overriding explicit keys and without flattening long prose.
   - `test_packager_and_validate.py`:
     - Verify `build_master` translates `skill_data.46` `"{disp_order=2}【スキル{0}】\n・前から敵２体に魔法ダメージ\n・前から敵２体に火傷（必中）"` → `"{disp_order=2}[Skill {0}]\n► Deals magic damage..."` and `"{disp_order=3}【スキル{0}】\n・前から敵１体に物理／魔法ダメージ"` (from `Enemies.txt`'s `【スキル４】`) → `"{disp_order=3}[Skill {0}]\n► Deals physical/magic damage..."`.
3. **Android ABI link checks (`arm64-v8a` + `x86_64`)** and **pack rebuild** from current `PriconneRe-TL` (`bfb5cfa99`+).

### Manual / Live Android 15 QA (MuMu #0, Cold Start, Fresh Pack)
1. **Universal Kinsoku Bypass:**
   - `Chara Details` (Maho & Nea bios) + Caravan Dish Info / Chara Story Release Condition / Item Detail dialogs (`isCorrectIllegalCharacters == 1`): full-width English wrapping, no early JP-width breaks.
2. **Uniform UI Sizing & Overflow (Zero Collisions):**
   - `ViewMenu`: `Settings`, `Performance`, `Help`, `Support`, `Friend`, `Profile`, `Code Input`, `4-koma Manga` all render at uniform readable font size and alignment.
   - `Weakness` badges (Boss Details, Hunt Detail, Monster Details): comfortably sized `"Weakness"` inside the pill with zero overlap onto element icons.
   - Multi-label rows (`ViewUnitDetail` Rank/Stats, `PartsDialogHuntDetail` Remaining Attempts, `Shop` / `ButtonUnitDetailFilter`): zero label-to-value collisions.
   - Regression check: Home footer (`Nunito-ExtraBold`), Characters element tabs (`Fire/Water/Wind/Light/Dark`), Shop `Normal`/`Bonus` + `PartsCommonTab` (`ResizeFreely`) intact.
3. **Header Reuse & Menu/Monster Translations:**
   - `ViewMenu` top-left header reads **`Menu`** (no `メNew`); test long English view titles (zero bleed into right-side Stamina/Jewel/Mana HUD) AND navigate EN header → untranslated JP view → EN header (verify clean restoration with zero stuck offset).
   - `ViewMenu` **`Data Link`** button translated (no `データ連携`).
   - Stage 8 **`Goblin Lancer`** `Monster Details`: `[Special Effects]`, `[Union Burst]`, `[Skill 1]`, `[Skill 2]`, `[Activates at battle start]` 100% English, `[SkillProbe] tag=Monster` at `20px Nunito-Bold`.
4. **Skill & Monster Details Parity:**
   - Spot-check `Mega Lapahn`, `Goblin Lancer`, `Chimera`, Event Boss, EX, and Skill Details (`Nea`, `Sheffy`, `Muimi`, `Djeeta 【CHAIN】`): identical `20px Nunito-Bold` rendering, clean word-boundary wrapping, balanced `►` arrows, zero clipping or `reflow=` aborts.
