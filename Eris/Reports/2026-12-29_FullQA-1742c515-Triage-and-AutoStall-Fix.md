# Project Eris — Full QA Triage (`main@1742c515`) & `StoryAuto` Stall Analysis

- **Date:** 2026-12-29 (WIB)
- **Author:** Lead Project AI
- **QA Report Reviewed:** `ImaterialC/A@ac484c89` (`Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-1742c515/report.md`)
- **Tested Build:** `ImaterialC/Eris` `main@1742c5155791a3b4ed36bff4a08f94c9ec4dadd6` (PR #18 merged) + `Patcher CI` run `52405446621` (`18096722029`) + `Pack CI` Full Stories run `52392739664` (`18092315026`, 2,367 Android story bundles)
- **Device:** MuMuPlayer `#0 Eris_Test` (Android 15, `127.0.0.1:16384`), Priconne JP `12.10.0` (`330`, Unity `6000.0.75f1`)

---

## 1. Confirmed Wins on `main@1742c515`

1. **P0 Tutorial Story Crash (`Il2CppExceptionWrapper` -> `SIGABRT`) — FIXED & VERIFIED LIVE:**
   - PR #18 proved `StoryCommandVo.OnPlayEnd` (`0x048a6c4c`, 8 B) clobbered `StoryCommandVo.TutorialExecCommand` (`0x048a6c54`), and added `PT_GNU_EH_FRAME` function-span guarding (`eh_frame.cpp`) while removing `< 16 B` hooks (`OnPlayEnd`, `PreinAssetFileExists`, redundant `LoadFromFile/{1,2,3}`).
   - Live on MuMu `#0 Eris_Test`: **Story 21 (Wave 1, `pages=2 edits=16`)** and **Story 22 (Wave 2, `pages=2 edits=16`)** rendered translated English Kokkoro dialogue and completed both tutorial battle waves with **zero crash** (`crash buffer: 0 lines`, `PID 4039` survived cleanly).
2. **W1 First-Class Full Stories Binary Swap — VERIFIED LIVE:**
   - Runtime logged `[Story] Verified 2367 Android bundles`.
   - On `storydata_2000007.unity3d`: logged `[330] sync storydata_2000007.unity3d bundle=0x764b49177820 selected` and `[Story] session=1 id=2000007 ... selected script, no writes`. English dialogue rendered cleanly in both the main dialogue box and Backlog.
3. **P1 `StoryAuto` Instant Reveal & Single-Completion Re-entry Fix — VERIFIED LIVE:**
   - All 8 observed completion tokens (`page=1..8`) logged `count=1` (zero `count=2` duplicates), with `FinishTypeWrite(true)` firing cleanly on pages `1, 3, 4, 5, 6, 8`.
4. **QA Hygiene & Emulator Lock:**
   - QA Agent strictly respected `#0 Eris_Test`, kept `#1 Android Device` untouched, and uploaded only lightweight evidence directly to `ImaterialC/A` (zero `.apk`/`.zip`/`.mp4`).

---

## 2. Active Defect Blocking Phase 4A-2 Acceptance

### P0 (`C2 Auto advance: FAIL`) — `mod_story_instant_auto` Stalled Indefinitely on `page=8`
- **Observed Evidence (`eris.log` `06:29:00` -> `06:30:56`, `PID 5560` stayed alive):**
  - `06:29:00.523`: `[StoryAuto] revealed page=8 frame=2618`
  - QA opened & closed Back log, enabled in-game Auto (`~06:29:14`), and held through `06:30:56` (**~102 seconds**, well past both `auto_max_wait_ms = 12000` and `auto_voice_timeout_ms = 64163`).
  - `StoryScene.updateAutoPlayStory()` ran **8,192+ times** and called `onClickNextCommand(true)` **4,096+ times** (every single frame at 60 fps), which proves the **game itself** considered the page unblocked and ready to advance.
  - `StoryHook::Next()` **suppressed all 4,096+ native Auto clicks** (`page.token == 8`, `self == page.scene`, `autoScene == self`, `get_IsAutoPlay() == true`), YET `Drive(false)` **never logged `[StoryAuto] advance`** and **never logged `Fallback(...)`**.
- **Two Exact Root-Cause Candidates to Verify in `story_hook.cpp` & `libil2cpp.so`:**
  1. **`t.blocked` permanently stuck `true` in `Sample()` (`t.blocked = backlog || open || !waiting || !enabled;`):**
     - `elapsed_` only increments when `!blocked_ && !tick.blocked`, so a permanently `true` `t.blocked` freezes BOTH `read_ms_` and the `auto_voice_timeout_ms` watchdog forever while `Next()` keeps suppressing native Auto.
     - Top culprit A: **`backlog` stuck `true`** after opening/closing Back log if closing `PartsDialogStoryLog` on JP 330 does not invoke `StartHide()` (e.g., closes via `Close` / `OnClickClose` / `OnDisable` / `Destroy` instead of `StartHide()`).
     - Top culprit B: **`StoryMenu.get_IsOpen()`** returning `true` while the Story Menu bar remains expanded on screen during Auto, or **`IsWaitTouchFeedPage()` / `IsEnableFeedPage()`** returning `false` on `StoryManager` during the native Auto window.
  2. **`StoryScene.Update()` not firing on JP 330:**
     - `Update()` in `story_hook.cpp` has no `api::Observed(...)` call; if Unity/Cygames ticks `StoryScene` through another path (whereas `updateAutoPlayStory()` is proven to fire every frame), `Drive(false)` would never run after reveal.
- **Diagnostic & Fix Direction:**
  - Inspect `StoryScene.Update`, `PartsDialogStoryLog` lifecycle methods, `StoryMenu.get_IsOpen`, `IsWaitTouchFeedPage`, and `IsEnableFeedPage` against `libil2cpp.so` (and live `StoryScene` tick path).
  - Ensure `Drive(false)` is driven from a proven per-frame `StoryScene` tick (observe `StoryScene.Update` or tick safely from `updateAutoPlayStory` after native returns), ensure `backlog` tracks actual live dialog active state (or complete hide/close hooks) so it can never latch `true`, and log concise state transitions (including `blocked` reason, `voice` start/end transitions, and `read_ms` deadline) at `DEBUG` level so `C2` & `C3` timing checks (`40` vs `60 ms/char`, voice end + pad) are directly observable in `eris.log` without `StoryCommandVo.OnPlayEnd`.
  - Clean up the duplicate `kMinInlineHookBytes` constant accidentally left at the bottom of `runtime/src/platform/android/hook_engine_dobby.cpp` in PR #18.

---

## 3. Two Small Follow-Up Polish Items (Low Cost, High QA Velocity)

1. **Stale `PackPills` right after local pack import (`patcher/app/` — `A3`):**
   - `ErisAppViewModel.install()` sets `message = "Installed ..."` before `finally` starts the async `refresh()` (which runs APK/keystore checks before reading `storage.installed()`). Refreshing `pack = withContext(Dispatchers.IO) { storage.installed() }` inside `install()` right before finishing updates `PackPills` immediately without reopening the app.
2. **`Patcher CI` auto-build on `runtime/**` merge to `main` (`.github/workflows/patcher-ci.yml`):**
   - Add `"runtime/**"` under `on.push.paths` (for `main`) so runtime-only PR merges automatically produce an up-to-date combined `eris-android-app-debug` APK without requiring a manual `workflow_dispatch`.
