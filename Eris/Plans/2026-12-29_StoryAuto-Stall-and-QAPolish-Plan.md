# Project Eris — Implementation Plan (Rev 2 — Tempered & Execution-Ready): `StoryAuto` Stall Fix, `C2`/`C3` Observability & QA Velocity Polish

- **Date:** 2026-12-29 (WIB)
- **Status:** **READY FOR DIRECT EXECUTION (Rev 2 — Tempered against exact source @ `1742c515` and live `eris.log` @ `ac484c89`)**
- **Author:** Lead Project AI *(Smart Agent retains full Senior-AI latitude to adjust design if `libil2cpp.so` disassembly reveals a cleaner or safer solution)*
- **Target Repo Baseline:** `ImaterialC/Eris` `main@1742c5155791a3b4ed36bff4a08f94c9ec4dadd6` (PR #18 merged)
- **Branch Target:** `fix/story-auto-stall-and-qa-polish` (fresh worktree off `origin/main@1742c515`, single cohesive PR so both `Runtime CI` and `Patcher CI` validate the full fix)
- **Pinned Evidence (`ImaterialC/A`):**
  - Full QA Report & live `eris.log` (`#0 Eris_Test`, Android 15): `ImaterialC/A@ac484c89` — `Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-1742c515/{report.md,eris.log}`
  - Lead Triage: `ImaterialC/A@df0d3234` — `Eris/Reports/2026-12-29_FullQA-1742c515-Triage-and-AutoStall-Fix.md`
  - PR #18 Handoff (ELF `.eh_frame_hdr` + load bias proof): `ImaterialC/A@84e4d530` — `Eris/Reports/2026-12-29_Tutorial-Story-Crash-Fix-Handoff.md`
  - Phase 4A Rev 2 Spec (§6): `ImaterialC/A@1f9f5159` — `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`

---

## 1. Forensic Evidence & Exact Target RVAs (JP `12.10.0` / `330`, Unity `6000.0.75f1`)

### A. `StoryAuto` Stall (`C2 FAIL` on `page=8`)
From `ImaterialC/A@ac484c89` (`eris.log`, `PID 5560`, `storydata_2000007.unity3d` selected):
- `06:29:00.523`: `[StoryAuto] revealed page=8 frame=2618`.
- QA opened Back log, closed Back log, enabled in-game Auto (`~06:29:14`), and held through `06:30:56` (**~102 seconds**, exceeding both `auto_max_wait_ms = 12000` and `auto_voice_timeout_ms = 64163`).
- `StoryScene.updateAutoPlayStory()` executed at **~60 Hz** throughout the entire scene (`count=4096` -> `8192` over `68 s` = `60.2 Hz`, even while Auto was OFF).
- `StoryScene.onClickNextCommand(true)` fired **4,096+ times** (`06:29:16` -> `06:30:50`) and was suppressed every frame by `StoryHook::Next()` (`page.token == 8`, `self == page.scene`, `autoScene == self`, `get_IsAutoPlay() == true`).
- `Drive(false)` logged **ZERO** `[StoryAuto] advance` and **ZERO** `Fallback(...)`.

**Because `Fallback(...)` never fired, the stall MUST be one (or both) of exactly two mechanisms in `runtime/src/hooks/story_hook.cpp`:**
1. **`StoryScene.Update()` never fired (or didn't match `page.scene`):** `Update()` has no `api::Observed(...)` log, so `Drive(false)` may never have been invoked at all after `revealed`.
2. **`Sample()` succeeded, but `t.blocked` stayed `true` permanently**, freezing `elapsed_` at `0` (blocking both `read_ms_` and the `auto_voice_timeout_ms` watchdog while `Next()` kept suppressing native Auto):
   - **`backlog` latched `true`:** `PartsDialogStoryLog.StartShow()` set `backlog = true`, and closing Back log on JP 330 did not call `PartsDialogStoryLog.StartHide()`.
   - **`StoryMenu.get_IsOpen()` == `true` while the Auto menu drawer stays expanded:** In Priconne, tapping `MENU` -> `AUTO` can leave `StoryMenu` expanded while `updateAutoPlayStory()` actively advances stories.
   - **`IsWaitTouchFeedPage()` or `IsEnableFeedPage()` returning `false`** on JP 330 during the Auto-eligible window.

**Exact `libil2cpp.so` (`BuildId ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`, load bias `0x400023200000` in `eris.log`) RVAs to inspect first (step 0 before editing C++):**

| Symbol | `libil2cpp.so` RVA | What to Verify |
| :--- | :--- | :--- |
| `StoryScene.Update()` | `0x049b7918` | Confirm whether Unity invokes it per frame on `StoryScene` and whether it calls `updateAutoPlayStory()`. |
| `StoryScene.updateAutoPlayStory()` | `0x049b7950` | Inspect the exact gates Priconne itself checks before calling `onClickNextCommand(true)` (authoritative ground truth for pause/backlog/menu/choice/feed eligibility). |
| `StoryScene.onClickNextCommand(bool)` | `0x049b9720` | Confirm exact side effects of `(true)` vs `(false)` and whether any guard runs inside it. |
| `StoryMenu.get_IsOpen()` | `0x049b4c1c` | Verify whether `IsOpen` means "expanded top/side menu bar (which stays open when user taps Auto!)" vs "blocking modal". |
| `PartsDialogStoryLog.StartShow()` / `StartHide()` | `0x04374a18` / `0x04374c7c` | Verify the actual close/hide path of the Back log dialog on JP 330 (and whether a live active/visible property or dialog reference avoids fragile show/hide latches). |
| `StoryManager.IsWaitTouchFeedPage()` | `0x048bb4a4` | Confirm exact return value during Auto-eligible wait vs busy animation/choice states. |
| `StoryManagerBase<T>.IsEnableFeedPage()` | `0x081c2948` | Confirm exact return value during Auto-eligible wait vs blocked states. |

### B. Stale `PackPills` After Local Import (`A3` in `patcher/app/`)
From `ErisAppViewModel.kt` (`3139a90d`):
- `ErisApp.kt` invokes `vm.refresh()` on `LifecycleResumeEffect` when returning from the SAF `OpenMultipleDocuments` picker, concurrently with `vm.install(it)`.
- `install()` does not cancel `refreshJob` and sets `message = "Installed ..."` before `finally` launches `refresh()` (which runs APK/keystore/config I/O before updating `pack`). As a result, the UI renders `"Installed ..."` while `pack` still holds the stale Lean `PackCapabilities`, and an in-flight resume `refresh()` can even overwrite `pack` with stale pre-install state.

### C. Missing Combined APK Build on `main` Runtime Merges & Duplicate Constant
- `.github/workflows/patcher-ci.yml` `on.push.paths` lists only `patcher/**` and `.github/workflows/patcher-ci.yml` — omitting `runtime/**`.
- `runtime/src/platform/android/hook_engine_dobby.cpp` has a duplicate `kMinInlineHookBytes` definition at the bottom of the file (lines 87–96, leftover from PR #18).

---

## 2. Sharp Implementation Specification (3 Cohesive Workstreams, 1 PR)

### Workstream A — Runtime: Fix `StoryAuto` Stall, Add `C2`/`C3` Transition Observability & Cleanup (`runtime/`)

1. **Step 0 — Verify Against `libil2cpp.so` (v330):**
   - Disassemble/inspect the 7 RVAs in §1A to prove the exact cause of the `page=8` stall (whether tick starvation, `backlog` latch, `StoryMenu.get_IsOpen()`, or `IsWaitTouchFeedPage`/`IsEnableFeedPage`). Record the exact proof in the handoff report.
2. **Reliable Per-Frame Tick (`story_hook.cpp`):**
   - Drive `Drive(false)` from the proven per-frame `StoryScene` tick verified in Step 0 (e.g., if `StoryScene.Update` is proven live, log `api::Observed("StoryScene.Update", self)`; if `updateAutoPlayStory` is the proven 60 Hz frame tick—or if `Update` does not run—invoke `Drive(false)` post-native inside `Auto()` after restoring `autoScene`, strictly deduplicated so `Drive(false)` executes at most once per Unity `frameCount` or tick).
   - Keep `StoryHook::Next()` suppression strictly scoped to active, non-stalled ownership (never trap native Auto in an unrecoverable suppression loop if the timer module is inactive or unable to tick).
3. **Accurate, Non-Latching Blocker Detection (`story_hook.cpp` + `mod_story_instant_auto.{h,cpp}`):**
   - Replace/fix whichever blocker term(s) Step 0 proves faulty:
     - **Backlog:** Do not rely on a fragile `StartShow`/`StartHide` boolean latch if JP 330 can close `PartsDialogStoryLog` via another path. Track live visibility/active state (e.g., `PartsDialogStoryLog` active-in-hierarchy / `IsUnityObjectAlive` + complete close/hide/disable hooks, or whatever live gate `updateAutoPlayStory` itself checks) so closing Back log ALWAYS clears the backlog blocker.
     - **StoryMenu / Feed gates:** Align `t.blocked` with the real blocking semantics proved in Step 0 (specifically: do NOT freeze Auto solely because the non-blocking `MENU` bar containing the `AUTO` button remains expanded if Priconne itself considers the page unblocked!).
     - Keep pause/backlog/choice safety intact: Auto MUST freeze while Back log or a blocking modal is actually open, MUST cancel on manual tap / skip / exit / choice, and MUST NOT force choice buttons.
4. **Non-Spammy State-Transition `DEBUG` Observability (`mod_story_instant_auto.{h,cpp}` & `story_hook.cpp`):**
   - Emit concise `DEBUG` logs **strictly on state transitions** (never per-frame):
     - On reveal: `[StoryAuto] revealed page=%llu frame=%d chars=%zu read_ms=%d expect_voice=%d playing=%d`
     - On blocker-mask change: `[StoryAuto] blocked page=%llu mask=0x%x (backlog=%d menu=%d wait=%d feed=%d)` (only when the bitmask changes)
     - On `IsVoicePlay()` transition: `[StoryAuto] voice page=%llu playing=%d elapsed_ms=%lld` (only when `playing` changes `0->1` or `1->0`) and on watchdog expiry: `[StoryAuto] voice_timeout page=%llu elapsed_ms=%lld`
     - On advance: `[StoryAuto] advance page=%llu frame=%d elapsed_ms=%lld read_ms=%d`
     - On cancel: `[StoryAuto] cancel page=%llu reason=%s` (distinguishing `manual`, `choice`, `skip`, `exit`, `new_page`, `fallback`)
5. **Cleanup (`runtime/src/platform/android/hook_engine_dobby.cpp`):**
   - Remove the duplicate `kMinInlineHookBytes` block at the bottom of the file (keep the top anonymous-namespace guard intact).
6. **Lean Unit Tests (`runtime/tests/test_story_modules.cpp`):**
   - Add focused host tests covering: reveal/read-ms + voice polling `0->1->0` + post-voice pad transition telemetry, blocker-mask enter/leave (pause during backlog -> clean resume -> advance without permanent latch), and `40` vs `60 ms/char` deadline verification.
7. **Hard Invariants:**
   - Keep `runtime/src/{core,data,hook,hooks,il2cpp,modules,unity}/` strictly platform-neutral C++17 (zero Android/POSIX/Win32 headers).
   - Keep `< 16`-byte ARM64 Dobby hook guards intact (`test_eh_frame` passing); do NOT re-hook `StoryCommandVo.OnPlayEnd` (8 B) or `PreinAssetFileExists` (8 B).
   - Keep `TutorialStoryManager` native and `mod_story_instant_auto.enabled = false` by default.

### Workstream B — Android App: Race-Free Immediate `PackPills` Refresh After Install (`patcher/app/`)

- In `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`:
  - Prevent a concurrent resume `refresh()` (triggered when returning from the SAF document picker) from overwriting `pack` with stale pre-install state while `install()` is running or finishing (e.g., cancel/serialize `refreshJob` cleanly or guard `pack` updates with a lock/generation token).
  - Immediately after `storage.install(...)` succeeds inside `install()`, reload `pack = withContext(Dispatchers.IO) { storage.installed() }` BEFORE setting `message` and releasing `busy = false`, so `PackPills` (`Full Stories (2,367)`, `Textures`, etc.) and `SystemHealth` (`canSwap`, `StorySwap` banner) update synchronously on the completion frame without reopening Eris.
  - Keep `applicationId`, Priconne-only hygiene, and AGPL `senbei-bridge` isolation untouched.

### Workstream C — CI: Auto-Build Combined APK on `main` Runtime Merges (`.github/workflows/patcher-ci.yml`)

- Under `on.push.paths` (which already targets `branches: [main]`), add `- "runtime/**"`.
- Leave `on.pull_request.paths` scoped to `patcher/**` and `.github/workflows/patcher-ci.yml` so pure runtime PRs stay lean on `Runtime CI`, while:
  - Every `main` merge touching `runtime/**` automatically builds and uploads the updated combined `eris-android-app-debug` APK, AND
  - This combined PR (which touches both `runtime/**` and `patcher/app/**`) runs BOTH `Runtime CI` and `Patcher CI` automatically.

---

## 3. Verification & Acceptance Gate

### Automated CI (Exact PR Head)
- `Runtime CI`: `Host Core Tests (ASan/UBSan)` (5/5 CTest), `Android NDK r27 (arm64-v8a)` (16 KB ELF + exports), `Android NDK r27 (x86_64)` — ALL PASS.
- `Patcher CI`: 6/6 active jobs PASS (including `:app:testDebugUnitTest` without Senbei and debug + unsigned R8 release with Senbei).
- Static checks: `git diff --check`, platform-neutrality grep across shared `runtime/src/`, Priconne-only grep across `patcher/app/src/`, and YAML parse of `.github/workflows/patcher-ci.yml`.

### Post-Merge Live Acceptance on MuMu `#0 Eris_Test` (Android 15, JP `12.10.0` / `330`)
1. **CI Auto-Build:** Merging to `main` automatically produces the combined `eris-android-app-debug` artifact without manual `workflow_dispatch`.
2. **`A3` Instant UI Refresh:** Importing the Full Stories pack (`18092315026`) immediately refreshes `PackPills` to `Full Stories (2,367)` without reopening Eris.
3. **`C1` Binary Swap:** `storydata_2000007` (and `storydata_2000005` if reachable) plays swapped EN binary cleanly (`selected script, no writes`).
4. **`C2` Auto Advance & Safety:** Auto advances cleanly across multiple pages (including after opening & closing Back log and while `MENU` bar is open if appropriate), pauses while Back log is open, cancels cleanly on manual tap, and respects choices.
5. **`C3` Controlled Timing:** `eris.log` `[StoryAuto]` transition logs verify `40` vs `60 ms/char` on unvoiced dialogue and `IsVoicePlay()` `1->0` + `auto_post_voice_pad_ms` wait on voiced dialogue.
6. **Regression:** Tutorial `Story 21`/`22` remains crash-free (`0` `SIGABRT`) and `enabled=false` retains stock behavior.
