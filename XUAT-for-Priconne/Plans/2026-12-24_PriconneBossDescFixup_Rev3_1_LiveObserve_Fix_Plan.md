# Implementation Plan — `PriconneBossDescFixup` v1.0.0 (`Rev 3.1`: Live-Observe Runtime Fix & `TakeOverVerified` Readiness)

- **Date:** 2026-12-24
- **Author:** Lead Web AI (Tier 1)
- **Target Repo / Branch / Baseline:** `ImaterialC/XUAT-for-Priconne` @ `priconne/sandbox` (`9bc34f339a8111babf8703d12d83ee6415f754d3`)
- **Authoritative Spec / Prior Plan:** `docs/plans/2026-12-23_PriconneBossDescFixup_Rev3.md` (`471ed45ba9b87a0787e7923085ced18ceb293b46`)
- **Distribution Reference:** `ImaterialC/PriconneRe-TL` @ `master` (`fd33c3d0a15d68b57409ae23369e1d08fbb4326f`)
- **Durable Docs Policy:** Keep this file in `ImaterialC/A` as coordination context; mirror the concise Rev 3.1 amendment into `ImaterialC/XUAT-for-Priconne/docs/plans/` in the local branch commit so permanent specs stay inside the primary repository.

---

## 1. Verified Live-Client Evidence (`Mode = Observe`)

Captured on Unity `6000.0.75f1` with shipped `XUnity.AutoTranslator.Plugin.Core.dll` (`5.6.1.0`, SHA-256 `f64f0d2d1708faa2426201d1c7e894f484922ea0ede61d10a88441fb06d7dcb6`), `PriconneTLFixup.dll` (`1.7.0`, SHA-256 `81935febcf3682ac580504cbf95a96319a1420723c684f626115c1b3b53ff1c6`), and `PriconneBossDescFixup.dll` (`9bc34f33`):

```text
[Info   :PriconneBossDescFixup] BEGIN 1 Patch Elements.PartsMonsterDetailTextController.Initialize Begin 
[Info   :PriconneBossDescFixup] OK 1 Patch Elements.PartsMonsterDetailTextController.Initialize Begin 
[Info   :PriconneBossDescFixup] BEGIN 2 Patch Elements.PartsMonsterDetailTextPlate.SetText BindLabel AfterSet
[Info   :PriconneBossDescFixup] OK 2 Patch Elements.PartsMonsterDetailTextPlate.SetText BindLabel AfterSet
[Info   :PriconneBossDescFixup] BEGIN 3 Patch Elements.PartsDialogMonsterDetail.InitializeParam  Opened
[Info   :PriconneBossDescFixup] OK 3 Patch Elements.PartsDialogMonsterDetail.InitializeParam  Opened
[Info   :PriconneBossDescFixup] BEGIN 4 Patch Elements.PartsDialogMonsterDetail.OnDestroy  Closed
[Info   :PriconneBossDescFixup] OK 4 Patch Elements.PartsDialogMonsterDetail.OnDestroy  Closed
[Info   :PriconneBossDescFixup] Active Observe
[Info   :PriconneBossDescFixup] frame=1831 Initialize controller=2264704240256 count=17 [0:22]【物理】過酷な環境で進化したプチグリフォン。 | [1:19]竜巻で獲物を巻き上げ、空で狩りをする。 | [2:0] | [3:6]【特殊効果】 | ... | [15:22]・前から敵５体に物理／魔法クリティカルダメー | [16:9]　ジダウン（必中）
[Info   :PriconneBossDescFixup] frame=1831 SetText match=True text=【物理】過酷な環境で進化したプチグリフォン。\n...\n　ジダウン（必中）
[Info   :PriconneBossDescFixup] frame=1831 callback match=False behaviour=0
[Info   :PriconneBossDescFixup] frame=1831 callback match=True behaviour=0
```

### Confirmed Working (`VERIFIED`)
1. Startup timing (`FrameDriver.Update()`), all 4 Harmony target signatures, `BindLayout(...)`, `Bridge()` reflection bindings, and `ITranslator.RegisterOnTranslatingCallback` succeeded cleanly with zero `CONFLICT`/`PATCH_FAILED`.
2. `Initialize` prefix fired before Dakari's patch and captured all 17 native plates intact (`【物理】` sits in plate `[0]`, empty line `[2:0]` and wrapped `U+3000` continuation `[15]`–`[16]` preserved).
3. `SetText` prefix correlated `detailText` cleanly (`SetText match=True`) and XUAT fired the callback on the bound label in the same frame (`frame=1831`, `callback match=True`).

---

## 2. Root-Cause Findings (`VERIFIED` vs. `UNVERIFIED`)

### Finding A — Blocker: `Bridge.cs` Rejects Unset `ComponentTranslationBehaviour` (`0`) (`VERIFIED`)
- **Verified in `XUAT-for-Priconne` source (`3b24b5a8`, unchanged through `9bc34f33`):**
  - `ComponentTranslationBehaviour` defines:
    - `Default = 1`
    - `OverrideTranslatedText = 2`
    - `IgnoreComponent = 3`
    - (There is **no** `0` enum member.)
  - `ComponentTranslationContext(object component, string originalText)` never initializes `Behaviour`, leaving it at CLR default `(ComponentTranslationBehaviour)0`.
  - Consequently, `behaviour.GetValue(ctx)?.ToString()` returns `"0"` at runtime (confirmed in live log: `behaviour=0`).
- **Impact:** `Bridge.cs:67` checks `if (p.Passive || !match || mode != "Default") return;`. Because `"0" != "Default"`, **every active callback in `TakeOverVerified` / `Standalone` silently exits before reaching `entry.Text.Resolve(...)`**.

### Finding B — Multi-Callback Coexistence Risk in XUAT's `InvokeOnTranslatingCallback` (`VERIFIED` in sandbox source; `UNVERIFIED` in shipped `5.6.1.0` IL)
- **Verified in `AutoTranslationPlugin.cs` (`3b24b5a8`):**
  ```csharp
  for (int i = 0; i < len; i++)
  {
      _shouldIgnore[i](context);
      if (context.Behaviour != ComponentTranslationBehaviour.Default)
      {
          return context;
      }
  }
  ```
- **Risk:** Because `context.Behaviour` enters callback `[0]` as `0` (`!= Default (1)`), if `PriconneBossDescFixup` returns without calling `ResetBehaviour()` when abstaining (on non-monster labels or on unmatched/MISS monster labels), XUAT's loop exits immediately after callback `[0]`. Any other plugin registered later in `_shouldIgnore` would never be invoked.
- **Required local check:** Inspect shipped `XUnity.AutoTranslator.Plugin.Core.dll` (`5.6.1.0`) IL for `ComponentTranslationContext..ctor`, `ComponentTranslationBehaviour`, and `AutoTranslationPlugin.InvokeOnTranslatingCallback` to verify whether `5.6.1.0` has this exact behavior before deciding whether/when `Bridge.Handle` should invoke `ResetBehaviour()` on pass-through (never overwriting `OverrideTranslatedText` or `IgnoreComponent`, and keeping `Observe` trade-offs explicit).

### Finding C — Diagnostic Blind Spot: `entry.Seen` Set on `match=False` (`VERIFIED`)
- Live log showed `callback match=False behaviour=0` firing before `callback match=True behaviour=0` on the same label in `frame=1831` (e.g., `OnEnable` or stale/pooled text before the new joined block is assigned).
- `Bridge.cs:65` executes `entry.Seen = true;` unconditionally before checking `match`. If a `match=True` callback never arrives later, `Layout.cs:94-98` ("No matching label callback observed within 10 frames") is falsely silenced.

### Finding D — Unverified `TakeOverVerified` Preflight Against Deployed `PriconneTLFixup.dll` (`UNVERIFIED`)
- `Observe` mode skipped `Plugin.cs:78-107` completely.
- `Plugin.cs:101` reflects Dakari's 4 legacy patch methods via `Exact(...)`, which requires `ReturnType == typeof(void)`:
  - `PriconneTLFixup.Patches.SkillDescriptionPatch.Prefix(ref Il2CppSystem.Collections.Generic.List<string>)`
  - `PriconneTLFixup.Patches.MonsterDetailOverflowPatch.Postfix(Elements.PartsMonsterDetailTextPlate)`
  - `PriconneTLFixup.Patches.MonsterDetailScrollContainerPatch.Postfix(Elements.PartsDialogMonsterDetail)`
  - `PriconneTLFixup.Patches.MonsterDetailScrollContainerPatch2.Postfix()`
- **Risk:** If any legacy Harmony `Prefix` returns `bool` (common Harmony pattern) or differs in exact parameter/return metadata, or if `BepInPlugin.Version.ToString()` formats unexpectedly under BepInEx 6 IL2CPP, `TakeOverVerified` will abort with `CONFLICT` on Step 2.
- **Required local check:** Inspect the deployed `PriconneTLFixup.dll` (SHA-256 `81935febcf3682ac580504cbf95a96319a1420723c684f626115c1b3b53ff1c6`) via Mono.Cecil / reflection before editing `Plugin.cs`.

### Finding E — Secondary Runtime Edge Cases to Audit While Editing (`LOW / PREVENTIVE`)
1. **`Bridge.cs:77` unresolved placeholder exception:** Throwing `InvalidDataException("Unresolved substitution")` inside `Lookup` logs a full stack trace and exits `Resolve` via `Plugin.Run`'s outer `catch`. Verify whether returning an explicit failure/abstention with a concise warning/trace (still honoring Rev 3's rule to cancel override on unresolved `{{`) is cleaner than throwing.
2. **`Layout.cs:99` inactive controller drop before `Ready`:** `Tick()` currently removes a panel if `!x.Controller.gameObject.activeInHierarchy` even when `!x.Ready`. Frame `1831` did not hit this on the tested boss, but confirm whether guarding `!x.Controller.gameObject.activeInHierarchy` behind `x.Ready` (letting `Deadline` / `Closed` expire stale pre-`Ready` entries) prevents silent drops on dialogs initialized while inactive.

---

## 3. Work Packages

### WP1 — Local Binary / IL Verification (Before Editing Code)
1. Inspect local shipped `XUnity.AutoTranslator.Plugin.Core.dll` (`5.6.1.0`, `f64f0d2d...`):
   - Confirm `ComponentTranslationBehaviour` underlying type and member values (`Default = 1`, `OverrideTranslatedText = 2`, `IgnoreComponent = 3`).
   - Confirm `ComponentTranslationContext..ctor`, `Behaviour` getter, `ResetBehaviour()`, and `AutoTranslationPlugin.InvokeOnTranslatingCallback` loop exit condition.
2. Inspect local `PriconneTLFixup.dll` (`1.7.0`, `81935feb...`):
   - Confirm exact declaring type, method name, static flag, return type, and parameter types for all 4 legacy monster patch methods (`SkillDescriptionPatch.Prefix`, `MonsterDetailOverflowPatch.Postfix`, `MonsterDetailScrollContainerPatch.Postfix`, `MonsterDetailScrollContainerPatch2.Postfix`).
   - Confirm `BepInPlugin` metadata version string (`"1.7.0"`).

### WP2 — `Bridge.cs` Callback Guard, Coexistence, and Trace Accuracy
1. Replace the brittle `mode != "Default"` string check with explicit enum-value validation against `ComponentTranslationBehaviour` (bind enum values or inspect numeric/named value cleanly):
   - Treat **unset (`0`)** and **`Default` (`1`)** as eligible for `PriconneBossDescFixup` handling.
   - Treat **`OverrideTranslatedText` (`2`)**, **`IgnoreComponent` (`3`)**, or any other non-default value as already claimed — do not override and do not reset.
2. Address Finding B (`InvokeOnTranslatingCallback` loop short-circuit when `Behaviour == 0`):
   - Based on WP1 IL findings, ensure `PriconneBossDescFixup` does not starve downstream `OnTranslatingCallback` listeners when abstaining (e.g., if `Behaviour == 0` on non-overridden pass-through in active modes — and weigh whether `Observe` should also avoid starving downstream listeners or stay strictly passive). Document the exact rationale.
3. Update `entry.Seen` so it is only marked `true` when `match == true`, preserving the 10-frame missing-callback watchdog accuracy even when an earlier `match=False` callback fires on the same label.
4. Ensure unresolved placeholder (`{{`) handling cleanly cancels override without noisy false-crash semantics (still logged when tracing or as a concise warning).

### WP3 — `Plugin.cs` `TakeOverVerified` Preflight Alignment
1. Based on WP1 inspection of `PriconneTLFixup.dll`, fix any signature/return-type mismatch in `Plugin.cs` (e.g., if any legacy patch method returns `bool` instead of `void`, distinguish game-target `Exact(...)` validation from legacy Harmony patch method lookup without loosening exact parameter/static/owner verification).
2. Keep all Rev 3 safety invariants intact:
   - Exact GUID (`PriconneTLFixup`), version (`1.7.0`), SHA-256 (`81935feb...`), Harmony owner (`com.github.kevga.priconnetlfixup`), exact 1-patch-per-target check, and selective `Harmony.Unpatch(MethodBase, MethodInfo)`.
   - Zero mutation on any `CONFLICT`.

### WP4 — `Layout.cs` Lifecycle Check (Optional Minimal Guard)
1. Evaluate Finding E.2 (`!x.Controller.gameObject.activeInHierarchy` when `!x.Ready`); apply a minimal fix if it reduces inactive-dialog race risk without leaking panels (ensure `Closed` and bounded timeout still clean up unready entries).

### WP5 — Lean Unit Tests & Durable Doc Sync
1. Keep unit tests lean (`test/Priconne.BossDesc.Tests/ProofTests.cs`): add small pure unit tests only if a pure helper is added/changed (e.g., behaviour eligibility logic in `Bridge` / `Ownership`) — no bloated synthetic mocks.
2. Mirror the concise Rev 3.1 live-observe findings and adjustments into `ImaterialC/XUAT-for-Priconne/docs/plans/2026-12-23_PriconneBossDescFixup_Rev3.md` (append a short `## Rev 3.1` section) so durable docs live inside the primary repo.

---

## 4. Hard Constraints & Non-Goals

- **Single-DLL deployment:** Ship only `PriconneBossDescFixup.dll` (no extra Core DLLs, no `Assembly-CSharp` compile reference).
- **No binary edits to `PriconneTLFixup.dll`:** Preserve Dakari's binary and credit untouched.
- **Keep Rev 3 lookup invariants:** XUAT in-memory `TextTranslationCache.TryGetTranslation` (5-arg, `allowRegex=false, allowToken=false`), temporary `UntranslatedText`, single `Untemplate`, `Strict` all-or-nothing Layer 2.
- **Out of scope:** Regex retirement (`MobsRegex.txt` / `ShadowRegex.txt`), Mimi corpus exports, and `PrincessRedirector` changes.

---

## 5. Stop-After-Coding Handoff & Step 2 Live Verification Gate

### Smart Agent Deliverable
- Implement WP1–WP5 cleanly on `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`).
- Stop after coding and Release compile check (`dotnet build PriconneBossDescFixup.sln -c Release` with `0 Warning, 0 Error`).
- Return: changed files, verified IL findings from WP1 (XUAT `5.6.1.0` + `PriconneTLFixup.dll` `1.7.0`), concise rationale (including any pushback/improvements), and a Remaining Verification checklist.

### Next Gate — Live Client Step 2 (`Mode = TakeOverVerified`, `TraceMonsterDetails = true`)
After rebuilding and copying the updated `PriconneBossDescFixup.dll`:
1. **Startup:** Verify `BEGIN/OK` for all 4 `Unpatch` + 4 `Patch` steps and `Active TakeOverVerified` (zero `CONFLICT` / `PATCH_FAILED`).
2. **Translation & Lookup:** Open a modern Clan Battle boss and a legacy `BossDesc.txt` boss; confirm `Layer1 HIT` or complete `Layer2` HIT, full EN rendering, no clipping, and smooth scroll to bottom.
3. **In-Place `Alt+T` Reflow:** Toggle `Alt+T` EN ↔ JP while panel stays open; verify text switches cleanly and Y-position reflows without reopening.
4. **`Alt+R` Reload:** Trigger reload and reopen boss panel; verify fresh cache value is used.
5. **Coexistence:** Verify Dakari's unrelated hooks (`SkillPopupPatch`, `SkillBubblePatch`, `UIFontPatch`, atlas loader) remain active and unaffected.
