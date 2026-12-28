# Project Eris — Implementation Plan (Draft Rev 1): `StoryAuto` Stall Fix, Observability & QA Velocity Polish

- **Date:** 2026-12-29 (WIB)
- **Status:** **DRAFT (Rev 1 — Lead Skeleton for Smart Agent Verification & Expansion in `/plan` Mode)**
- **Author:** Lead Project AI *(open for Senior AI critique, empirical correction against `libil2cpp.so` v330, and refinement into Rev 2 before any coding)*
- **Target Repo Baseline:** `ImaterialC/Eris` `main@1742c5155791a3b4ed36bff4a08f94c9ec4dadd6` (PR #18 merged)
- **Verified QA & Triage Sources (`ImaterialC/A`):**
  - Full QA Report (`#0 Eris_Test`, Android 15): `ImaterialC/A@ac484c89` — `Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-1742c515/report.md` & `eris.log`
  - Lead Triage: `ImaterialC/A@df0d3234` — `Eris/Reports/2026-12-29_FullQA-1742c515-Triage-and-AutoStall-Fix.md`
  - Phase 4A Rev 2 Spec (§6 `mod_story_instant_auto`): `ImaterialC/A@1f9f5159` — `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`

---

## 1. Problem Statement & Verified Evidence

On `main@1742c515`, live Android 15 QA (`#0 Eris_Test`, JP `12.10.0` / `330`) confirmed:
- **PASS:** P0 tutorial crash fixed (`Story 21` & `Story 22` Wave 1/2 clean, zero `SIGABRT`), Full Stories binary swap live (`Verified 2367 Android bundles`, `storydata_2000007` selected & rendered EN), and single-completion instant reveal (`FinishTypeWrite(true)` + `completion count=1` across pages `1..8`).
- **FAIL (`C2 Auto advance`):** After closing Back log and enabling in-game Auto on `page=8` (`06:29:00`), Auto stalled on the exact same Kokkoro dialogue line through `06:30:56` (**~102 seconds**, exceeding both `auto_max_wait_ms=12000` and `auto_voice_timeout_ms=64163`).
  - During that stall, `StoryScene.updateAutoPlayStory()` ran **8,192+ times** and called `onClickNextCommand(true)` **4,096+ times** (~60 fps).
  - `StoryHook::Next()` suppressed every native `onClickNextCommand(true)` call, yet `Drive(false)` produced **zero `[StoryAuto] advance`** and **zero `Fallback(...)`** logs.
- **Minor QA / CI Friction Observed in the Same Run:**
  1. `A3`: Immediately after importing the Full Stories ZIP through Eris UI, `PackPills` continued showing the stale `Lean Stories (JSON)` badge until the app was reopened (`pack-import.png` -> `pack-full.png`).
  2. `CI`: Merging runtime-only PR #18 to `main` did not trigger `.github/workflows/patcher-ci.yml` because `on.push.paths` omits `runtime/**`, blocking automated QA until a manual workflow dispatch ran.
  3. `Hygiene`: PR #18 left a duplicate `kMinInlineHookBytes` block at the bottom of `runtime/src/platform/android/hook_engine_dobby.cpp`.

---

## 2. Workstreams & Target Outcomes

### Workstream A — Fix `mod_story_instant_auto` Stall & Add `C2`/`C3` Observability (`runtime/`)
1. **Empirical `libil2cpp.so` (v330) Root-Cause Verification (REQUIRED BEFORE FINALIZING DESIGN):**
   - Verify whether `StoryScene.Update()` actually fires per frame on JP 330 (currently has no `Observed` log), vs. `StoryScene.updateAutoPlayStory()` which is empirically proven to fire every frame.
   - Audit all four terms of `t.blocked = backlog || open || !waiting || !enabled` in `runtime/src/hooks/story_hook.cpp::Sample()` against JP 330 `libil2cpp.so` methods:
     - `PartsDialogStoryLog.StartShow` / `StartHide` (verify whether closing the Back log calls `StartHide` or closes via another method, leaving `backlog` permanently latched `true`).
     - `StoryMenu.get_IsOpen()` (verify whether the top/side story menu bar stays "open" while Auto is toggled ON).
     - `StoryManager.IsWaitTouchFeedPage()` and `StoryManagerBase<T>.IsEnableFeedPage()` (verify exact return values during the native `updateAutoPlayStory` -> `onClickNextCommand(true)` window).
2. **Deterministic Fix & Anti-Stall Safety:**
   - Ensure `Drive(false)` is reliably ticked on the active `StoryScene` frame loop without double-advancing.
   - Replace any fragile boolean latch (like `backlog` if `StartHide` is missed) with a verified live state query or complete lifecycle tracking so `t.blocked` accurately reflects pause/backlog without permanently freezing `elapsed_`.
   - Ensure `StoryHook::Next()` cannot silently suppress native Auto forever if `Drive` is stalled or unready.
3. **Non-Spammy `DEBUG` Observability for `C2` / `C3` Verification:**
   - Because `StoryCommandVo.OnPlayEnd` (8 B) is intentionally unhooked (`PR #18`), emit concise **state-transition-only** `DEBUG` logs from `StoryAuto` / `story_hook.cpp` (never per-frame):
     - Reveal summary: `page`, `frame`, `chars`, `read_ms`, `expect_voice`, `playing`.
     - Blocker state change: `blocked=0|1` with individual reason flags (`backlog`, `menu`, `wait`, `feed`) only when the mask changes.
     - Voice polling transition: `IsVoicePlay()` transitions (`playing=1 -> 0` + elapsed ms) and watchdog timeout release, so `C3` (`40` vs `60 ms/char` and post-voice pad) can be verified cleanly from `eris.log`.
4. **Cleanup:** Remove duplicate `kMinInlineHookBytes` in `runtime/src/platform/android/hook_engine_dobby.cpp`.
5. **Invariants:** Keep `runtime/src/{core,data,hook,hooks,il2cpp,modules,unity}/` strictly platform-neutral C++17, keep `< 16`-byte ARM64 Dobby hook guards intact, keep `TutorialStoryManager` native, and preserve `enabled=false` default stock parity.

### Workstream B — Immediate `PackPills` Refresh After Local Pack Import (`patcher/app/`)
- Inspect `ErisAppViewModel.install()` and `work()` in `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`.
- Ensure `pack = withContext(Dispatchers.IO) { storage.installed() }` (and any dependent `SystemHealth` state) updates immediately as part of `install()` completion—before the completion Snackbar/UI settles—so `PackPills` immediately display `Full Stories (2,367)` without requiring an app reopen, while keeping `refresh()` safe and race-free.

### Workstream C — Automatic Combined APK Build on `main` Runtime Merges (`.github/workflows/patcher-ci.yml`)
- Update `.github/workflows/patcher-ci.yml` so pushes to `main` touching `runtime/**` automatically build and publish the combined `eris-android-app-debug` APK (evaluate whether `pull_request` should remain scoped to `patcher/**` or also cover `runtime/**` when both change).

---

## 3. Open Design Questions for Smart Agent (`/plan` Review & Expansion)

Smart Agent should verify against live code / `libil2cpp.so` and explicitly decide (or push back on):
1. **Exact Root Cause of the `page=8` Stall:** Which exact condition(s) prevented `Drive(false)` from advancing while `onClickNextCommand(true)` fired 4,096+ times? (Cite exact `libil2cpp.so` / `Assembly-CSharp.dll` evidence, not guesses.)
2. **Tick Source & Deduplication:** Should `Drive(false)` run from `StoryScene.Update`, from post-native `updateAutoPlayStory`, or from a verified single per-frame hook? What happens when Auto is toggled OFF -> ON mid-page?
3. **Live Blocker Truth vs. Paired Hooks:** Can `PartsDialogStoryLog` / `StoryMenu` visibility be queried live (e.g., via `Behaviour.get_isActiveAndEnabled` / `GameObject.get_activeInHierarchy` or dialog property) instead of relying on paired `StartShow`/`StartHide` booleans?
4. **PR Packaging:** Confirm whether bundling Workstreams A + B + C in one lean PR (`fix/story-auto-stall-and-qa-polish`) is cleanest (so both `Runtime CI` and `Patcher CI` run together and merge produces a ready combined APK), or if splitting is preferable.
5. **Lean Unit Test Scope:** Specify exact new test cases in `runtime/tests/test_story_modules.cpp` (and `patcher/app/src/test/` if appropriate) without synthetic test bloat.

---

## 4. Verification & Acceptance Criteria (Post-Implementation)

1. **Automated CI (Exact PR Head + Post-Merge `main`):**
   - `Runtime CI`: Host ASan/UBSan CTest (all suites incl. new `StoryAuto` tests) + NDK r27c `arm64-v8a` (16 KB ELF) & `x86_64` PASS.
   - `Patcher CI`: `:app:testDebugUnitTest` + debug & unsigned R8 release PASS, producing the combined APK automatically on `main`.
2. **Live MuMu `#0 Eris_Test` (Android 15, JP `12.10.0` / `330`) Acceptance:**
   - `A3`: Local Full Stories import updates `PackPills` to `Full Stories (2,367)` immediately without reopening Eris.
   - `C1`: Binary swap active (`storydata_2000007` and/or `storydata_2000005`, EN text rendered, zero 32/31 rejection on swapped bundle).
   - `C2`: `StoryAuto` advances cleanly across multiple pages with Auto ON (zero stall after opening/closing Back log), pauses cleanly while Back log/menu is open, resumes cleanly on close, cancels cleanly on manual tap, and respects choices without forcing them.
   - `C3`: `eris.log` timestamps prove `40` vs `60 ms/char` deadline shift on unvoiced dialogue and voiced lines wait for `IsVoicePlay()` end + `auto_post_voice_pad_ms`.
   - Regression: Tutorial `Story 21`/`22` remains crash-free (`0` `SIGABRT`), and `enabled=false` retains stock behavior.
