# Eris Android — Forensic Audit & Unified Permanent Architecture Plan (Font Binding, UI Auto-Resize, Skill/Monster Details & `►` Arrow Glyph)

- **Date:** 2027-01-02 (WIB)
- **Target Repo & Commits:** `ImaterialC/Eris` `main` @ `e4d214851fd5367f2d795b33c1e297399e405760` (merged from `ab40b2bcb3d26bad6c5d12b3cb075a04c56d9494`) vs prior baseline `837f78975935cb4a872bc11b3a934ae4903b654a`
- **Audited References:**
  - `D:\Eris\Archive\DaringTact-main\` (`src/hooks/ui_hook.cpp`, `src/translation/font_mgr.cpp`, `src/translation/text_setting_mgr.cpp`, `src/translation/translation_mgr.cpp`, `src/hooks/db_hook.cpp`)
  - PC `PriconneRe-TL` + `XUAT-for-Priconne` (`TextTranslationInfo.cs`, `PriconneBossDescFixup`) + `PriconneTLFixup.dll` (`1.7.0`) + `PriconneSkillTLFixup.dll` (`1.3.0`)
  - Live Android 15 QA evidence: `e4d2148` (`6e1d2af`) & `837f789` (`ada9736`), screenshots, full logs (`D:\Eris-Artifacts\qa-e4d2148\eris.log`, `qa-837f789\eris.log`), and font binaries (`font_base.unity3d`, Windows system fonts, OFL donors)

---

## Executive Summary & Blunt Assessment

`e4d2148` attempted to fix `837f789`'s Skill Detail drift and add global composite fonts by bolting **four competing, mutually hostile state machines** onto `ui_hook.cpp`:

1. `g_trackedLabels` (layout + translation provenance)
2. `watches` + `rotation` + `panels` (`UIPanel.widgets` round-robin async font scanner)
3. `committedRows` (separate thread-local map for Skill/Monster detail rows)
4. `LabelScope` / `SetterScope` / `LayoutChange` (nested RAII guards that suppress `Hook_UILabel_ProcessText2`)

**Every single live regression in `e4d2148` was self-inflicted by this split-brain architecture** (plus one pre-existing `ContainsJapanese` punctuation bug and one oversized arrow calibration constant). Meanwhile, `837f789` had **already passed** Characters element tabs, Shop tabs (`PartsCommonTab` `ResizeFreely`), Event Boss `Weakness`/`Detail`, Nea `introduce`, and Monster Details (`Christmas Troublemaker Girl`), and `e4d2148` **proved** that MasterDB `skill_action.19` / `labyrinth_skill_action_replace.19` isolation fixes Nea (`effect-hit count=358`, 8 EN rows, 3s invincibility) and that `17px / w=538 / Nunito-Bold` renders Skill Details cleanly with zero drift when not wiped out.

**Recommendation:** Perform a **clean architectural reset/simplification of `ui_hook.cpp`** — delete the `watches`/`rotation`/`panels`/`TickFonts` polling scanner and separate `committedRows` table, adopt **DaringTact's single-table per-label model** combined with **Eris's metadata-resolved `FieldOffset`s, composite font coverage, and `837f789`'s proven `FitTranslatedLabel`**, and fix the 5 exact root causes below. This cuts ~400+ lines of fragile state-machine code from `ui_hook.cpp` while delivering permanent parity across all current and future characters.

---

## 1. Comparative Audit: DaringTact vs. PC Stack vs. Eris `e4d2148`

| Subsystem | `Archive/DaringTact-main` | PC (`XUAT` + `PriconneTLFixup` + `PriconneSkillTLFixup` + `BossDescFixup`) | Eris `e4d2148` | Verdict for Eris Permanent Architecture |
| --- | --- | --- | --- | --- |
| **Per-label state model** | **1 map (`s_trackedLabels`)**. `OnDisable` only drops from `s_activeLabels` (erases only if destroyed). | 1 `TextTranslationInfo` attached per UI object (`ConditionalWeakTable`). | **4 competing maps/queues** (`g_trackedLabels`, `watches`/`rotation`, `panels`, `committedRows`). `OnDisable` wipes `g_trackedLabels` & restores layout/font! | **Adopt DaringTact/PC single-table model** (`g_trackedLabels` only); never wipe on `OnDisable`. |
| **Font binding timing** | Synchronous inside `ApplyTextSettingsToLabel` + `OnFill`/`LateUpdate` deferral + `UpdateGeometry`/`OnFontChanged` UV-rebuild guard. | `CustomUILabel.Awake` prefix (`UIFontPatch`) calls `set_trueTypeFont` once. Relies on Windows OS fallback for JP/symbols. | Split-brain: `ApplyTextSettingsToLabel` sets size/overflow at `set_text`; `TickFonts`/`Reconcile` calls `set_trueTypeFont` asynchronously inside a `ProcessText`-suppressing `LabelScope`. | **Flush font + layout lock-free at the outer `~LayoutChange()` boundary** (after native `set_text`/`SetPreinFont` and outside all mutexes), re-checking POD layout before `set_trueTypeFont`, with `OnFill`/`LateUpdate` deferral + one-shot `Generation()` sweep. |
| **IL2CPP metadata safety** | **Weak:** Hardcoded struct offsets (`0x1A8`, `0x190`, `0x2C0`, etc.) — breaks across Unity/game updates. | Managed IL2CPP interop properties (C#). | **Strong:** Dynamic `metadata::Layout()` & `TypedField()` reflection. | **Keep Eris's metadata resolver** (100% offset-free). |
| **Font coverage & JP/mixed handling** | **Weak:** Only checks `HasCharacter('あ')`; skips custom font on ANY `!ContainsJapanese` text; mutates shared `UIFont.dynamicFont`; unsafe `SIGSEGV`/`siglongjmp` bundle load. | **Windows-only:** `Nunito-Bold` bundle has zero JP or `►`; works only via Windows OS fallback (`Arial`/`Segoe UI`/`MS Gothic`). | **Strong:** OFL composite bundles (`Nunito + M PLUS Rounded 1c + Symbols 2`), `android_fonts.sha256`, `coverage.json`, `CoversLabel`, UnityFS header validation. | **Keep Eris's composite font pipeline**, fix `►` calibration, and apply composite faces uniformly across JP/EN/mixed/numbers/story for eligible direct TTFs. |
| **JP vs EN text detection** | **Strong:** `IsUntranslatedJapaneseStoryField` (`translation_mgr.cpp:344–395`) checks Kana/Kanji separately from CJK punctuation (`【】`, `「」`, `・`). | XUAT `IsEnglish` + `PriconneBossDescFixup` MasterDB 1:1 provenance. | **Buggy:** `utf::ContainsJapanese` treats `U+3000..U+303F` (`【】`) as Japanese, rejecting EN strings containing `【CHAIN】`. | **Fix `utf::ContainsJapanese` directly** (Kana/Kanji only, dropping `0x3000..0x303F`) — fixes all 10 runtime call sites with zero dual-API footgun. |
| **Global UI auto-resize** | **Mixed:** Ad-hoc 25-substring `kBoundedHints` heuristic converts `ResizeFreely` → `ShrinkContent` (risks breaking `PartsCommonTab`). | XUAT `TextTranslationInfo.cs:378–425` forces `ShrinkContent` + `spacingX = -1` + `multiLine = true` + `.resizer.txt` `ChangeFontSize`. | `FitTranslatedLabel` (`overflow == 1` only → `ShrinkContent`, preserving `ResizeFreely`/`ResizeHeight`) + canonical transition matching (`WidgetOff` ↔ `ViewSlideIn_*`). **Worked on `837f789`**, broken only by `e4d2148`'s `OnDisable` nuke. | **Keep `837f789`'s `FitTranslatedLabel` + canonical transition matching** (proven on live Android 15); never convert `ResizeFreely`. |
| **Skill & Monster Details** | **Missing completely** (zero Skill/Monster reflow; suffers 22-char mid-word chopping and broken multi-action keys). | `ResizeHeight` (`overflow = 3`) + plate cloning (`PriconneBossDescFixup` Rev 4) / `SkillPopupPatch`. High IL2CPP coupling (`SetVariableItemSize`, `cullContent`, `UIScrollBar`) and NGUI still mid-word chops `【】`. | 24px-slot wrapped-list model with MasterDB `skill_action.19` isolation. **Worked on `837f789` Monster and `e4d2148` Nea**; broken on Sheffy/Muimi/Monster only by `OnDisable` nuke, `ActiveLabel` gate, `IsDetailRow` bug, and `【】` rejection. | **Keep Eris's 24px-slot wrapped-list model** (zero `UIWrapVariableContent` / `UIScrollBar` hacking, beats NGUI on `【CHAIN】`) and remove its 4 self-inflicted gates. |
| **MasterDB isolation** | Skips only `unit_data.2`; has clean `ObscuredString` hot-reload. | PC reads `master.db` indirectly through XUAT UI text. | Isolates `unit_data.2` + `skill_action.19` + `labyrinth_skill_action_replace.19` at compile, validate, and runtime load. | **Preserve Eris's MasterDB isolation untouched.** |

### Blunt Callout on `ResizeHeight` (PC Model) vs. 24px-Slot Model (Eris)

Switching Eris Android to PC's `ResizeHeight` + cloned-label model (`PriconneBossDescFixup` Rev 4 / `SkillPopupPatch`) was evaluated and **rejected**:
- It requires hooking/invoking `UIWrapVariableContent.SetVariableItemSize`, disabling `cullContent`, cloning `CustomUILabel` GameObjects under staging parents, and repairing `curUIScrollBar` visibility — all fragile across IL2CPP updates.
- Even on PC, NGUI's native `NGUIText.WrapText` switches into CJK mid-word character wrapping whenever an English string contains fullwidth brackets (`【CHAIN】`, `《》`), whereas Eris's C++ word-wrapper (`mod_monster_detail::Wrap` / `mod_skill_detail::Wrap`) wraps cleanly on word boundaries.
- Eris's 24px-slot model **already proved 100% visually clean** on `837f789` Monster Details and `e4d2148` Nea `Slimy Darling♡` (`measured=516, printed=516.00`, exact 17px, zero clipping). Fixing the lifecycle bugs makes it rock-solid without touching scroll virtualization.

---

## 2. Forensic Root Causes of Every `e4d2148` Live QA Regression

Every single failure observed in live Android 15 `e4d2148` QA is traced below to exact code lines, logs, and pixel measurements:

### Root Cause A — `Hook_UILabel_OnDisable → ReleaseDetailRow` Nuked ALL UI Labels & Unscrolled Skill Plates
- **Code:** `runtime/src/hooks/ui_hook.cpp:1091–1095` & `1518–1538`
  ```cpp
  void Hook_UILabel_OnDisable(Il2CppObject* self, const void* method) {
      LabelScope guard(self);
      ReleaseDetailRow(self); // <-- called on EVERY UILabel in the game!
  }
  void ReleaseDetailRow(void* object) {
      auto node = committedRows.extract(label);
      if (node.empty()) {
          std::lock_guard<std::mutex> lock(g_trackedMutex);
          node = g_trackedLabels.extract(label); // <-- deletes ordinary UI labels!
      }
      if (!node.empty()) RestoreLayout(label, node.mapped()); // <-- reverts fontSize/overflow/width/spacing!
      ...
      if (watch) RestoreFace(label, *watch); // <-- reverts to FOT-HummingStd-E inside LabelScope!
  }
  ```
- **Exact failure mechanism (100% proven by logs + pixel forensics):**
  1. Whenever ANY view, tab, or dialog disables/re-enables during transitions (`WidgetOff → ViewSlideIn_R`, Shop tab init, Event Boss modal open, `Chara Details` view transition, `DialogCommonBig` open animation), `Hook_UILabel_OnDisable` fires `ReleaseDetailRow`.
  2. `ReleaseDetailRow` erases the label from `g_trackedLabels` (or `committedRows`), runs `RestoreLayout` (reverting `font_size`, `ShrinkContent → ClampContent`, `spacingX = -1 → 0`, `mWidth = 538 → 520`), and runs `RestoreFace` (`set_trueTypeFont(FOT-HummingStd-E)`).
  3. Because `RestoreFace` runs inside `LabelScope guard(label)`, its synchronous `ProcessText(false, true)` **bypasses `Hook_UILabel_ProcessText2`** and clears **`mShouldBeProcessed = false`**.
  4. When the label re-enables 1 frame later, `mText` hasn't changed and `mShouldBeProcessed` is already `false`, so `Hook_UILabel_ProcessText2` **never fires again** (verified: `qa-e4d2148/eris.log` has **0** `ViewSlideIn_R/contents/FilterTab` lines vs **24** in `qa-837f789/eris.log`).
  5. On ordinary UI labels, `TickFonts` → `Reconcile` later re-binds `Nunito-Bold` inside `LabelScope` (again bypassing `Hook_UILabel_ProcessText2`), leaving `Nunito-Bold` stuck at **restored original size + `ClampContent`**.
  6. **This single bug directly caused ALL FIVE of these regressions:**
     - **Characters element tabs (`Fir, W, W, Li, D`):** Pixel measurement confirms `Fire` ink height jumped from **14 px** (`837f789`, 16px `ShrinkContent`) to **20 px** (`e4d2148`, original 22px `ClampContent` in `width=28`).
     - **Shop main tabs (`Nor, Bon`):** Lost `_01.resizer.txt` `ChangeFontSize(10)` + `ShrinkContent`, reverting to 22px `ClampContent`.
     - **Event Boss modal `Weakness` badge (`Wea`):** Lost `FitTranslatedLabel` (`ShrinkContent`), reverting to `ClampContent`.
     - **`Chara Details` Nea `introduce` box:** Lost its layout/settings across the view transition, collapsing from full-width 4 lines (`837f789`) to 5 lines with a wide empty right margin.
     - **`Sheffy — Frost Fang` & `Muimi — True Ruin` right-edge clipping:** Both passed `CommitDetailRow` during `Display()` (`SkillProbe` logged `face=Nunito-Bold, written=17, final=17, w=538, printed=525.00` / `506.00`), then `OnDisable → ReleaseDetailRow` reverted **all visible plates** back to stock **`mWidth = 520` (`x = 463` vs Nea's `452`, exact +11 px = +9 NGUI units)**, **`mFontSize = 20` (`Deals` height `21 px` vs Nea's `18 px`)**, and **`FOT-HummingStd-E` (proven by `►` arrow shrinking from `21×11` Eris composite on Nea to `14×7` stock OS-fallback arrow on Sheffy & Muimi!)** — while keeping Eris's 17px-wrapped 8-line text list! Nea only looked right because scrolling its 24-row list recycled plates and re-invoked `Plate() → CommitDetailRow()`.

### Root Cause B — `IsDetailRow` Over-Broadened to Match `TitleLabel` (`◆説明` / `◆スキル効果` Stayed JP)
- **Code:** `runtime/src/hooks/ui_hook.cpp:289–293`
  - `837f789`: matched `skill::IsDetailLabel(label)` (only `detailText`) and `/DetailLabel` suffix for Monster.
  - `e4d2148`: broadened to `path.find("PartsUnitSkillDetailTextPlate/") != path.npos`, which also matches **`PartsUnitSkillDetailTextPlate/TitleLabel`** (`titleText`).
- Because `skill::Display` wraps `display()` in `ScopedConstTextSuppression`, `TitleLabel` relies on `EvaluateLabelText` translating `"説明"` → `"Desc."` and `"スキル効果"` → `"Skill effect"` via `ui_paths["*"]`. `IsDetailRow` returning `true` caused `EvaluateLabelText` (`ui_hook.cpp:608`) and `Hook_CustomUILabel_SetText` (`ui_hook.cpp:1271`) to skip `TitleLabel` completely.

### Root Cause C — `utf::ContainsJapanese` Treated `【】` (`U+3010`/`U+3011`) as Japanese (`A Sky Full of Stars` Divergence)
- **Code:** `runtime/src/core/utf.cpp:167` & `runtime/src/hooks/skill_detail_hook.cpp:540, 672`
  - `Skills_Shared.txt:233` translates `A Sky Full of Stars` to `"Deals massive physical damage to the frontmost enemy. If the target already has 【CHAIN】 when this skill is activated..."`.
  - `utf::ContainsJapanese` flags the entire CJK Symbols & Punctuation block `U+3000..U+303F` (which includes `【`, `】`, `「`, `」`, `『`, `』`, `・`, `　`).
  - `Split()` (`skill_detail_hook.cpp:672`) checks `!utf::ContainsJapanese(source)` and **rejects** the MasterDB-translated English description, falling back to native 22-char mid-word chopping — while `Frost Fang` (ASCII `[Ice Dragon Mark]`) passes! The exact same bug exists on skill-effect outputs (`skill_detail_hook.cpp:540`).

### Root Cause D — `CommitDetailRow` Required `ActiveLabel(label)` During Cold-Open Monster Init (Complete Monster Details Regression)
- **Code:** `runtime/src/hooks/ui_hook.cpp:1547` & `runtime/src/hooks/monster_probe.cpp:695, 829`
  - On cold open, `PartsDialogMonsterDetail.InitializeParam` calls `PartsMonsterDetailTextController.Initialize` → `PartsMonsterDetailTextPlate.SetText` **while the dialog GameObject is still inactive** (`panel == null`, `Behaviour.get_isActiveAndEnabled == false`).
  - `e4d2148` added `ActiveLabel(label)` inside `CommitDetailRow`'s `valid()` predicate.
  - Row 0 immediately failed `CommitDetailRow` → set `bindings.failed = true` → `Reflow()` called `RestoreNative()` → silently reverted the entire `Christmas Troublemaker Girl` popup to native 22-char mid-word chopping with **zero `[SkillProbe] tag=Monster`** and **zero warning logs**.

### Root Cause E — `►` (`U+25BA`) Arrow Glyph Over-Elongated in `composite_font.py`
- **Code:** `compiler/eris_compiler/builders/composite_font.py:259–285`
- **Measured Font Metrics (via `fontTools`):**

| Font Source | Glyph | Aspect (`w/h`) | Height / Cap (`h/cap`) | Advance / Em | Visual Result |
| --- | --- | ---: | ---: | ---: | --- |
| **Eris `composite-v1` (current)** | `Noto Sans Symbols 2` `U+25BA` scaled to `0.85×cap` | **1.918** | 0.850 | **1.269 em** (`w=1149` vs `H=614`!) | Giant stretched horizontal spear |
| **PC Windows `Arial` / `Arial Bold`** (Windows OS fallback for `Nunito-Bold`) | `U+25BA` (`triagrt`) | **1.002** | 0.988 | 0.990 em | Balanced equilateral/square right pointer |
| **PC Windows `MS Gothic`** | `U+25BA` | **0.938** | 0.557 | 0.500 em | Compact crisp bullet triangle |
| **PC Windows `Segoe UI Symbol`** | `U+25BA` | 1.970 | 0.508 | 0.861 em | Wide dart, but only half cap-height |
| **`M PLUS Rounded 1c` / `Noto Symbols 2`** (already bundled!) | `▶` `U+25B6` | **0.866** | 1.224 / 0.852 | 1.000 / 0.799 em | Clean equilateral right triangle |
| **Proposed Eris `composite-v1` (new)** | `▶` `U+25B6` calibrated to `h = 0.68×cap`, `w/h ≈ 0.95` | **~0.95** | **0.68** | **~0.64 em** | Crisp, balanced PC-matched bullet arrow |

---

## 3. Target Unified Architecture (Rev 2 — Lock-Free Outer Flush & Cold-Open Hardening)

```mermaid
flowchart TD
    A["UILabel / CustomUILabel Hooks\n(set_text, SetText, ProcessText, OnFill, UpdateGeometry, LateUpdate)"] --> B["Single Label Table\ng_trackedLabels[label]\n(keyed by ptr + cachedPtr)"]
    B -->|"DetailLabel owned by\nSkill or Monster wrapper"| C["Detail Style Path\n(font + size + w=538 + ClampContent + offsetY)\nSelf-heals in ProcessText\nNever cleared by OnDisable"]
    B -->|"Ordinary UI / Story /\nTitleLabel"| D["Ordinary Path (Lock-Free Outer Boundary)\n1. Under lock: translate + write POD layout fields\n2. Native set_text / SetPreinFont finishes\n3. Outer ~LayoutChange (zero locks held):\n   re-check POD layout -> set_trueTypeFont -> MarkAsChanged\n   (deferred to LateUpdate queue if in OnFill / LateUpdate)"]
    E["One-Shot Boot / Reload Sweep\n(runs ONLY when fonts::Generation changes)"] --> B
    F["MasterDB Hook + Store\n(unit_data.2, skill_action.19,\nlabyrinth_skill_action_replace.19 isolated)"] --> C
    F --> D
```

### Design Invariants (Non-Negotiable)
1. **One per-label table (`g_trackedLabels`), zero async font polling & zero stray `e4d2148` dead code:** Delete `Watch`, `watches`, `rotation`, `SameWatch`, `Forget`, `Observe`, `SetterScope`, `PanelCursor`, `panels`, `ScanPanel`, `TickFonts`, `committedRows`, `panelWidgets`, `widgetType`, `labelType`, `frameCount`, and `#include <list>`.
2. **Strict lock-free Unity boundary & `SetPreinFont`-safe ordering:**
   - **NEVER** call any IL2CPP/Unity method (`set_trueTypeFont`, `MarkAsChanged`, `Transform.set_localPosition`, `get_printedSize`) while holding `g_trackedMutex` or `g_storyLabelsMutex`. Inside locks, touch ONLY map metadata and scalar POD fields (`mFontSize`, `mOverflow`, `mWidth`, `mHeight`, `mSpacingX/Y`, `mAlignment`, `mMaxLineCount`, `mOverflowEllipsis`, `mShouldBeProcessed`, `mIsRuby`, `mIsDot`).
   - Flush `set_trueTypeFont`, `SetLabelPosition`, and `MarkAsChanged` in the **outermost `~LayoutChange()`** — **after** native `o_UILabel_set_text` / `o_CustomUILabel_set_text` / `o_CustomUILabel_SetText` / `o_UILabel_ProcessText2` returns (so `CustomUILabel.SetPreinFont()` has already cached/written its stock font) and **after** all mutexes are released.
   - **Atomicity with layout writes:** Before invoking `set_trueTypeFont(desiredFace)` inside `~LayoutChange()` (under `LabelScope guard(label)`), briefly verify/re-assert any applied POD layout fields (in case `SetPreinFont()` or native `set_text` touched `mFontSize`/`mOverflow`). Because NGUI's `UILabel.set_trueTypeFont` synchronously runs `ProcessAndRequest()` + `base.MarkAsChanged()` using those already-written layout fields, font and layout commit atomically in the exact same frame with zero stale-layout flash and zero deadlock risk if `Font.textureRebuilt` → `UILabel.OnFontChanged` re-enters another label on the same thread.
   - **Deferral during panel/fill traversal:** When `t_inOnFillDepth > 0 || t_inPanelLateUpdateDepth > 0`, `~LayoutChange()` never calls `set_trueTypeFont` / `MarkAsChanged` / `SetLabelPosition` inline; it enqueues `(label, cachedPtr)` into a deduplicated `g_pendingFlush` list drained outside `o_UIPanel_LateUpdate` with zero locks held.
3. **`OnDisable` is non-destructive:** `Hook_UILabel_OnDisable` does **not** call `ReleaseDetailRow`, restore layout, restore fonts, or erase live `g_trackedLabels` entries. It only prunes dead entries (`!metadata::GetUnityCachedPtr(self)`). Skill & Monster wrappers already clean up detail rows explicitly via `ReleaseDetailRow` on plate reuse, new open, or `RestoreNative()`.
4. **Global composite font coverage:** When `enable_custom_font` is true and a verified `composite-v1` font is loaded, apply `named (text_settings) → base (font_base.unity3d) → origTrueTypeFont` based on `CoversLabel(face, text)` to **all** eligible direct-TTF labels (`mFont == null`, `mMaterial == null`, `!mIsRuby`, `!mIsDot`) across JP, EN, mixed, numbers, and story — independent of translation status. Keep `mFont != null` labels completely native.
5. **Fix `utf::ContainsJapanese` directly (Kana/Kanji only, zero footgun duplication):** Audit of all 10 runtime call sites (`skill_detail_hook.cpp`, `ui_hook.cpp`, `translation_store.cpp`, `db_hook.cpp`, `mod_ui_regex.cpp`) plus the full `PriconneRe-TL` regex corpus (`0` regex rules contain `U+3000..U+303F` without Kana/Kanji) proved that **not a single call site wants CJK punctuation (`【】`, `『』`, `「」`, `・`, `　`) treated as Japanese**. Removing `0x3000..0x303F` directly from `utf::ContainsJapanese` fixes every site uniformly (including preventing `translation_store.cpp:917` from hard-joining English lines containing `【】` without spaces and preventing missing-string dumps of English `【CHAIN】` strings) without leaving a dual-function footgun.
6. **Cold-open inactive Monster safety in `CommitDetailRow`:** `837f789` live Android 15 logs proved NGUI's `get_printedSize()` runs `ProcessText` synchronously even on cold-open inactive Monster plates (`final=20, ngui=492.0`). Removing the `ActiveLabel(label)` rejection gate fixes cold-open Monster immediately; additionally, keeping `ActiveLabel(label)` solely as a **post-probe classifier** (if `!ActiveLabel(label)` and NGUI ever leaves `mShouldBeProcessed == true` or `finalSize <= 0`, keep `mShouldBeProcessed = true` and defer verification to `Hook_UILabel_ProcessText2` on `OnEnable` instead of falsely triggering `bindings.failed = true` → `RestoreNative()`) guarantees zero false rollbacks on future inactive dialogs.
7. **Preserve working MasterDB isolation:** Do not alter `skill_action.19` / `labyrinth_skill_action_replace.19` isolation in `master.py`, `validator.py`, or `translation_store.cpp`.

---

## 4. Proposed Changes

### Component 1 — Unicode Kana/Kanji Classification (`runtime/src/core/`)

#### [MODIFY] `runtime/src/core/utf.h` & `runtime/src/core/utf.cpp`
- Remove `(ch >= 0x3000 && ch <= 0x303F)` (CJK Symbols and Punctuation: `　`, `、`, `。`, `「」`, `『』`, `【】`, `・`) from `utf::ContainsJapanese` and add CJK Extension A (`0x3400–0x4DBF`) alongside Hiragana (`0x3040–0x309F`), Katakana (`0x30A0–0x30FF`), CJK Unified Ideographs (`0x4E00–0x9FFF`), and Halfwidth Katakana (`0xFF66–0xFF9F`).
- Document in `utf.h` that `ContainsJapanese` checks Kana/Kanji only and intentionally excludes CJK punctuation so English translations carrying `【CHAIN】` / `『...』` are never misclassified as untranslated Japanese.
- **Full 10-site scope audit:**
  - `skill_detail_hook.cpp:539, 540, 672` → fixed automatically (`A Sky Full of Stars` + any `【...】` effect text now wrap identically to `Frost Fang`).
  - `ui_hook.cpp:709, 1268, 1319, 1367` → fixed automatically (no wasted regex/fallback scans or missing-string dumps on English strings with `【】`/`『』`; exact `TranslateUIPath` still runs before `hasJp` for any pure-symbol path override).
  - `translation_store.cpp:917` → fixed automatically (hard-wrapped line joiner will not glue English lines containing `【】` without spaces).
  - `db_hook.cpp:285` & `mod_ui_regex.cpp:210, 267` → fixed automatically (verified `0` regex rules in `PriconneRe-TL` lack Kana/Kanji).
  - `monster_probe.cpp` → does not call `ContainsJapanese` (uses `IsMonsterTranslation` provenance directly).

---

### Component 2 — Unified Font + Layout Lifecycle (`runtime/src/hooks/ui_hook.{h,cpp}`)

#### [MODIFY] `runtime/src/hooks/ui_hook.h` & `runtime/src/hooks/ui_hook.cpp`
1. **Collapse 4 state machines into 1 (`g_trackedLabels` + `g_storyLabelStates`) & purge all stray `e4d2148` code:**
   - Delete `Watch`, `watches`, `rotation`, `SameWatch`, `Forget`, `Observe`, `SetterScope`, `PanelCursor`, `panels`, `ScanPanel`, `TickFonts`, `committedRows`, `panelWidgets`, `widgetType`, `labelType`, `frameCount`, and `#include <list>`.
   - Extend `TrackedLabelInfo` (shared by both `g_trackedLabels` and `g_storyLabelStates`) with:
     - `SavedRef stockFont`, `SavedRef appliedFont`
     - `unsigned appliedFontGen = 0`
     - `bool isTranslated = false` (or derived from `provenance != "stock"` / story membership)
   - Capture `stockFont` lazily from `Direct(label)` when `!unity::fonts::IsCustom(face)`; if the game later assigns a different non-custom TTF, update `stockFont` cleanly. Never treat a custom font pointer as `stockFont`.
2. **Fix `IsDetailRow` (`ui_hook.cpp:289–293`):**
   ```cpp
   bool IsDetailRow(Il2CppObject* label, std::string_view path) {
       if (skill::IsDetailLabel(label)) return true;
       const bool isDetailLeaf = path.size() >= 12 &&
                                 path.compare(path.size() - 12, 12, "/DetailLabel") == 0;
       return isDetailLeaf &&
              (path.find("PartsUnitSkillDetailTextPlate/") != path.npos ||
               path.find("PartsMonsterDetailTextPlate/") != path.npos);
   }
   ```
   - `PartsUnitSkillDetailTextPlate/TitleLabel` (`◆説明`, `◆スキル効果`) is **never** blocked → translates immediately to `◆ Desc.` / `◆ Skill effect` and receives global composite font.
3. **Lock-free outer-boundary `LayoutChange` + `OnFill` / `LateUpdate` / UV-rebuild guards:**
   - Extend `LayoutChange` with `bool rebindFont = false;` (plus `LayoutChange::RequestFont(lbl)`), propagating `dirty`, `rebindFont`, and `offsets` to the outermost `LayoutChange` frame on the thread stack.
   - Hook `UILabel.OnFill(verts, uvs, cols)` (sets `t_inOnFillDepth`), scope `o_UIPanel_LateUpdate` with `t_inPanelLateUpdateDepth`, and optionally hook `UIWidget.UpdateGeometry(int)` + `UILabel.OnFontChanged(Font)` (using metadata-resolved `UIWidget.mChanged`, gracefully skipped if unresolved) so dynamic font atlas rebuilds re-mark `mChanged = true` and enqueue a flush.
   - Inside `~LayoutChange()` (outermost frame only, **zero mutexes held**, after native `set_text`/`SetText`/`ProcessText2` and `SetPreinFont()` have finished):
     - If `t_inOnFillDepth > 0 || t_inPanelLateUpdateDepth > 0`: enqueue `(label, identity)` into deduplicated `g_pendingFlush` (drained at start/end of `Hook_UIPanel_LateUpdate` when both depths are `0`, with zero mutexes held) and return.
     - Otherwise run `FlushLabelOuter(label, identity, offsets, rebindFont, dirty)`:
       1. Execute queued `offsets`.
       2. If `rebindFont && !unity::fonts::Loading() && unity::fonts::Generation() > 0`:
          - Snapshot needed fields (`hierarchyPath`, `lastAppliedText`, `isTranslated`, `detail`, `stockFont`, `hasAppliedSettings`) under brief lock, then **release the lock**.
          - Verify `identity == GetUnityCachedPtr(label)` and `Supported(label)` (`mFont == null`, direct TTF, `mMaterial == null`, `!mIsRuby`, `!mIsDot`).
          - Resolve `desiredFace`: if `detail` is set, use `detail->face`; else `unity::fonts::Select(rule.font, isTranslated)` (`named → base → stockFont`) checked with `CoversLabel(face, currentText)`.
          - If `Direct(label) != desiredFace`:
            - If `hasAppliedSettings`, briefly re-assert POD layout fields under lock (in case `SetPreinFont` or native `set_text` drifted `mFontSize`/`mOverflow`), release lock.
            - Call `InvokeFace(label, desiredFace)` (`UILabel.set_trueTypeFont`) inside `LabelScope guard(label)` — **lock-free**!
            - Update `stockFont` / `appliedFont` / `appliedFontGen` under brief lock (re-verifying `cachedPtr == identity`).
            - Note: `set_trueTypeFont` synchronously runs `ProcessAndRequest()` + `base.MarkAsChanged()` with our layout already written; if `Direct(label)` was already `desiredFace` and `dirty` is true, call `MarkChanged(label)` inside `LabelScope guard(label)`.
4. **Fix `Hook_UILabel_OnDisable` & `ReleaseDetailRow`:**
   - Remove `ReleaseDetailRow(self)` from `Hook_UILabel_OnDisable`. `OnDisable` only prunes `g_trackedLabels` if `!metadata::GetUnityCachedPtr(self)` and forwards `o_UILabel_OnDisable`.
   - Restrict `ReleaseDetailRow(label)` so it **ONLY** restores layout + `stockFont` and erases when `info.detail.has_value()` — **never** touches ordinary UI labels! Perform `RestoreLayout` and `InvokeFace(label, stock)` **outside `g_trackedMutex`** after extracting the detail entry.
5. **Self-healing `Hook_UILabel_ProcessText2`:**
   - If `LabelScope::Guarded(self)` → forward `o_UILabel_ProcessText2` directly.
   - Otherwise open `LayoutChange changes(self)`:
     - Check if `self` has a live `info.detail` entry in `g_trackedLabels` whose `lastAppliedText == currentText` and `detail->generation == unity::fonts::Generation()`:
       - Re-apply `info.detail->setting` POD fields if drifted and set `changes.rebindFont = true` if `Direct(self) != info.detail->face`.
       - Call `o_UILabel_ProcessText2`, check for post-call drift, and let `~LayoutChange()` flush lock-free. Do NOT fall through to `EvaluateLabelText`.
     - For ordinary/story labels: run `EvaluateLabelText` / `ApplyStoryLabelSettings` before `o_UILabel_ProcessText2`, request `changes.rebindFont = true` when font generation/face mismatches, and re-assert drifted layout/font after `o_UILabel_ProcessText2`.
6. **One-shot boot & reload catch-up in `Hook_UIPanel_LateUpdate`:**
   - Call `metadata::TickVersion()`, `unity::fonts::EnsureLoaded()`, and drain `g_pendingFlush` outside `o_UIPanel_LateUpdate`.
   - Track `lastSweptGen`. **Only when `fonts::Generation()` changes** (e.g. `0 → 1` after async font load, or config toggle): snapshot live `{label, cachedPtr}` pairs from `g_trackedLabels` and `g_storyLabelStates` under lock, release the lock, and call `FlushLabelOuter` on each alive label. Once complete, **zero per-frame scanning overhead**.
7. **Cold-open-safe `CommitDetailRow` (lock-free, unified table):**
   - **Remove `ActiveLabel(label)` as a rejection gate.** Keep `activeEnabled` optional and use it ONLY post-`get_printedSize()`:
     - Run `BindFace` (`set_trueTypeFont`), `ApplyTextSettingsToLabel`, `MarkChanged`, and `get_printedSize()` outside `g_trackedMutex` (storing/updating `g_trackedLabels[label]` under brief locks only).
     - Unconditionally verify all written state (`Direct(label) == style.face`, `mFontSize == rule.fontSize`, `mWidth == rule.width`, `mOverflow == rule.overflow`, `mHeight == rule.height`, `maxLineCount == 1`, `alignment == rule.alignment`, `!overflowEllipsis`, spacing, `localPosition.y == ownedY`). If any written field failed to stick, fail & rollback.
     - Read `get_printedSize()`, `mShouldBeProcessed`, and `mFinalFontSize`:
       - If `!shouldBeProcessed && finalSize > 0` (the normal path for BOTH active Skill labels AND cold-open Monster labels as proven by `837f789`'s `final=20, ngui=492.0`): return `{finalSize, printedWidth, false}`.
       - If `!ActiveLabel(label)` and NGUI deferred processing (`shouldBeProcessed == true || finalSize <= 0`): set `mShouldBeProcessed = true` (so `Hook_UILabel_ProcessText2` renders & self-heals upon `OnEnable`), log a bounded `[Detail] inactive-defer` debug message, and return `{style.setting.fontSize, 0.0f, false}` — **do NOT trip `bindings.failed = true` → `RestoreNative()`**!
       - If `ActiveLabel(label)` is true and `shouldBeProcessed` remained true or `finalSize <= 0`: treat as a real failure and rollback.
   - Make `CanPositionRows()` no longer require `activeEnabled` (optional metadata).
8. **Extend debug `LayoutTrace` (`ui_hook.cpp:1109–1114`):**
   - Add a 4th trace bucket for `PartsFooter/` and `BottomRightAnchor/` so Android QA logs directly confirm `Nunito-ExtraBold` binding on footer and Home right-anchor labels.

---

### Component 3 — Skill Details & Monster Details Wrappers

#### [MODIFY] `runtime/src/hooks/skill_detail_hook.cpp`
- No signature changes needed once `utf::ContainsJapanese` itself excludes `U+3000..U+303F` (lines 539, 540, and 672 all gain exact Kana/Kanji semantics automatically).
- Keep `ScopedConstTextSuppression`, `UsableWidth`/`FitWidth`, `17px` default size, `firstSplit`/`description`/`nativeRows` retry retention, and `SkillProbe` intact.

#### [MODIFY] `runtime/src/hooks/monster_probe.cpp`
- Add bounded `Trace(reason)` debug logging (matching `skill_detail_hook.cpp`) on every early return in `Reflow()` and `RowPlan::Prepare()` (`truncated`, `no-sample`, `bad-pitch`, `no-translated`, `no-installed-field`, `prepare-failed`, `commit-failed`, `rollback`) so Monster Details can never fail silently again.
- Keep `SetText` → `CommitDetailRow` (now succeeding on cold-open inactive Monster dialogs!) → `EmitDetailProbe("Monster", ...)`.

---

### Component 4 — PC-Matched `►` (`U+25BA`) Arrow Calibration

#### [MODIFY] `compiler/eris_compiler/builders/composite_font.py`
- Update `_calibrate_arrow_glyph` (lines 259–285) and its caller in `merge_composite_ttf` (lines 461–471):
  - Instead of scaling `Noto Sans Symbols 2`'s elongated `U+25BA` (`w/h = 1.918`) up to `0.85 × cap_height` (`w = 1149, adv = 1269`), source the clean equilateral right triangle `▶` (`U+25B6`, `w/h = 0.866`) from `sym_font` (falling back to `jp_font` `U+25B6` if ever absent).
  - Scale `y` to **`target_h = 0.68 * cap_height`** (`≈ 480` units in 1000 upem) and `x` to **`target_w = 0.95 * target_h`** (`≈ 456` units, aspect ratio `0.95`, matching Windows `Arial` `1.00` / `MS Gothic` `0.94`).
  - Center vertically at **`0.48 * cap_height`** (optical center of uppercase/lowercase mix) with balanced sidebearings `lsb = max(50, round(space_adv * 0.30))`, giving `adv ≈ 620–660` (~0.64 em — compact, crisp, and optically harmonious with `Nunito-Bold` at both 17px and 20px).
  - Keep `REQUIRED_CODEPOINTS`, locked Nunito vertical metrics, deterministic timestamps, and ExtraBold compact subset unchanged.

---

### Component 5 — Preserved Components (Explicitly Untouched)
- `compiler/eris_compiler/builders/master.py` (`skill_action.19` & `labyrinth_skill_action_replace.19` isolation)
- `compiler/eris_compiler/validator.py` (protected action-cell validation)
- `runtime/src/data/translation_store.cpp` (runtime `skill_action.19` & `labyrinth_skill_action_replace.19` skip)
- `runtime/src/data/text_settings.cpp` (`FitTranslatedLabel` and `StripTransitionNodes` canonical transition matching — already proven on `837f789`)
- `runtime/src/unity/font_manager.{h,cpp}` (keep composite `coverage.json` loading, `android_fonts.sha256`, `Select`, `CoversLabel`, and `Generation()`)

---

## 5. Review Feedback Resolution & Approval Status

> [!NOTE]
> **Approved Core Decisions:**
> 1. Reset `ui_hook.cpp` to a single `g_trackedLabels` table with non-destructive `OnDisable` (removing `watches`/`rotation`/`panels`/`TickFonts` and `committedRows`).
> 2. Calibrate `►` (`U+25BA`) from `U+25B6` to `0.95:1` / `0.68×` cap-height.
> 3. Retain Eris's 24px-slot wrapped-list model for Skill and Monster Details.

> [!IMPORTANT]
> **Rev 2 Resolutions to Review Concerns (Confirm Ready to Implement — Stop-After-Coding Handoff):**
> 1. **Lock-free boundary & `SetPreinFont` ordering:** Valid catch — `set_trueTypeFont`, `MarkAsChanged`, and `SetLabelPosition` are **never** called under `g_trackedMutex` / `g_storyLabelsMutex`. All three flush in the outermost `~LayoutChange()` **after** native `o_CustomUILabel_set_text` / `SetText` (and `SetPreinFont`) return, re-asserting any drifted POD layout fields immediately before `set_trueTypeFont` so font + layout commit atomically, and deferring to `g_pendingFlush` if `t_inOnFillDepth > 0 || t_inPanelLateUpdateDepth > 0`.
> 2. **Cold-open inactive Monster `get_printedSize()`:** Verified against `837f789` live Android 15 logs (`final=20, ngui=492.0` on cold open). Removing `ActiveLabel(label)` as a rejection gate fixes cold-open Monster immediately, and keeping `ActiveLabel(label)` strictly as a post-probe classifier prevents any future inactive deferral (`shouldBeProcessed == true || finalSize <= 0` while `!ActiveLabel`) from tripping `RestoreNative()`.
> 3. **`ContainsJapanese` scope & zero dead code:** Push-back/simplification — audited all 10 runtime call sites and the entire `PriconneRe-TL` regex corpus (`0` CJK-punct-only regex rules). Fixing `utf::ContainsJapanese` directly (dropping `0x3000..0x303F`) resolves every site (`skill_detail_hook.cpp`, `ui_hook.cpp`, `translation_store.cpp:917`, `db_hook.cpp`, `mod_ui_regex.cpp`) with zero dual-API footgun. All unused `e4d2148` font/watch/panel symbols (`Watch`, `watches`, `rotation`, `PanelCursor`, `panels`, `ScanPanel`, `TickFonts`, `SetterScope`, `committedRows`, `panelWidgets`, `widgetType`, `labelType`, `frameCount`, `<list>`) are completely removed.

---

## 6. Verification Plan

### Automated Tests (Testing & Chores Owner — Post Stop-After-Coding Handoff)
1. **Runtime host CTest (`cmake -S runtime -B build-test -DERIS_BUILD_TESTS=ON && cmake --build build-test && ctest --test-dir build-test --output-on-failure`):**
   - Extend `runtime/tests/test_utf_and_text.cpp` and `runtime/tests/test_skill_detail.cpp` to verify `utf::ContainsJapanese`: returns `false` for `"Deals massive physical damage... 【CHAIN】 ..."`, `"『Title』"`, and `"・"`, returns `true` for actual Hiragana/Katakana/Kanji; verify `skill::Wrap` wraps `A Sky Full of Stars` (`【CHAIN】`) on word boundaries without mid-word breaks.
   - Verify existing `test_monster_detail.cpp` (`FitTranslatedLabel` preserves `ResizeFreely`, shrinks `ClampContent`) and `test_translation_store.cpp` (`skill_action.19` / `labyrinth_skill_action_replace.19` isolation + `WidgetOff`/`ViewSlideIn_*` canonical matching) continue to pass.
2. **Compiler pytest (`pytest compiler/tests -v`):**
   - Extend `compiler/tests/test_unityfs_and_assets.py` to assert the calibrated `U+25BA` glyph in rebuilt `composite-v1` bundles has `0.80 <= w/h <= 1.15` and `0.60 <= h/cap <= 0.78` (catching any future elongation regression).
   - Verify `test_xunity_ui_and_credits.py` and `test_packager_and_validate.py` continue to pass (`skill_action.19` / `labyrinth_skill_action_replace.19` exclusion intact).
3. **Real-corpus composite rebuild & validation:**
   - Rebuild `composite-v1` bundles (`font_base.unity3d`, `font_nunitoextrabold.unity3d`, `coverage.json`, `android_fonts.sha256`) with `--fetch-font-donors` and validate via `validate-pack --verify-font-objects`.

### Live Android 15 Verification (MuMu #0, Cold Start, Clean Crash Buffer)
1. **Skill Details (without scrolling first, then scrolled):**
   - **Nea — Slimy Darling♡:** `◆ Desc.` and `◆ Skill effect` in English; 12-line description at 17px `w=538` `Nunito-Bold`, 8 English effect rows, 3s invincibility, zero Miyako leak (`effect-hit count=358`).
   - **Sheffy — Frost Fang:** `◆ Desc.` and `◆ Skill effect` in English; immediately 17px `w=538` `Nunito-Bold` on open (no scrolling required), zero right-edge clipping in description or effects.
   - **Sheffy — Snowstep++:** 0.465s cast time + 9 English effect rows, clean alignment.
   - **Muimi — True Ruin: Spiresbane Blade:** immediately 17px `w=538` `Nunito-Bold`, full `(180s)` visible with zero clipping.
   - **Character with `【CHAIN】` (`A Sky Full of Stars`):** wraps cleanly on word boundaries through the exact same pipeline as `Frost Fang` (zero 22-char mid-word chopping).
2. **Monster Details (`Christmas Troublemaker Girl` + Event Boss screen):**
   - Emits `[SkillProbe] tag=Monster` with `face=Nunito-Bold, written=20, final=20, w=538, overflow=1`; clean word wrapping, balanced `►` arrows, zero mid-word splits.
   - Modal `Weakness` badge displays full `"Weakness"` (no `"Wea"` clipping).
3. **Global UI & Auto-Resize:**
   - **Characters element tabs:** full `Fire`, `Water`, `Wind`, `Light`, `Dark` cleanly fitted across `WidgetOff → ViewSlideIn_R` transitions.
   - **Shop tabs:** full `Normal`, `Bonus`, and inner `PartsCommonTab` (`ResizeFreely`) intact.
   - **`Chara Details` Nea `introduce` box:** full-width 4 lines matching `837f789`.
   - **Footer / Home `BottomRightAnchor`:** `[Layout]` debug trace confirms `Nunito-ExtraBold` binding.
4. **Arrow `►` Visual Check:** crisp, compact, balanced proportion matching PC across both 17px Skill and 20px Monster rows.
5. **Stability:** zero crashes, zero main-thread deadlocks on font texture rebuilds, clean logcat crash buffer, config restored byte-for-byte.
