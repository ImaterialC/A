# PriconneUILabelFixup — Component 1 Implementation & Live Verification Handoff

- **Date:** 2027-01-02 (WIB)
- **Approved Plan:** [2027-01-02_PriconneUILabelTextFixup_Upstream_Wrap_Truncate_Color_Plan.md](https://github.com/ImaterialC/A/blob/f16085c95b068c96161432b4fd97d573cd3f2eab/XUAT-for-Priconne/Plans/2027-01-02_PriconneUILabelTextFixup_Upstream_Wrap_Truncate_Color_Plan.md) (`f16085c9`)
- **Workspace:** `D:\XUAT-for-Priconne` (branch `priconne/sandbox`, uncommitted new files only; `D:\Eris` and `C:\[Gacha]\PriconneRe-TL` untouched)
- **Build Artifact:** `D:\XUAT-for-Priconne\src\PriconneUILabelFixup\bin\Release\net6.0\PriconneUILabelFixup.dll`
  - **Size:** `35,328 B`
  - **SHA-256:** `83810DED33A59D384D7F5C5A3CAC7D94E14B6E730921081FA3261A42C0E41AC1`

---

## Summary of Implementation

Implemented standalone BepInEx 6 (IL2CPP, `net6.0`) plugin `PriconneUILabelFixup` with zero compile-time `Assembly-CSharp.dll` or `XUnity.AutoTranslator.Plugin.Core.dll` references, zero private XUAT reflection, passive coexistence with untouched `PriconneTLFixup.dll` (`1.7.0`), `PriconneSkillTLFixup.dll` (`1.3.0`), and `PriconneBossDescFixup` Rev 4, and safe default `Mode = Disabled`:

1. **Pure Depth-Balanced Color-Tag Peeler & Lookup State Machine (`src/PriconneUILabelFixup/ColorTagWrapper.cs`):**
   - `PeelOuter` iteratively strips uniform outer `[RRGGBB]...[-]`, `[RRGGBB,RRGGBB]...[-]`, double wraps (`[3C404E][3C404E]...[-][-]`), and unclosed uniform prefixes (`[3C404E]...`) while correctly handling nested inner tags (`[FF7C4E,D62146]【上書き不可】[-]`) and refusing segmented multi-color strings (`[3C404E]合計[-][FFBB00,CE4F00]5,000,000[-][3C404E]マナ[-]`).
   - `Rewrap` restores peeled layers idempotently without double-wrapping if the translation already carries the outermost color tag (case-insensitive).
   - `TryCollapseSingleNewlines` collapses runtime single-line breaks (covering `[` and `※` lines skipped by `PriconneSkillTLFixup`) while protecting `\n\n` / whitespace-only blank-line paragraph breaks.
   - `ResolveCandidate` implements `ExactFirst` (default) and `PeeledFirst` lookup order with identity-return and `{{` untemplated-token guards.
2. **Upstream Kinsoku / Truncation Bypass (`src/PriconneUILabelFixup/KinsokuBypass.cs`):**
   - Hooks `Elements.TextUtil.CorrectIllegalCharactersForUILabel(CustomUILabel, string)` (observe-only in `Observe` mode; returns `_sourceText` unmodified in `Active` mode).
   - Belt-and-suspenders `Elements.CustomUILabel.set_text(string)` Prefix/Finalizer scope registers eligible ellipsis labels before temporarily clearing `isCorrectIllegalCharacters` (resilient if a future IL2CPP build inlines `CorrectIllegalCharactersForUILabel`).
   - Excludes `PartsMonsterDetailTextPlate` / `PartsDialogMonsterDetail` hierarchies to stay completely isolated from `PriconneBossDescFixup` Rev 4.
3. **Public-API XUAT Lookup Bridge (`src/PriconneUILabelFixup/TranslationLookupBridge.cs`):**
   - Binds strictly public `AutoTranslator.Default` (`ITranslator.RegisterOnTranslatingCallback`, `ITranslator.TryTranslate(string, out string)`, and `ComponentTranslationContext.{Component, OriginalText, OverrideTranslatedText}`) using one-time compiled `Expression` delegates.
   - Verified against shipped `XUnity.AutoTranslator.Plugin.Core.dll` (`5.6.1.0`) IL: `TryTranslate` invokes `TextCache.TryGetTranslation` and `TranslateByParserResult(endpoint: null, allowStartTranslateImmediate: false, allowFallback: false)` — **never queues a background MTL job on miss**, so true misses fall through cleanly to native XUAT once.
4. **Reversible Ellipsis Visual Fit (`src/PriconneUILabelFixup/EllipsisFitPolicy.cs`, `EllipsisVisualFit.cs`):**
   - Tracks only eligible `isCorrectIllegalCharacters && mOverflow == ClampContent (1) && mOverflowEllipsis == true` labels (the 11 labels across 6 bundles), keyed by native pointer + `GetInstanceID()` with lazy dead-object pruning.
   - Switches translated text to `ShrinkContent (0)` + `overflowEllipsis = false`, capping `spacingY <= 4` **only** on genuine multi-line boxes (`maxLineCount != 1 && fontSize > 0 && height >= fontSize * 2` — e.g. `414×66`, `fs=19`, `sy=12 → 4`), leaving single-line labels (`478×22` `Label_item_name`, `357×31` `Label_SubEffect`) untouched.
   - Restores original `(mOverflow, mOverflowEllipsis, mSpacingY)` and invokes `UILabel.ProcessText()` on `Alt+T` / JP text.
5. **Plugin Entrypoint, Solution & Unit Tests (`Plugin.cs`, `README.md`, `PriconneUILabelFixup.sln`, `test/PriconneUILabelFixup.Tests/`):**
   - Deferred IL2CPP-safe `UILabelFrameDriver.Update()` startup (matching `PriconneBossDescFixup` Rev 4).
   - 22 xUnit tests covering `ColorTagWrapper` and `EllipsisFitPolicy`.

---

## Notable Edge Cases & Upstream Quirks Verified

- **Shipped XUAT `TryTranslate` untemplating quirk (IL-verified):** In `XUnity.AutoTranslator.Plugin.Core.dll` (`5.6.1.0`, `AutoTranslationPlugin.TryTranslate` `IL_007c..IL_0086`), `TryTranslate` returns cached translations directly without calling `textKey.Untemplate(...)`. While `TemplateAllNumberAway=False` in the live config (`AutoTranslatorConfig.ini:67`), `ColorTagWrapper.TryValidTranslation` defensively rejects any result that introduces `{{` tokens not present in the candidate.
- **No duplicate MTL on miss (IL-verified):** `AutoTranslationPlugin.TryTranslate` passes `endpoint = null` and `allowStartTranslateImmediate = false` to `TranslateByParserResult`, so dictionary misses never enqueue HTTP/Sugoi jobs.
- **Exact-first vs. stale `Caravan_Dishes.txt` shadowing:** Under default `LookupOrder = ExactFirst`, stale manual `[3C404E][FF7C4E,D62146]...[-]` lines in `Caravan/Caravan_Dishes.txt` (lines 115–120, including the 7-hex typo `[FF7C4E,D621466]`) will match before peeled `0_MasterDB/Caravan.txt` until those legacy duplicates are cleaned up post-Gate 2 (or `LookupOrder = PeeledFirst` is tested).

---

## Verification Results

- **Verified:**
  - `dotnet build PriconneUILabelFixup.sln -c Release` → **Succeeded (0 warnings, 0 errors)**.
  - `dotnet test PriconneUILabelFixup.sln -c Release --no-build -v normal` → **22 / 22 Passed** (`.NET 6.0.36`, `2.66s`).
  - Release output directory contains only `PriconneUILabelFixup.dll`, `.pdb`, and `.deps.json` (no leaked interop/XUAT DLLs).
- **Unverified (Requires Live PC Client):**
  - Gate 1 (`Mode = Observe`, `TraceLabels = true`) live log trace.
  - Gate 2 (`Mode = Active`) live Caravan / Shop / Jukebox / Missions / `Alt+T` / `Alt+R` verification.

---

## Live Verification Playbook (Gate 1 → Gate 2)

### Gate 1 — Passive `Observe` Trace (Zero Mutations)
1. Copy `D:\XUAT-for-Priconne\src\PriconneUILabelFixup\bin\Release\net6.0\PriconneUILabelFixup.dll` into `C:\[Gacha]\priconner\BepInEx\plugins\`.
2. Launch once to generate `BepInEx/config/PriconneUILabelFixup.cfg` (or pre-create it) with:
   ```ini
   [General]
   Mode = Observe
   TraceLabels = true
   LookupOrder = ExactFirst
   EnableEllipsisVisualFit = true
   ```
3. Launch the game with untouched `PriconneTLFixup 1.7.0`, `PriconneSkillTLFixup 1.3.0`, and `PriconneBossDescFixup` Rev 4 (`TakeOverVerified`).
4. Open Caravan Dish list, Dish Info, and Dish Override Confirm dialogs.
5. Inspect `BepInEx/LogOutput.log` for `PriconneUILabelFixup`:
   - Confirm `Active (Observe)` with zero hook/install errors.
   - Confirm whether `[3C404E]...[-]` is already present at `CustomUILabel.set_text(corr=1)` and verify `CorrectIllegal.Mutated nl+=True ellip+=True` fires on Mimi (`52023`) / Croce (`52009`).

### Gate 2 — Live `Active` Verification
1. Set `Mode = Active` (keep `TraceLabels = true` for first run, then `false` for normal play) and restart the game.
2. Clear the 2 mutated Caravan entries from `C:\[Gacha]\priconner\BepInEx\Translation\en\Text\_AutoGeneratedTranslations.txt`.
3. Open Caravan Dish list (especially Mimi `52023`, Croce `52009`, Kuuka `52017`, Rei `52043`, Ho-oh `52036`, Ayane & Kurumi `52010`, and dishes with long sub-effects like Louise Marie `52035`):
   - Verify **zero** `[3C404E]...\n...…` entries are written to `_AutoGeneratedTranslations.txt`.
   - Verify Kuuka (`2,000 Miles`) and Rei (`3 Valuable Unidentified Treasures`) translate distinctly with no collision and fit legibly inside `Label_description` (`414×66`) without `…` clipping.
   - Verify single-line `Label_item_name` and `Label_SubEffect` look crisp without spacing distortion.
4. Spot-check `PartsDialogCaravanDishOverrideConfirm` (`[3C404E]` + `[90A0BC]`), `ShopList`, `Jukebox`, `Mission` (`Daily`/`Normal`), `Chara Details` bio, and `Monster Details` (`PriconneBossDescFixup` Rev 4 unaffected).
5. Press `Alt+T` (EN → JP → EN) and `Alt+R` while Caravan Dish list is open; verify clean JP/EN round-trip and `EllipsisFit.Restore` / `EllipsisFit.Apply` behavior.

---

## Handoff

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes:
  - D:\XUAT-for-Priconne\PriconneUILabelFixup.sln
  - D:\XUAT-for-Priconne\src\PriconneUILabelFixup\{PriconneUILabelFixup.csproj, Plugin.cs, ColorTagWrapper.cs, EllipsisFitPolicy.cs, KinsokuBypass.cs, TranslationLookupBridge.cs, EllipsisVisualFit.cs, README.md}
  - D:\XUAT-for-Priconne\test\PriconneUILabelFixup.Tests\{PriconneUILabelFixup.Tests.csproj, ColorTagWrapperTests.cs, EllipsisFitPolicyTests.cs}
- Test Focus:
  - Gate 1 Observe trace confirming [3C404E] entry point & CorrectIllegal.Mutated capture on CaravanDishPlate
  - Gate 2 Active Caravan Dish list (Mimi/Croce/Kuuka/Rei/long sub-effects), Override Confirm ([3C404E]/[90A0BC]), ShopList, Jukebox, Missions, Monster Details coexistence, Alt+T / Alt+R round-trip, and zero duplicate MTL on true misses
- Remaining Chores:
  - Run Gate 1 Observe and Gate 2 Active live tests in PC client
  - Commit `PriconneUILabelFixup` files in `D:\XUAT-for-Priconne` once live-verified
  - Post-Gate 2 cleanup of obsolete `[3C404E]`/`…` workaround lines in `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Caravan\Caravan_Dishes.txt` and `Mission\{Daily,Normal}.txt`
  - Companion `D:\Eris` PR for `translation_store.cpp:915` & `1122` (tracked separately)
```
