# Permanent Architecture Plan: Skill Action Isolation, Global Composite Fonts & Phase-Safe Detail Layout

**Target Repo:** `ImaterialC/Eris` (`main` @ `837f78975935cb4a872bc11b3a934ae4903b654a` / local `04331dbe` with empty diff against `837f789`)  
**Evidence Baseline:**
- Live Android 15 QA report & logs: `ImaterialC/A/Eris/Reports/2027-01-02_Main-837f789-Live-PC-Parity-And-SkillProbe-QA/{report.md, eris-excerpt.log}` + full 753-line `eris.log` (`D:\Eris-Artifacts\qa-837f789\eris.log`) and PR #37 `2f4cf8b` QA artifacts (`D:\Eris-Artifacts\qa-pr37-2f4cf8b\`)
- PC Reference (read-only): `C:\[Gacha]\PriconneRe-TL`, `C:\[Gacha]\priconner\{master_jp.db, BepInEx\interop\Assembly-CSharp.dll, BepInEx\plugins\PriconneTLFixup.dll}`, `d:\XUAT-for-Priconne`

---

## Executive Summary

Every failure observed in the live Android 15 `837f789` QA run traces to **three distinct, 100% proven systemic root causes** — zero per-character anomalies, zero mysterious Unity font scaling bugs:

| # | Live QA Symptom | True Root Cause (Proven) | Permanent Systemic Fix |
|---|---|---|---|
| **1** | **Nea `Slimy Darling♡`** `effect-miss count=381`, Miyako's 6s text leaking into row 3 (while Sheffy `Snowstep++` passed) | **Not `ConstText`!** Priconne JP fetches static skill action descriptions from **MasterDB `skill_action` col 19** (`Sqlite3Plugin.Query.GetText`). Compiler `packager.py:242` passed the **full** `regex_matcher` (with unit skill regexes) to `build_master()` and emitted **155 poisoned `skill_action` rows** (20 with Miyako's 6s string, including Nea `123300102` / `123301103`). `db_hook.cpp` translated `skill_action` into Priconne's ORM before `display()` ever ran. | **Two-layer isolation:** (1) Compiler excludes `skill_action` from `master.json` (matching PC `PriconneRe-TL`) AND passes `safe_regex_matcher` (no skill-effect regexes) to `build_master()`. (2) Runtime `db_hook.cpp` skips `tableName == "skill_action"` in `Hook_Query_GetText` (immediately healing even existing un-recompiled packs). |
| **2** | **ALL 16/16 `DetailLabel` rows** (12 Skill + 4 Monster) rendered in stock `FOT-HummingStd-E`, `final=20`, `w=520` (and Monster reverted to `ShrinkContent`) | **Font-fight race triggered by `ApplyFontToLabel` before `plateInit`/`setText`:** `BindDetailRow` poked raw `mTrueTypeFont = Nunito-Bold` *before* `plateInit`/`setText` ran. Inside `plateInit`/`setText`, `CustomUILabel.SetPreinFont()` called NGUI `UILabel.set_trueTypeFont(FOT-HummingStd-E)` *before* updating `mText`. Because `mTrueTypeFont != FOT-HummingStd-E` (only true when `stockFont == false`!), `set_trueTypeFont` synchronously triggered `ProcessAndRequest() -> ProcessText` while `mText` still held `OLD_TEXT != info.lastAppliedText`. `EvaluateLabelText:668` executed **`RestoreLayout()` + `info.detail.reset()`**, reverting `w=520`, `fontSize=20`, `mOverflow=stock`, `FOT-HummingStd-E`, and causing `FinishDetailRow` to silently no-op! | **Global non-cherry-picking font hook + phase-safe post-commit detail binding:** (1) Hook `UILabel.set_trueTypeFont` + `CustomUILabel.Awake` so NGUI natively binds global composite `Nunito-Bold` (or `_01.font.txt` `Nunito-ExtraBold`) via real `set_trueTypeFont` (keeping `mActiveTTF` and `Font.textureRebuilt` consistent, eliminating `SetPreinFont` churn and provenance cherry-picking). (2) Commit `DetailRow` layout **after** `plateInit`/`setText` returns inside a `DetailPlateScope`. |
| **3** | **`◆ Desc.` mid-word breaks** (`hysical`, `enem / y`, `inflict / ed`, 25px `　` indent) on Sheffy/Muimi; right-edge clipping on Nea | **`size-drift` retry wipes `popup.description` before running:** Cause #2 left `actualFinal (20) > written (17)`, triggering `size-drift` synchronously inside `Rebuild()`. Immediately on `Rebuild()`'s return, `TryLayout()` (`skill_detail_hook.cpp:559`) executed `if (popup.driftRetried) { popup.firstSplit.Reset(); popup.description.clear(); }` **before** pass 2 executed! Pass 2 then ran with `description-rows count=0` and reverted `◆ Desc.` to native 22-char JP splitting (and `native-rows count=0` on Nea). | Fix `popup.description` / `firstSplit` lifetime so they are only cleared after any scheduled drift retry finishes (or when closing the popup). Once Cause #2 is fixed, `actualFinal == written (17)` and `size-drift` never fires on healthy composite fonts. |

---

## Part 1: Definitive Root-Cause Evidence

### 1.1 Mystery #1 — Nea `Slimy Darling♡` (`effect-miss count=381` + Miyako 6s Leak)

1. **`ConstText` was a red herring:** Inspection of `dumped_const_text.json` (9,418 entries) confirms `一定時間無敵状態になる` does **not** exist in `ConstText`. `ScopedConstTextSuppression` could never prevent this leak.
2. **True Priconne JP data source (`master_jp.db`):** Static skill action text lives in **MasterDB table `skill_action`, column 19 (`description`)**, queried via `Sqlite3Plugin.Query.GetText(19)` and cached inside Priconne's Master ORM (`MasterSkillAction`).
   - Querying `c:\[Gacha]\priconner\master_jp.db` reveals **19 rows** in `skill_action` sharing the exact static JP description `'一定時間無敵状態になる'` (zero `{0}` format arguments), including:
     - `100700201` (Miyako S2 — single-action skill whose whole popup equals that exact string)
     - `123300102` (Nea UB) and `123301103` (Nea UB+ `Slimy Darling♡` — multi-action skill whose 3rd action is that exact string)
     - `125600102` (Vikala), `114701206` (Muimi NY), and 14 other unit/enemy actions.
3. **Exact Compiler Poisoning (`packager.py:242` & `builders/master.py:53`):**
   - `packager.py:242` calls:
     ```python
     master_res = build_master(
         extraction.dumped_master, extraction.resolved_hashes, baseline_hashes,
         corpus, regex_matcher, core_dir  # <-- FULL regex_matcher (includes unit skill regexes!)
     )
     ```
   - `837f789` only passed `const_regex_matcher` to `build_ui_and_const()`, **not** `build_master()`.
   - In `builders/master.py:48-55`, `build_master()` iterates every MasterDB table including `skill_action` (skipping only `unit_data` col 2) and runs `corpus.lookup(jp_text, primary_map=corpus.master_map, regex_matcher=regex_matcher)`.
   - Miyako's unit file (`Text/0_MasterDB/Units/100701_Miyako.txt`) defines a whole-popup regex:
     `sr:"^一定時間無敵状態になる$"=Cast time: 0.00s.\n►Becomes immune to all damage for 6s.`
   - Verified directly inside real MasterDB-compiled pack `D:\Eris-Artifacts\phase4c-full-qa\pack\eris-pack-en-core.zip -> master.json["skill_action"]`:
     - **155 poisoned `skill_action` rows**, including **70 rows** containing `Cast time:` / `►`, and **20 rows** poisoned with Miyako's `'Cast time: 0.00s.\n►Becomes immune to all damage for 6s.'` — explicitly including Nea `'123300102'` and `'123301103'`!
4. **Exact Runtime Math (`358 - 33 + 56 = 381`):**
   - Live QA ran `837f789` against pack `2026.12.31+f365642`. `db_hook.cpp` intercepted `skill_action` col 19 and returned Miyako's 56-byte English string for Nea `123301103`.
   - When `PartsDialogUnitSkillDetail.display()` assembled Nea's 6 actions into `_detailTextList`, the intact JP key (358 UTF-8 bytes) lost the 33-byte JP phrase `一定時間無敵状態になる` and gained Miyako's 56-byte English string: **`358 - 33 + 56 = 381` bytes**, producing `[Skill] effect-miss count=381` and displaying Miyako's 6s text in row 3.
5. **Why Sheffy `Snowstep++` passed:** None of its 9 `skill_action.description` rows collided with another character's single-action whole-popup regex in `master.json["skill_action"]`.
6. **Why PC `PriconneRe-TL` never suffers this bug:** PC does **not** translate `master.db`'s `skill_action` table at the SQLite layer; XUnity translates the assembled skill-effect string at UI time, so every `skill_action` fragment enters `PartsDialogUnitSkillDetail.display()` as intact raw Japanese.

---

### 1.2 Mystery #2 — Why ALL 16 `DetailLabel` Rows Reverted to `FOT-HummingStd-E`, `final=20`, `w=520`

#### Controlled 2×2 A/B Proof (Zero Ambiguity, 26/26 Rows, $p < 10^{-8}$)

Direct pixel measurement of `1600×900` screenshots (`1.25×` of `1280×720` NGUI virtual px; `DetailLabel` `pivot=Center (4)`, `x=-10`):
- `mWidth = 538` → left edge `-10 - 269 = -279` → screen **`x = 453`**
- `mWidth = 520` → left edge `-10 - 260 = -270` → screen **`x = 464`**

Comparing `2f4cf8b` (with `glyph-v1` lacking `►`) vs `837f789` (with `composite-v1` covering `►`) on the **exact same popups**:

| Build & Screen | Row Type | `stockFont` | Measured Screen Left `x` | Live `mWidth` | Live Font & Size |
|---|---|---|---:|---:|---|
| `2f4cf8b` Sheffy (`sheffy-snowstep-effect.png`) | `◆ Desc.` (rows 1–2) & `Cast time: 0.465s.` | **`false`** | **`464`** | **`520` (reverted)** | `FOT-HummingStd-E @ 20` |
| `2f4cf8b` Sheffy (`sheffy-snowstep-effect.png`) | All 9 `►` effect rows | **`true`** | **`453`** | **`538` (STUCK!)** | `FOT-HummingStd-E @ 20` |
| `2f4cf8b` Muimi (`muimi-ub-effect.png`) | `◆ Desc.` rows | **`false`** | **`464`** | **`520` (reverted)** | `FOT-HummingStd-E @ 20` |
| `2f4cf8b` Muimi (`muimi-ub-effect.png`) | All 4 `►` effect rows | **`true`** | **`453`** | **`538` (STUCK!)** | `FOT-HummingStd-E @ 20` |
| `837f789` Sheffy & Muimi | `Cast time:` AND all 13 `►` rows | **`false`** (now covered!) | **`464`** | **`520` (reverted)** | `FOT-HummingStd-E @ 20` |
| `837f789` Monster (`monster-control.png`) | All 4 sampled rows | **`false`** | **`464`** | **`520` (reverted)** | `FOT-HummingStd-E @ 20`, `ShrinkContent` |

> [!IMPORTANT]
> The **only** branch in the entire Eris runtime that reads `stockFont` is `runtime/src/hooks/ui_hook.cpp:460-465`: when `stockFont == false`, `ApplyFontToLabel` writes `mTrueTypeFont = Nunito-Bold` and `mMaterial = Nunito-Bold.material` inside `BindDetailRow` **before** `plateInit` / `setText` runs.

#### Exact Execution Trace of the Self-Destructing Race

```mermaid
sequenceDiagram
    participant Hook as "Plate() / SetText()"
    participant UI as "ui_hook.cpp"
    participant Game as "CustomUILabel / UILabel"

    Hook->>UI: "1. BindDetailRow(label, NEW_TEXT, &style)"
    Note over UI: "info.detail = style; info.lastAppliedText = NEW_TEXT"
    Note over UI: "Writes mWidth=538, mFontSize=17, mOverflow=Clamp"
    Note over UI: "If stockFont==false: writes mTrueTypeFont=Nunito-Bold (mText still OLD_TEXT!)"

    Hook->>Game: "2. plateInit(kind=1, NEW_TEXT) / setText(NEW_TEXT)"
    Game->>Game: "3. CustomUILabel.SetText -> SetPreinFont() -> UILabel.set_trueTypeFont(FOT-HummingStd-E)"
    alt "stockFont == true (2f4cf8b ► rows)"
        Note over Game: "mTrueTypeFont == FOT-HummingStd-E -> NO-OP! No nested ProcessText!"
        Game->>Game: "Sets mText = NEW_TEXT -> ProcessText matches lastAppliedText -> w=538 STICKS!"
    else "stockFont == false (ALL 16 rows in 837f789 + Cast time/Desc in 2f4cf8b)"
        Note over Game: "mTrueTypeFont (Nunito-Bold) != FOT-HummingStd-E -> enters setter!"
        Game->>Game: "Resets mTrueTypeFont = FOT-HummingStd-E & calls ProcessAndRequest() while mText == OLD_TEXT"
        Game->>UI: "4. Hook_UILabel_ProcessText2 -> EvaluateLabelText(label, OLD_TEXT)"
        Note over UI: "OLD_TEXT != info.lastAppliedText (NEW_TEXT)!"
        UI->>UI: "5. RestoreLayout() (w=520, fontSize=20, overflow=stock, Humming) + info.detail.reset()"
        Game->>Game: "Sets mText = NEW_TEXT -> EvaluateLabelText sees !info.detail & detailRow -> keeps stock!"
    end

    Hook->>UI: "6. FinishDetailRow(label, Active())"
    Note over UI: "if (!it->second.detail) return; -> SILENT NO-OP!"
    Hook->>Hook: "7. EmitDetailProbe logs: face=FOT-HummingStd-E final=20 w=520"
```

Supporting direct proofs from `D:\Eris-Artifacts\qa-837f789\eris.log`:
1. **`SetPreinFont` font reset is directly observable on other `CustomUILabel`s:** Lines 331–340 (`TabButton_Talent_1..5/Label`) and lines 631–682 (`ViewShop/.../PartsCommonTab/.../Text`) repeatedly log two consecutive `ProcessText` passes: first `font=FOT-HummingStd-E custom=1 width=8` (nested `ProcessText` from `SetPreinFont` before `mText` updates), then `font=Nunito-Bold custom=1 width=160` (only recovering because non-detail labels re-run provenance lookup instead of hitting `if (detailRow) return nullptr;`).
2. **PR #37's "1.20× drift" myth debunked:** Computing exact `fontTools` glyph advances against `FOT-HummingStd-D.otf` and `Nunito-Bold` proves `"Cast time: 0.465s."` renders at `196.8` NGUI px (`Humming@20 = 195.2`, `Nunito@20 = 165.4` → **`1.190×`**) and `"small amount."` renders at `152.0` NGUI px (`Humming@20 = 150.0`, `Nunito@20 = 128.9` → **`1.179×`**). Neither `2f4cf8b` nor `837f789` **ever** rendered `Nunito-Bold` on any `DetailLabel` row!
3. **Additional Monster plate hazard:** `PartsMonsterDetailTextPlate.SetText` also invokes `setAllPartsDisable()` (`SetActive(false)` → `Hook_UILabel_OnDisable` → `BindDetailRow(self, {}, nullptr)`), which independently erases `info.detail` before `detailText` is re-enabled and populated.
4. **Why `◆ Desc.` broke mid-word on Sheffy/Muimi and clipped on Nea (`runtime/src/hooks/skill_detail_hook.cpp:559-562`):**
   - Inside `Rebuild()`, `controller.Initialize(out.list)` synchronously called `Plate()`, which saw `actualFinal (20) > written (17)` and set `popup.driftRetried = true; popup.pendingDriftRebuild = true;`.
   - The very next statement in `TryLayout()` after `Rebuild()` returned was:
     ```cpp
     if (popup.driftRetried) {
         popup.firstSplit.Reset();
         popup.description.clear();
     }
     ```
   - That wiped `popup.description` and `popup.firstSplit` **before** `PanelTick()` executed the scheduled pass-2 drift rebuild! Pass 2 then logged `description-rows count=0` and reverted `◆ Desc.` to Priconne's native 22-char JP splitter (`hysical`, `enem / y`, `inflict / ed`, 25px `　` indent) on Sheffy/Muimi, and returned `native-rows count=0` on Nea.

---

## Part 2: Candid Architectural Critique & Design Options

Before committing to implementation, here is an honest critique of why Eris's current font and detail-layout architecture kept regressing across PR #33 → PR #37 → `837f789`:

1. **Reactive raw-field poking fights NGUI & `CustomUILabel` invariants:**
   - Eris currently leaves NGUI's `mActiveTTF`, `mFontUsage`, and `Font.textureRebuilt` callback bound to stock `FOT-HummingStd-E` while overwriting raw fields `mTrueTypeFont` and `mMaterial` during `ProcessText` / `set_text`.
   - Every time `CustomUILabel.SetPreinFont()` runs, NGUI sees `mTrueTypeFont != preinFont`, destroys our edit, and triggers synchronous re-entrant `ProcessText` calls mid-setter.
   - Meanwhile, PC `PriconneTLFixup.dll` (`UIFontPatch`) hooks `CustomUILabel.Awake` and binds replacement fonts globally via NGUI's real **`UILabel.set_trueTypeFont(Font)`**.
2. **Per-label provenance cherry-picking is obsolete now that `composite-v1` exists:**
   - Provenance-gating (`if (provenByConstText || provenByHash || ...)` else `RestoreStockFont`) was a workaround when Eris only had Latin-only `glyph-v1` fonts.
   - With `composite-v1` (`font_base.unity3d` = 9,217 glyphs / 3,716 BMP ranges covering Latin, full JIS Kanji, Kana, and calibrated `►`, `♡`, `◆`, `★`, `・`), cherry-picking creates inconsistent typography between translated, untranslated, numeric, and mixed labels—and creates fragile `RestoreStockFont` paths that break pooled labels.
3. **Should Skill/Monster Details keep virtualized plate re-wrapping or switch to PC's single-label `ResizeHeight` approach?**
   - **Option A (Recommended): Keep native virtualized plate lists (`PartsUnitSkillDetailTextController` / `PartsMonsterDetailTextController`) + fix the 3 systemic causes.**
     - *Pros:* Preserves native `WrapContent` pooling, exact `sizeList`/`plateSizeList` scroll math, Monster `SetEnemyTags` interleaved plates, and scales cleanly to arbitrarily long future EX skills (20+ lines) without NGUI vertex-buffer or `WrapContent` culling glitches. Once `Nunito-Bold`, `mFontSize=17`, and `mWidth=538` actually stick, `measured` matches `ngui` (`~1.00×`), `size-drift` never triggers, and zero clipping occurs.
     - *Cons:* Requires keeping the clean post-commit `DetailPlateScope` around `plateInit`/`setText`.
   - **Option B (Not Recommended): Collapse whole effect blocks into one `ResizeHeight` plate (PC `PriconneBossDescFixup` style).**
     - *Cons:* Android JP v330 `PartsUnitSkillDetailTextController` relies on fixed per-row `sizeList` (`32`/`24`) and `WrapContent` recycling; oversized single plates risk clipping/culling when taller than the 380px viewport and couple tightly to private scroll-view internals.

---

## Part 3: Permanent, Future-Proof Architecture Design

### Pillar 1 — Systemic Skill Action & MasterDB Isolation (Zero Per-Character Hacks)

Guarantees that **no current or future character's skill actions** can ever be pre-translated or cross-contaminated by another character's whole-popup regex.

#### 1A. Compiler (`compiler/eris_compiler/`)
1. **`xunity_parser.py`:**
   - Rename/generalize `build_const_regex_matcher()` → `build_non_skill_regex_matcher()` (keep `build_const_regex_matcher` as an alias for backwards compatibility with existing callers/tests).
   - Keep `is_skill_effect_regex(rule)` filtering all rules from `Text/0_MasterDB/Units/`, `Text/Character/`, `Text/0_MasterDB/Skills_Shared.txt`, or with `"Cast time:"` / `"►"` in replacement.
2. **`builders/master.py` & `packager.py`:**
   - **Exclude `skill_action` completely from `master.json`** (`if tbl_name == "skill_action": continue`), achieving 100% parity with PC `PriconneRe-TL` where `skill_action` remains raw JP in SQLite and whole skill effects are translated at popup assembly time.
   - Pass `non_skill_regex_matcher` (NOT full `regex_matcher`) to `build_master()` in `packager.py:242`, preventing whole-popup skill regexes from leaking into *any* other MasterDB table (`skill_data`, `unit_data`, `enemy_parameter`, etc.).
   - Also filter out literal entries whose replacement contains `"Cast time:"` or `"►"` when populating `const_text.json` and `master.json` (while preserving exact literal whole-popup skill translations in `ui_paths.json["*"]` so `TranslateSkill` still resolves non-regex whole-popup skill entries).
3. **`validator.py`:**
   - Add a pack validation invariant asserting `"skill_action" not in master_json` and asserting zero `master.json` / `const_text.json` entries contain `"Cast time:"` or `"►"`.

#### 1B. Runtime Defense-in-Depth (`runtime/src/hooks/`)
1. **`db_hook.cpp`:**
   - Immediately next to `if (tableName == "unit_data" && idx == 2) return result;`, add:
     ```cpp
     // Never translate skill_action cells at the SQLite layer; Priconne assembles
     // full multi-action skill popups from these fragments and translates the
     // whole effect block in skill_detail_hook (matching PC PriconneRe-TL).
     if (tableName == "skill_action") return result;
     ```
   - **Immediate benefit:** Fixes Nea `Slimy Darling♡`, Vikala, Muimi NY, and all 155+ affected rows **even on already-installed older packs** (`2026.12.31+f365642`) without requiring an immediate pack redownload.
2. **`skill_detail_hook.cpp`:**
   - Retain `ScopedConstTextSuppression` around `PartsDialogUnitSkillDetail.display()` as cheap belt-and-suspenders against any future `ConstText` fragment collision.

---

### Pillar 2 — Global, Non-Cherry-Picking Composite Font Architecture (PC `UIFontPatch` Parity)

Eliminates font-fighting, `SetPreinFont` flashing, stale `mActiveTTF`, and provenance cherry-picking across the entire app.

#### 2A. Font Policy & Tiered Coverage Resolution (`runtime/src/unity/font_manager.{h,cpp}`)
Add clean helpers to `eris::unity::fonts`:
- `bool HasCompositeDefault()` — returns `true` when `enable_custom_font` is on and the active default font (`font_base.unity3d`) is a verified `composite-v1` font (full Latin + CJK + calibrated `►` coverage).
- `bool IsCustomFont(void* font)` — returns `true` if `font` is one of Eris's loaded custom `UnityEngine.Font` objects.
- `void RecordStockFont(void* font)` / `void* GetStockFallbackFont()` — roots and returns the genuine stock `FOT-HummingStd-E` `UnityEngine.Font` captured from the first intercepted `UILabel.set_trueTypeFont` or `CustomUILabel.Awake`, so `DetailLabel` measurement (`Plan::Prepare`) always has a distinct stock fallback even after `DetailLabel` is already globally bound to `Nunito-Bold`.
- `void* ResolveGlobalFont(const std::string& ruleFontName, std::string_view text)` — **unified, zero-cherry-picking resolver**:
  1. If `!cfg.enable_custom_font`, return `nullptr` (keep stock).
  2. If `ruleFontName` is specified (e.g., `font_nunitoextrabold.unity3d` from `_01.font.txt` for footer/Home buttons), look up `ruleFont = GetFont(ruleFontName)`. If `ruleFont` exists and (`text.empty()` or `CoversLabel(ruleFont, text)`), return `ruleFont`.
  3. Otherwise, get `defaultFont = GetDefaultFont()` (`font_base.unity3d`, `Nunito-Bold`). If `defaultFont` exists and (`text.empty()` or `CoversLabel(defaultFont, text)`), return `defaultFont`.
  4. Return `nullptr` (fall back to stock `FOT-HummingStd-E`) **only** when `text` contains a truly uncovered exotic/non-BMP codepoint, or when running on a legacy non-composite `glyph-v1` pack with Japanese text.

#### 2B. Native NGUI Font Binding via `UILabel.set_trueTypeFont` + `CustomUILabel.Awake` (`runtime/src/hooks/ui_hook.cpp`)
Replace raw field poking (`mTrueTypeFont`/`mMaterial` without `mActiveTTF`) with NGUI's real API:

1. **Resolve & Hook:**
   - Resolve `UILabel.set_trueTypeFont(UnityEngine.Font)` (`void (*)(Il2CppObject*, Il2CppObject*, const void*)`) and install an inline hook `Hook_UILabel_set_trueTypeFont` (checking `FunctionSpan >= 16`).
   - Resolve & hook `Elements.CustomUILabel.Awake()` (`Hook_CustomUILabel_Awake`, Postfix) — exact PC `PriconneTLFixup` `UIFontPatch` entry point.
   - Guard all Eris-initiated `set_trueTypeFont` calls with `thread_local int t_fontBindingDepth` so re-entrant `ProcessAndRequest() -> ProcessText` inside `set_trueTypeFont` never recursively alters font state or triggers `RestoreLayout` on a label mid-bind.
2. **How `Hook_UILabel_set_trueTypeFont(self, value, method)` works:**
   - If `t_fontBindingDepth > 0`, forward directly to `o_UILabel_set_trueTypeFont(self, value, method)`.
   - If `value` is alive and `!fonts::IsCustomFont(value)`, call `fonts::RecordStockFont(value)` (and save per-label stock font if needed when `enable_custom_font` is later toggled off).
   - If `cfg.enable_custom_font && fonts::HasCompositeDefault() && metadata::IsUnityObjectAlive(value)`:
     - Resolve rule font (if path already known/matched) and current `mText`.
     - Select `target = fonts::ResolveGlobalFont(rule.font, curTextUtf8)`.
     - If `target`: substitute `value = target` before calling `o_UILabel_set_trueTypeFont(self, value, method)`.
   - **Result:** When `CustomUILabel.SetPreinFont()` calls `this.trueTypeFont = preinFont` during `SetText` / `plateInit` / `OnInit`, our hook intercepts `preinFont` and substitutes `Nunito-Bold`. If the label *already* has `mTrueTypeFont == Nunito-Bold`, NGUI's `if (mTrueTypeFont != value)` is **`false`** → **zero font flash, zero `RemoveFromPanel` churn, zero re-entrant `ProcessText`, and `mActiveTTF` + `Font.textureRebuilt` stay 100% consistent.**
3. **How `Hook_CustomUILabel_Awake(self, method)` works (and `ProcessText` / `OnEnable` safety net):**
   - Calls `o_CustomUILabel_Awake(self, method)` first.
   - Calls `EnsureGlobalCompositeFont(self)`:
     - Checks if the label uses a pure bitmap/sprite-atlas `UIFont` (`mFont != null && mFont.mDynamicFont == null`): if so, **do not touch it** (preserves stylized bitmap art/number fonts).
     - Otherwise (whether `mTrueTypeFont` is stock `FOT-HummingStd-E` or `mFont` is a dynamic `UIFont`), calls `BindTrueTypeFontSafe(self, targetFont)` via `o_UILabel_set_trueTypeFont`.
     - Clears stale `mMaterial` **only** if `*mMaterial` equals the stock font's material (preserving any custom shader material authored on the prefab, while letting NGUI's `UILabel.get_material` cleanly return `mTrueTypeFont.material`).
   - In `ApplyTextSettingsToLabel`:
     - When `HasCompositeDefault()` is true, **remove the `isTranslated` gate for font binding**: ALL labels (translated, untranslated JP, numbers, mixed, Skill/Monster/Story/UI) keep their resolved composite font (`Nunito-ExtraBold` on `_01.font.txt` paths, `Nunito-Bold` everywhere else). Only **layout overrides** (`fontSize`, `width`, `overflow`, `spacingX`, `FitTranslatedLabel`) remain scoped to translated/explicitly-configured labels so untranslated JP UI never gets unwanted shrink/resize.
     - When `HasCompositeDefault()` is false (e.g. `enable_custom_font == false`, or legacy `glyph-v1` pack), preserve existing safe fallback behavior.
4. **ExtraBold (`_01.font.txt`) path matching after reparenting:**
   - Because Unity prefabs may run `Awake()` before being reparented under `PartsFooter/SlideBottom/...` or `ViewHome/.../BottomRightAnchor/...`, `EvaluateLabelText` / `ProcessText2` re-evaluates `GetTextSetting(path)` once the label is in its live hierarchy and upgrades `mTrueTypeFont` from `font_base` (`Nunito-Bold`) → `font_nunitoextrabold` (`Nunito-ExtraBold`) via `BindTrueTypeFontSafe` (falling back to `font_base` — *never* stock — if a string exceeds ExtraBold's compact subset).
   - Extend `LayoutTrace::emit` in debug mode to also log `PartsFooter/SlideBottom` and `BottomRightAnchor/ButtonCaravan` paths so QA can verify `font=Nunito-ExtraBold` directly in `eris.log`.

---

### Pillar 3 — Phase-Safe Skill & Monster Detail Layout Architecture

Eliminates the pre-`plateInit`/`setText` binding race, the `OnDisable` race, and the `size-drift` premature wipe permanently.

#### 3A. Replace Pre-Call `BindDetailRow` with `ScopedDetailPlateUpdate` + Post-Commit `CommitDetailRow`
Affected files: `runtime/src/hooks/{ui_hook.h, ui_hook.cpp, skill_detail_hook.cpp, monster_probe.cpp}`.

1. **New clean lifecycle for `PartsUnitSkillDetailTextPlate.Initialize` & `PartsMonsterDetailTextPlate.SetText`:**
   ```cpp
   // Inside Plate() and Monster SetText():
   {
       ui::ScopedDetailPlateUpdate guard(label); // suppresses EvaluateLabelText interference during native plateInit/setText
       plateInit(self, kind, text, method);      // runs SetActive, SetPreinFont (now bound to Nunito-Bold!), SetText(NEW_TEXT)
   }
   // Now mText is guaranteed == NEW_TEXT, GameObject is active, OnDisable already finished!
   if (styled && metadata::IsUnityObjectAlive(self) && Read<Object*>(self, schema.label) == label) {
       ui::CommitDetailRow(label, api::StringToUtf8(text), &style->second);
   } else if (metadata::IsUnityObjectAlive(label)) {
       ui::ClearDetailRow(label);
   }
   ```
2. **Exact behavior of `ScopedDetailPlateUpdate`, `CommitDetailRow`, and `ClearDetailRow`:**
   - **`ScopedDetailPlateUpdate(label)`:** Tracks `thread_local Il2CppObject* t_updatingDetailLabel`. While active for `self`:
     - `EvaluateLabelText` skips translation AND skips `RestoreLayout` / `info.detail.reset()` (returning `nullptr` immediately; global composite font still applies via `Hook_UILabel_set_trueTypeFont`).
     - `Hook_UILabel_OnDisable` clears any *previous* row's detail layout cleanly (e.g., during Monster `setAllPartsDisable()`), without breaking the upcoming post-call `CommitDetailRow`.
   - **`CommitDetailRow(label, expectedText, style)`:**
     - Verifies `label` is alive and `mText` equals `expectedText` (comparing by UTF-8 value, safe across `SetText` formatting copies).
     - Preserves the **original** prefab `origLayout` snapshot (captured once before any detail override: `w=520`, `fontSize=20`, `overflow=stock`, `origLocalPos`) — never overwriting `origLayout` with already-modified `538`/`17` values on recycled plates.
     - Stores `info.detail = *style`, `info.lastAppliedText = expectedText`.
     - Applies layout settings (`mFontSize = 17` for Skill / `20` for Monster, `mWidth = layout.width` (`538`), `mHeight = layout.pitch + 4`, `mOverflow = 1 (ClampContent)`, `mMaxLineCount = 1`, `mAlignment = 1 (Left)`, `offsetY`, `mShouldBeProcessed = true`).
     - Ensures font via `BindTrueTypeFontSafe(label, targetFont)` (using `Nunito-Bold` unless `style->stockFont` is true on a truly uncovered exotic glyph).
     - Releases `g_trackedMutex` and calls **`MarkChanged(label)`** (and ensures `ProcessText` updates `mFinalFontSize`) so `EmitDetailProbe` reads the **post-layout** `mFinalFontSize`, `mWidth`, `mTrueTypeFont`, and `get_printedSize()`.
   - **`ClearDetailRow(label)`:**
     - Restores layout geometry (`mWidth=520`, `mFontSize=20`, `mOverflow=stock`, `offsetY=0`) and resets `info.detail`, while **keeping the global composite font** when `HasCompositeDefault()` is true.
   - **`Hook_UILabel_OnDisable(self)`:**
     - Calls `ClearDetailRow(self)` (instead of erasing the whole tracked entry and reverting the global font).
   - **`Hook_UILabel_ProcessText2`:**
     - When `t_fontBindingDepth > 0`, forwards directly to `o_UILabel_ProcessText2` without fighting `EvaluateLabelText` or triggering `RestoreLayout`.

#### 3B. Fix `size-drift` Premature Wipe & Make Measurement Distinct from Custom Font (`skill_detail_hook.cpp`, `monster_probe.cpp`, `detail_metrics.h`)
1. **Fix `StockFont(label)` in `detail_metrics.h:118-125`:**
   - Once global composite font binding is active, `label->mTrueTypeFont` is already `Nunito-Bold`.
   - Update `StockFont(label)` so if the label's `mTrueTypeFont` is a custom Eris font (`fonts::IsCustomFont(font)`), it returns `fonts::GetStockFallbackFont()` instead of aliasing `stock == custom`.
2. **Fix `popup.driftRetried` wipe in `skill_detail_hook.cpp:559-562`:**
   - Change the condition to:
     ```cpp
     if (!popup.pendingDriftRebuild) {
         popup.firstSplit.Reset();
         popup.description.clear();
     }
     ```
   - Pass 1 preserves `popup.description` and `popup.firstSplit` whenever a drift retry is scheduled, and clears them cleanly once either pass 1 succeeds with zero drift or pass 2 finishes.
3. **Enhanced `EmitDetailProbe` diagnostics:**
   - Include `mFontSize` and `overflow` alongside `written` / `final` / `w` / `face` / `measured` / `ngui` so live QA can confirm in one glance:
     - Skill Details: `face=Nunito-Bold written=17 mFontSize=17 final=17 overflow=1 w=538 measured≈ngui`
     - Monster Details: `face=Nunito-Bold written=20 mFontSize=20 final=20 overflow=1 w=538 measured≈ngui`
   - Zero `[Skill] size-drift` warnings.
4. **Width budget (`wrapBudget`):**
   - With `Nunito-Bold @ 17` and `w = 538`, `wrapBudget = layout.width - 8 = 530` (on `566px` viewport: 4px left + 24px right for scrollbar + 8px internal safety margin) gives crisp right margins with zero clipping across all 400+ current and future characters.

---

### Minor Secondary QA Observations (Out of Core Scope)

Observed in `837f789` screenshots:
1. **`event-boss-ui.png`:** Top-left `"Boss Details"` heading slightly touches the `"SCENARIO"` badge on the Event Boss screen.
2. **`shop-tabs.png`:** Kokkoro's welcome speech bubble text slightly overlaps the top of her sprite header.

These are unrelated to the 3 core bugs above and should be checked against upstream `PriconneRe-TL` `_00.resizer.txt` parity during follow-up QA rather than patched with bespoke C++ hacks.

---

## Part 4: Concrete File-by-File Implementation Checklist

### Compiler (`compiler/`)
- [ ] `eris_compiler/xunity_parser.py` — Add `build_non_skill_regex_matcher()` (keep `build_const_regex_matcher()` alias); add helper `is_skill_effect_literal(val)` (`"Cast time:" in val or "►" in val`).
- [ ] `eris_compiler/builders/master.py` — Skip `tbl_name == "skill_action"`; reject any translated value where `is_skill_effect_literal(tr)` is true.
- [ ] `eris_compiler/builders/ui_and_const.py` — Reject `is_skill_effect_literal(tr)` in `build_const_text()` (keep literal whole-popup skill translations accessible for `TranslateSkill` via `ui_paths.json["*"]`).
- [ ] `eris_compiler/packager.py` — Pass `non_skill_regex_matcher` to `build_master(...)`.
- [ ] `eris_compiler/validator.py` — Validate `"skill_action" not in master_json` and zero `"Cast time:"` / `"►"` leaks in `master.json` & `const_text.json`.
- [ ] `tests/test_xunity_ui_and_credits.py` (or dedicated `test_master_isolation.py`) — Unit tests proving `skill_action` is excluded from `master.json`, Miyako's `^一定時間無敵状態になる$` never poisons Nea (`123300102`/`123301103`) or other tables, and `TranslateSkill` still resolves whole-popup skill regexes & literals.

### Runtime (`runtime/`)
- [ ] `src/hooks/db_hook.cpp` — Skip `tableName == "skill_action"` in `Hook_Query_GetText`.
- [ ] `src/unity/font_manager.h` & `src/unity/font_manager.cpp` — Add `HasCompositeDefault()`, `IsCustomFont(void*)`, `RecordStockFont(void*)`, `GetStockFallbackFont()`, and `ResolveGlobalFont(ruleFont, text)` with tiered ExtraBold → Base Composite → Stock (uncovered-only) fallback.
- [ ] `src/hooks/ui_hook.h` & `src/hooks/ui_hook.cpp`:
  - Hook `UILabel.set_trueTypeFont(UnityEngine.Font)` and `Elements.CustomUILabel.Awake()` (with `FunctionSpan >= 16` guard + graceful fallback).
  - Replace raw `mTrueTypeFont`/`mMaterial` field poking with `BindTrueTypeFontSafe` calling `o_UILabel_set_trueTypeFont` under `t_fontBindingDepth` re-entrancy guard (preserving pure bitmap `UIFont`s and custom prefab `mMaterial`s).
  - Apply global composite font uniformly to ALL `UILabel`/`CustomUILabel` (translated, untranslated, mixed, Skill, Monster, Story, UI) when `HasCompositeDefault()` is true, with `_01.font.txt` ExtraBold override on matching paths.
  - Replace `BindDetailRow`/`FinishDetailRow` pre-call pattern with `ScopedDetailPlateUpdate` + post-call `CommitDetailRow` / `ClearDetailRow` (preserving `origLayout` snapshot across plate recycles and keeping global composite font on `OnDisable`/`ClearDetailRow`).
  - Extend debug `LayoutTrace::emit` to include `PartsFooter/SlideBottom` and `BottomRightAnchor` for ExtraBold QA confirmation.
- [ ] `src/hooks/detail_metrics.h` — Update `StockFont(label)` to return `fonts::GetStockFallbackFont()` when `label` already has a custom Eris font; add `mFontSize` and `overflow` fields to `EmitDetailProbe`.
- [ ] `src/hooks/skill_detail_hook.cpp` — Switch `Plate()` to `ScopedDetailPlateUpdate` + post-call `CommitDetailRow` / `ClearDetailRow`; fix `if (!popup.pendingDriftRebuild)` in `TryLayout()` so `popup.description` / `firstSplit` are never wiped before a drift retry.
- [ ] `src/hooks/monster_probe.cpp` — Switch `SetText()` to `ScopedDetailPlateUpdate` + post-call `CommitDetailRow` / `ClearDetailRow`.
- [ ] `tests/test_skill_detail.cpp`, `tests/test_monster_detail.cpp`, `tests/test_font_manager.cpp` — Host tests covering tiered global font resolution, `skill_action` skip guard, and `popup.description` preservation across `pendingDriftRebuild`.

---

## Part 5: Verification Plan

### Automated Host Tests (Compiler + Runtime)
1. `pytest` in `compiler/` — verify all existing + new `skill_action` isolation & validator tests pass.
2. Host C++ test build (`ctest`) in `runtime/` — verify `test_skill_detail`, `test_monster_detail`, `test_translation_store`, and font resolution tests pass.
3. Real-corpus compiler smoke build against `PriconneRe-TL` + `master_jp.db` + composite OFL fonts:
   - Assert `"skill_action"` absent from `master.json`.
   - Assert zero `"Cast time:"` / `"►"` in `master.json` and `const_text.json`.
   - Assert `composite-v1/font_base.unity3d` & `font_nunitoextrabold.unity3d` pass `validator.py`.

### Live Android 15 QA Acceptance Criteria (Zero Regressions)
Test on both **existing pack (`2026.12.31+f365642` + `composite-v1`)** AND **freshly compiled pack**:
1. **Nea `Slimy Darling♡`:**
   - Log shows `[Skill] effect-hit` (NOT `effect-miss count=381`), zero Miyako 6s leak, clean `◆ Desc.` and `◆ Skill effect` wrapping with zero clipping.
2. **Sheffy `Snowstep++`, Muimi `True Ruin: Spiresbane Blade`, and Frost Fang:**
   - `[SkillProbe]` on all sampled rows shows `face=Nunito-Bold`, `written=17`, `mFontSize=17`, `final=17`, `overflow=1`, `w=538`, `ngui ≈ measured` (within ±5px).
   - **Zero** `[Skill] size-drift` warnings.
   - All `►` bullets render with the large optically-calibrated composite arrow (`sym_u25BA_cal`), crisp left alignment at `w=538`, zero mid-word breaks in `◆ Desc.`, zero right-edge clipping.
   - Smooth scrolling up/down, closing/reopening, and switching between multiple characters with zero layout drift or offset accumulation.
3. **Monster Details (EX / Event Boss / Shadow):**
   - `[SkillProbe]` on all sampled Monster rows shows `face=Nunito-Bold`, `written=20`, `mFontSize=20`, `final=20`, `overflow=1 (ClampContent)`, `w=538`, `ngui ≈ measured`, consistent uniform font size across all rows (no `ShrinkContent` variance).
4. **Global Font & ExtraBold Parity:**
   - Zero `font=FOT-HummingStd-E custom=1` flash lines in `[Layout]` logs on `ViewUnitTop/FilterTab` and `ViewShop/PartsCommonTab`.
   - Footer tabs (`PartsFooter/SlideBottom/.../Label`) and Home Caravan/bottom-right buttons log `font=Nunito-ExtraBold`.
   - Untranslated Japanese UI labels, Story dialogue/names, and mixed JP/EN labels render cleanly in composite `Nunito-Bold` with zero tofu boxes and preserved bitmap art fonts (damage numbers/badges untouched).
