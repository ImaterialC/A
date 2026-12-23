# Temper Review — `PriconneBossDescFixup.dll` Rev 3

- **Date:** 2026-12-23
- **Reviewer:** Lead Web AI (Tier 1)
- **Target Plan:** `ImaterialC/A@a9a4409b1faab3becd8351999ea1198fa04dc626` (`XUAT-for-Priconne/Plans/2026-12-23_PriconneBossDescFixup_Rev3.md`)
- **Verdict:** **`READY WITH 5 TARGETED REVISIONS`** — Core direction is lean and well-grounded (single DLL, XUAT cache winners, 4-hook exact takeover, `Observe` in same build). Tighten five edge cases/coupling points before implementation, then mirror the locked plan into `ImaterialC/XUAT-for-Priconne/docs/plans/`.

## What Looks Solid

- Single-DLL layout (`PriconneBossDescFixup.dll` compiling shared pure sources into `Priconne.BossDesc.Tests`) removes unnecessary companion DLL deployment.
- Following XUAT cache winners (`allowRegex=false`, `allowToken=false`) eliminates the second `.txt` parser, duplicate quarantine, and reload state machine.
- One-shot startup `CONFLICT` check with restart rollback replaces the over-engineered hot-unload restoration loop.
- Keeping raw JP in the game for `Alt+T` and delivering EN via `RegisterOnTranslatingCallback` / `OverrideTranslatedText` preserves toggle semantics.
- Static IL confirmation that `AutoTranslationPlugin.TryTranslate` enables regex/parser fallback and that `TextTranslationCache.TryGetTranslation` 5-arg overload cleanly skips regex/tokens.

## Targeted Concerns / Tempering Points

1. **Private `GetCacheKey` + `IsSpammingComponent` coupling & mutation risk:**
   - In upstream `AutoTranslationPlugin.cs`, `GetCacheKey(string originalText, bool isFromSpammingComponent)` touches `CachedKeys` when `isFromSpammingComponent` is true and below `MaxImguiKeyCacheCount`.
   - Risk: extra private-member fragility across XUAT `5.6.1.0` vs sandbox `5.6.4`, plus unnecessary `CachedKeys` side effects for one-shot monster detail lookups.
   - Weigh: whether passing `isFromSpammingComponent = false` (or constructing `UntranslatedText` directly without `CachedKeys`) simplifies the bridge safely.
2. **Verify `Untemplate` & whitespace behavior on `TryGetTranslation` hits:**
   - Boss descriptions contain numbers (`%`, damage values) and leading ideographic spaces/double breaks. Upstream `TextTranslationCache.cs` looks up `untemplated` (`key.Untemplate(key.TemplatedOriginal_Text_FullyTrimmed)`), while `TranslationEndpointManager.cs` applies `key.LeadingWhitespace + value + key.TrailingWhitespace`.
   - Risk: returning `value` verbatim without confirming how the 5-arg overload handles templated hits and edge whitespace in `5.6.1.0` could either leak `{{A}}`, strip indentation, or double-untemplate. Verify both branches explicitly before locking item 3.
3. **`Layer1` overlap with normal XUAT & `Layer2` strict all-or-nothing trade-off:**
   - When `MobsRegex.txt` / `ShadowRegex.txt` are retired, XUAT's own literal lookup immediately follows `OnTranslatingCallback` returning `Default` — so `Layer2` (pre-join per-plate lookup) is the primary functional delta; `Layer1` mainly adds explicit tracing and guards against non-literal regex hijacking.
   - For `Layer2` partial hits (e.g., 4/5 plates translated, 1 brand-new skill plate untranslated): strict all-or-nothing drops all 4 translated plates (leaving JP-only when `Endpoint=` is empty, or triggering MTL on the whole block if an endpoint is configured). Weigh whether strict all-or-nothing is preferred for mechanics safety or whether a configurable/explicit decision should be confirmed before coding.
4. **One-shot `SetText` layout coroutine vs. in-place `Alt+T` height change:**
   - Replacing Dakari's infinite `while` poll with a bounded 1+3 frame coroutine is cleaner, **but** when the player presses `Alt+T` on an already-open panel, the game does not re-call `PartsMonsterDetailTextPlate.SetText` — XUAT swaps `detailText.text` directly.
   - Risk: plate Y-position/anchor stays sized to the previous language's height until panel reopen. Weigh accepting reopen explicitly vs. triggering one bounded refresh after XUAT updates `detailText`.
5. **Small operational gaps to tighten before coding:**
   - Confirm single-item `Initialize` lists still record controller/generation state (so `Observe` tracing and `Layer1` binding behave uniformly even on 1-plate bosses).
   - In `PATCH_FAILED` partial takeover, log each `Harmony.Unpatch` / `Patch` step as it executes so the exact state left on disk/memory is immediately readable.
   - Mirror the finalized Rev 3 plan into `ImaterialC/XUAT-for-Priconne/docs/plans/` (durable repo policy) once locked.
   - Note minor nuance: `GetTranslationFiles` descending `OrdinalIgnoreCase` puts `Enemy/BossDesc.txt` before `0_MasterDB/Enemies.txt` (`'E'` > `'0'`), which is consistent with Rev 3's statement; keep confirming effective winners during real-client verification rather than assuming across custom packs.

## Evidence Boundary

Static inspection of `ImaterialC/A@a9a4409b` and upstream `bbepis/XUnity.AutoTranslator` snippets (`AutoTranslationPlugin.cs`, `TextTranslationCache.cs`, `TranslationEndpointManager.cs`, `ComponentTranslationContext.cs`). Live client callback order, `【物理】` plate boundary, and visual `Alt+T` reflow remain `UNVERIFIED` until `Mode = Observe`.
