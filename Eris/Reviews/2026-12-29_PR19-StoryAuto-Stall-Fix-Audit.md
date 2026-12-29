# Project Eris — Exact-HEAD Audit & Merge Record (PR #19: `StoryAuto` Stall Fix & QA Polish)

- **Date:** 2026-12-29 (WIB)
- **Auditor:** Lead Project AI
- **Target Repo:** `ImaterialC/Eris`
- **PR:** https://github.com/ImaterialC/Eris/pull/19 (`fix/story-auto-stall-and-qa-polish`)
- **Audited Head SHA:** `ca522ee71ffce84e6952246358b914b4ef7d8be5`
- **Squash-Merge SHA on `main`:** `10d86af722663c1aa5c00c1478a0e700976f022c`
- **Handoff Report:** `ImaterialC/A@67006b70` (`Eris/Reports/2026-12-29_StoryAuto-Stall-Fix-Handoff.md`)
- **Executed Plan (Rev 2):** `ImaterialC/A@aa3bb4f9` (`Eris/Plans/2026-12-29_StoryAuto-Stall-and-QAPolish-Plan.md`)

---

## 1. Root Cause Confirmed by Direct JP `330` ARM64 Disassembly

Smart Agent disassembled the 7 target RVAs in JP `12.10.0` (`330`) `libil2cpp.so` (`BuildId ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`):
- `StoryManager.IsWaitTouchFeedPage()` (`0x048bb4a4`) calls `IsEnableFeedPage()` (`0x081c2948`) and returns `false` whenever `IsEnableFeedPage()` is `true` (`waiting => !enabled`).
- `StoryScene.updateAutoPlayStory()` (`0x049b7950`) checks `!IsEnableFeedPage()` (`0x049b7a0c: TBNZ w0, #0, return`) and **never** checks `StoryMenu.get_IsOpen()` (`0x049b4c1c`, 8 B).
- Therefore the previous condition `t.blocked = backlog || open || !waiting || !enabled;` was a **mathematical tautology (`true` on 100% of frames)**, permanently freezing `elapsed_` and the `auto_voice_timeout_ms` watchdog while `Next()` suppressed all native `onClickNextCommand(true)` calls.

---

## 2. Exact-HEAD Source Audit (7 Files Changed)

1. **`runtime/src/modules/mod_story_instant_auto.{h,cpp}`:**
   - `StoryBlockerMask(backlog, wait_touch_feed, enable_feed_busy)` encodes the proven JP 330 polarity (`waiting && !feedBusy && !backlog`).
   - `RevealSummary` (`chars`, `read_ms`) and `TickTrace` (`advance`, `voice_changed`, `voice_playing`, `voice_timeout`, `elapsed_ms`, `read_ms`) add non-spammy transition telemetry while keeping `OnTick()` intact and `Reset()` complete. Platform-neutral C++17 preserved.
2. **`runtime/src/hooks/story_hook.cpp`:**
   - Inverted `IsEnableFeedPage()` polarity (`feedBusy`), removed `StoryMenu.get_IsOpen()` from `t.blocked` (sampled best-effort for telemetry only), replaced bare `backlog` latch with weak-GC-handle liveness + optional `get_gameObject`/`activeInHierarchy` (`logSeenActive` guard prevents premature clear), separated `fast_forward` cancel from `Fallback`, scoped `Next()` suppression to `registry.Story().Active().timer`, and added `api::Observed` on `StoryScene.Update`, `PartsDialogStoryLog.StartShow`, and `StartHide`.
3. **`runtime/src/platform/android/hook_engine_dobby.cpp`:**
   - Removed the duplicate `kMinInlineHookBytes` block left at EOF in PR #18.
4. **`runtime/tests/test_story_modules.cpp`:**
   - Added focused host coverage for `StoryBlockerMask` polarity, `40` vs `60 ms/char` `RevealSummary` + `Step()`, `IsVoicePlay()` `0->1->0` + post-voice pad, single-fire `voice_timeout`, and backlog pause/resume without latching.
5. **`patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`:**
   - Added `packLock = Mutex()` (disjoint from `configLock`, zero nested-lock deadlock risk), cancelled in-flight `refreshJob` on `install()`, serialized `storage.installed()` in `refresh()`, and reloaded `pack` immediately after `storage.install(...)` before emitting the completion message.
6. **`.github/workflows/patcher-ci.yml`:**
   - Added `"runtime/**"` under `on.push.paths` (`branches: [main]`), keeping `pull_request` paths lean.
7. **Protected Paths & Hygiene:** Zero edits to `Archive/`, `Apk/`, `compiler/`, or `patcher/game-bridge/`; Priconne-only & AGPL isolation intact.

---

## 3. Exact-HEAD CI Evidence (`ca522ee7`)

- **Runtime CI (`push` `52414210696` & `pull_request` `52414315914`):** **6/6 PASS** (`Host Core Tests (ASan/UBSan)`, `Android NDK r27 (arm64-v8a)`, `Android NDK r27 (x86_64)`).
- **Patcher CI (`pull_request` `52414315889`):** **6/6 active jobs PASS** (`JVM Core`, `3-Way Pack Contract`, `Build liberis.so`, `Rust Senbei Bridge`, `Android debug without Senbei` including `:app:testDebugUnitTest`, and `Android debug and unsigned R8 release` job `162134946351` completed `success` at `00:18:51Z`).

---

## 4. Remaining Device Acceptance (`UNVERIFIED` Until `#0 Eris_Test` QA on `main@10d86af7`)

- Confirm `Patcher CI` auto-runs on `main@10d86af7` without manual dispatch and publishes `eris-android-app-debug`.
- Verify `A3` immediate `PackPills` refresh, `C1` binary swap (`storydata_2000007` and/or `2000005`), `C2` multi-page Auto advance + Back log pause/resume + open `MENU` drawer + manual cancel + choices, `C3` `40` vs `60 ms/char` & voice `1->0` + pad telemetry in `eris.log`, and Tutorial `Story 21`/`22` regression on MuMu `#0 Eris_Test` (Android 15).
