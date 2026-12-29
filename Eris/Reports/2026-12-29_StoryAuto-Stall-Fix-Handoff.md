# StoryAuto Stall Fix, `C2`/`C3` Transition Observability & QA Polish — Handoff

- **PR:** https://github.com/ImaterialC/Eris/pull/19
- **Branch:** `fix/story-auto-stall-and-qa-polish` (off `origin/main@1742c5155791a3b4ed36bff4a08f94c9ec4dadd6`)
- **Commit:** `ca522ee71ffce84e6952246358b914b4ef7d8be5`
- **Plan Executed:** `ImaterialC/A@aa3bb4f9` — `Eris/Plans/2026-12-29_StoryAuto-Stall-and-QAPolish-Plan.md`
- **CI Status on `ca522ee7`:**
  - **Runtime CI** (`push` [52414210696](https://github.com/ImaterialC/Eris/actions/runs/52414210696) & `pull_request` [52414315914](https://github.com/ImaterialC/Eris/actions/runs/52414315914)): **ALL 6/6 PASS** (`Host Core Tests (ASan/UBSan)`, `Android NDK r27 (arm64-v8a)`, `Android NDK r27 (x86_64)`).
  - **Patcher CI** (`pull_request` [52414315889](https://github.com/ImaterialC/Eris/actions/runs/52414315889)):
    - `JVM Core, Game Bridge & Path 1 CLI`: **PASS** ([162133858831](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162133858831))
    - `3-Way Pack Contract (Compiler -> PackInstaller -> C++ Runtime)`: **PASS** ([162134521957](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162134521957))
    - `Build liberis.so (arm64-v8a, NDK r27c)`: **PASS** ([162133859131](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162133859131))
    - `Rust Senbei Bridge (Host CLI + Android arm64-v8a 16 KB)`: **PASS** ([162133858963](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162133858963))
    - `Android debug without Senbei` (includes `:app:testDebugUnitTest`): **PASS** ([162134766935](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162134766935))
    - `Android debug and unsigned R8 release`: **in_progress** at handoff time ([162134946351](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162134946351)) — confirm green before merging PR #19.

---

## 1. Proven Root Cause of `StoryAuto` Stall (`C2 FAIL`, JP `12.10.0` / `330`)

Direct ARM64 disassembly of unpacked JP v330 `libil2cpp.so` (`BuildId ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`, pulled read-only from the installed patched v330 ARM64 split) proved every target RVA from Rev 2 §1A:

| Symbol | `libil2cpp.so` RVA | FDE Size | Proven Behavior |
| :--- | :--- | ---: | :--- |
| `StoryScene.Update()` | `0x049b7918` | `56 B` | Live 60 Hz Unity tick: calls `updateAutoPlayStory()` at `0x049b7920`, then `0x049b7a9c`, `0x049b7ba8`, and tail-calls `0x049b7d40` (`updateFastForwardStory`). `Drive(false)` **was** executing every frame. |
| `StoryScene.updateAutoPlayStory()` | `0x049b7950` | `332 B` | Authoritative native Auto gates: `IsAutoPlay` (`[this+0x308]`) -> `!IsTypeWriting()` (`0x081c1ecc`) -> `!IsVoicePlay()` (`0x081c1f8c`) -> **`!IsEnableFeedPage()` (`0x049b7a08: BL 0x81c2948; 0x049b7a0c: TBNZ w0, #0, return`)** -> `!DialogManager.IsOpen()` (`0x06e4ebcc`) -> `!choiceController.IsOpen` (`[mgr+0x88]+0x26`) -> tail-calls `onClickNextCommand(true)`. **Does NOT check `StoryMenu.get_IsOpen()`.** |
| `StoryScene.onClickNextCommand(bool)` | `0x049b9720` | `204 B` | Requires `IsAutoPlay == isAuto` (`0x049b976c`), checks `[mgr+0x18]`, unhides UI if `[this+0x220]`, else tail-calls `0x081c28e4` (`IsEnableFeedPage() ? vtable[0x228] : vtable[0x238]`). |
| `StoryMenu.get_IsOpen()` | `0x049b4c1c` | `8 B` | `LDRB w0, [x0, #0x98]; RET` — toggles on `StoryMenu.Open`/`Close` (`0x049b59cc`/`0x049b5990`). Non-blocking top-right `MENU` drawer; never checked by `updateAutoPlayStory()`. |
| `PartsDialogStoryLog.StartShow()` / `StartHide()` | `0x04374a18` / `0x04374c7c` | `540 B` / `216 B` | `StartHide` stops log voice, clears coroutine, calls `0x06e4f238` (same dialog manager class as `0x06e4ebcc`), and tail-calls `PartsDialogAbstract.StartHide`. |
| `StoryManager.IsWaitTouchFeedPage()` | `0x048bb4a4` | `156 B` | Calls `IsEnableFeedPage()` (`0x048bb4f0`); **if `true`, returns `false` (`0x048bb4f4: TBZ w0, #0, 0x48bb500; MOV w0, wzr`)**. Otherwise returns `storyCommandList[currentCommandIndex].Number == 10` (`CommandNumber.TOUCH`). |
| `StoryManagerBase<T>.IsEnableFeedPage()` | `0x081c2948` | `528 B` | Returns **`true`** while the current command is busy/skippable mid-page (`IsTypeWriting()` or active wait/effect) and **`false`** when idle/ready to advance (`TOUCH == 10`). |

### Exact Failure Mechanism
1. **`!waiting || !enabled` was a mathematical tautology (`=== true` on every frame):** Because `IsWaitTouchFeedPage()` unconditionally returns `false` whenever `IsEnableFeedPage()` returns `true`, `waiting` and `enabled` are strictly mutually exclusive (`waiting => !enabled`). Thus `story_hook.cpp:370` (`t.blocked = backlog || open || !waiting || !enabled;`) evaluated to `true` on 100% of frames — even before Back log was opened (also visible in `eris.log` on `page=4` at `06:28:55`, where 64+ `onClickNextCommand(true)` calls fired without advancing until manual tap). With `t.blocked` permanently `true`, `StoryInstantAuto::OnTick()` froze `elapsed_` at `0` (disabling both `read_ms_` and `auto_voice_timeout_ms`) while `Next()` suppressed all 4,096+ native Auto clicks.
2. **Non-blocking `StoryMenu.get_IsOpen()` and fragile `backlog` latch:** `StoryMenu.get_IsOpen()` was previously in `t.blocked` even though `StoryScene.updateAutoPlayStory()` never blocks on it, and `backlog` relied solely on a `StartShow`/`StartHide` boolean latch with no live Unity object liveness/visibility fallback.

---

## 2. Changes Implemented

- **`runtime/src/modules/mod_story_instant_auto.{h,cpp}`**
  - Added `BlockerBits` and constexpr `StoryBlockerMask(backlog, wait_touch_feed, enable_feed_busy)` encoding the proven JP 330 polarity (`waiting && !feedBusy && !backlog`).
  - Added `RevealSummary` (`chars`, `read_ms`) returned from `OnPageRevealed(...)` and `TickTrace` returned from `Step(...)` (`advance`, `voice_changed`, `voice_playing`, `voice_timeout`, `elapsed_ms`, `read_ms`), keeping `OnTick(...)` as a thin wrapper.
- **`runtime/src/hooks/story_hook.cpp`**
  - Fixed `IsEnableFeedPage()` polarity (`feedBusy` blocks on `true`, clears on `false`) and removed `StoryMenu.get_IsOpen()` from `t.blocked` (sampled best-effort for `DEBUG` telemetry only).
  - Replaced bare `backlog` latch with weak-GC-handle tracking (`TrackBacklog` / `ClearBacklog` / `BacklogOpen`) using `metadata::IsUnityObjectAlive` + optional `Component.get_gameObject` / `GameObject.get_activeInHierarchy` self-healing; cleared on `Start`, `Exit`, and `HideLog`.
  - Added `api::Observed` on `StoryScene.Update`, `PartsDialogStoryLog.StartShow`, and `PartsDialogStoryLog.StartHide`.
  - Separated `fast_forward` cancel (`get_IsExecutionFastForwardMode() == true`) from `fallback` warnings, scoped `Next()` suppression to `registry.Story().Active().timer`, and added non-spammy state-transition `DEBUG` logs (`revealed`, `blocked`, `voice`, `voice_timeout`, `advance`, `cancel`).
- **`runtime/src/platform/android/hook_engine_dobby.cpp`**
  - Removed the duplicate `kMinInlineHookBytes` `#if ... #endif` block at EOF.
- **`runtime/tests/test_story_modules.cpp`**
  - Added host unit tests covering `StoryBlockerMask` polarity, `40` vs `60 ms/char` `RevealSummary` + `Step()` deadlines, `IsVoicePlay()` `0->1->0` + `auto_post_voice_pad_ms`, `voice_timeout` once-per-page transition, and backlog pause/resume without latching.
- **`patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`**
  - Added `packLock = Mutex()`, cancelled in-flight `refreshJob` on `install()`, serialized `storage.installed()` in `refresh()`, and immediately reloaded `pack = withContext(Dispatchers.IO) { storage.installed() }` inside `packLock.withLock` before setting `message` / releasing `busy`.
- **`.github/workflows/patcher-ci.yml`**
  - Added `"runtime/**"` under `on.push.paths` (`branches: [main]`) while keeping `on.pull_request.paths` scoped to `patcher/**` and `.github/workflows/patcher-ci.yml`.

---

## 3. Remaining Verification Checklist (MuMu `#0 Eris_Test` QA Agent)

1. **Pre-merge CI Gate:** Confirm `Android debug and unsigned R8 release` ([job 162134946351](https://github.com/ImaterialC/Eris/actions/runs/52414315889/job/162134946351)) finishes green on PR #19, then merge PR #19 to `main`.
2. **CI Auto-Build (Workstream C):** Confirm merging to `main` automatically triggers `Patcher CI` and uploads the combined `eris-android-app-debug` APK without manual `workflow_dispatch`.
3. **`A3` Immediate `PackPills` Refresh (Workstream B):** Import the Full Stories pack (`18092315026`) via Eris; confirm `PackPills` updates immediately to `Full Stories (2,367)` + `Textures` on the `"Installed ..."` completion frame without reopening Eris.
4. **`C1` Binary Swap:** Confirm `storydata_2000007` (and `storydata_2000005` if reachable, verifying 32 blocks / no 32/31 rejection) plays swapped EN binary (`selected script, no writes`).
5. **`C2` Auto Advance & Safety (Workstream A):**
   - Enable `mod_story_instant_auto` (`enabled=true`), enter story, toggle Auto ON: confirm multi-page auto-advance succeeds (`[StoryAuto] advance ...` in `eris.log`, zero stall).
   - Open Back log (`PartsDialogStoryLog.StartShow` -> `[StoryAuto] blocked ... mask=0x1 (backlog=1 ...)`): confirm Auto stays paused while Back log is open, then close Back log (`mask=0x0`) and confirm Auto resumes and advances.
   - Verify Auto continues cleanly even if the top-right `MENU` drawer is left open (`menu=1`, `mask=0x0`).
   - Verify manual tap cancels cleanly (`[StoryAuto] cancel ... reason=manual`) and choices are never forced (`reason=choice`).
6. **`C3` Controlled Timing Observability (`eris.log`):**
   - Compare `auto_ms_per_char = 40` vs `60` on unvoiced dialogue using `[StoryAuto] revealed ... chars=... read_ms=...` and `[StoryAuto] advance ... elapsed_ms=... read_ms=...`.
   - On voiced dialogue, verify `[StoryAuto] voice ... playing=1` -> `playing=0` followed by `auto_post_voice_pad_ms` wait before `[StoryAuto] advance`.
7. **Regression:** Confirm Tutorial `Story 21`/`22` remains crash-free (`0` `SIGABRT`, no `< 16 B` hook warnings) and `mod_story_instant_auto.enabled = false` preserves stock behavior.

---

## [HANDOFF: READY FOR TESTING & CHORES]
- **Changes:**
  - `runtime/src/modules/mod_story_instant_auto.{h,cpp}` (`StoryBlockerMask`, `RevealSummary`, `TickTrace`, `StoryInstantAuto::Step`)
  - `runtime/src/hooks/story_hook.cpp` (`BacklogOpen`, `Sample`, `Drive`, `Update`, `ShowLog`, `HideLog`, `Next`, `Install`)
  - `runtime/src/platform/android/hook_engine_dobby.cpp` (removed duplicate `kMinInlineHookBytes` block)
  - `runtime/tests/test_story_modules.cpp` (polarity, timing, voice transition, watchdog, and backlog pause/resume tests)
  - `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt` (`packLock`, `refreshJob?.cancel()`, immediate `pack` reload in `install()`)
  - `.github/workflows/patcher-ci.yml` (`runtime/**` under `on.push.paths`)
- **Test Focus:** Final R8 job completion on PR #19, post-merge auto-build of `Patcher CI`, immediate `PackPills` refresh after local import (`A3`), live JP 330 `StoryAuto` multi-page advance / Back log pause-resume / open `MENU` bar / manual cancel / choices (`C2`), `40` vs `60 ms/char` & voice `1->0` + pad `DEBUG` telemetry (`C3`), and Tutorial `Story 21`/`22` regression.
- **Remaining Chores:** Confirm `Android debug and unsigned R8 release` job passes on PR #19, merge PR #19 to `main`, and execute the live MuMu `#0 Eris_Test` QA checklist above.
