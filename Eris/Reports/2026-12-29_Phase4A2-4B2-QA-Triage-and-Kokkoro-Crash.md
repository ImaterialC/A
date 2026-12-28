# Project Eris — Phase 4A-2 & 4B-2 MuMu Android 15 QA Triage (`main@3139a90d`)

- **Date:** 2026-12-29 (WIB)
- **Author:** Lead Project AI
- **QA Evidence Source:** `ImaterialC/A@a5c5c043` (`Eris/Reports/Eris-Phase4A2-4B2-QA-3139a90d/report.md`)
- **Tested Build:** `ImaterialC/Eris` `main@3139a90d8a15f2bd8c6bc7b7b73d6fb1f9365fac` (`Patcher CI` run `52382794525`, Senbei-enabled debug APK `18086747794`)
- **Device:** MuMu 6.8.24.0 (`127.0.0.1:16384`, Android 15 API 35, `x86_64,arm64-v8a,x86`, `libnb.so`), Priconne JP `12.10.0` (`330`, Unity `6000.0.75f1`)

---

## 1. Confirmed Passes (Device-Verified on Android 15)

- **Phase 4B-2 Android UI & Guardrails (PASS):**
  - Exact CI APK deployment, signing key restore (`Key matches`), in-place XAPK repatch of Priconne JP v330, and automatic clearance of the Phase 4A-2 runtime requirement banner.
  - `SetupReadiness` strip + Android all-files storage flow + auto-collapse when ready.
  - Lean pack import + accurate `PackPills` (`Core`, `Lean Stories (JSON)`, `Textures`, `Fonts (0)`, `ConstText (5,508)`).
  - `StorySwap` prerequisite guardrails (`Import Full pack` picker + 1-tap `Enable required`), `FontRisk` danger banner + 1-tap `Disable risky mode`, dimmed `Target FPS` & dimmed `Story Instant & Auto` when parent switches are OFF.
  - **All 5 scoped Resets + 1-tap Undo** (`Basic`, `Graphics`, `Debug`, `Story Instant & Auto`, `Appearance`) verified byte-for-byte with top-level and nested custom keys preserved.
- **Phase 4A-2 Runtime Boot & Live `StoryAuto` Hook Activation (PASS on `2000005`):**
  - `67` Dobby hooks installed (`45/46` `Il2CppApi` symbols, `required_missing=0`), `Unity version 6000.0.75f1`, `[Modules] mod_story_instant_auto enabled=1 reveal=1 timer=1`.
  - `StoryLoad` 3-list inheritance worked live on `TutorialStoryManager` (`id=21`: `inherited immediate script` + `inherited script`), and `Ready()` cleanly logged deduplicated skip reasons (`id=2000006 reason=no printable pages`).
  - `Story 2000005` (`edits=0`) ran through 32 pages with `[StoryAuto] completion` and `[StoryAuto] revealed` logged and zero crash.

---

## 2. Confirmed Defects Requiring Fix

### P0 (Blocker) — Tutorial Story Native Abort (`Il2CppExceptionWrapper` -> `SIGABRT`) After `StoryHook::Apply()`
- **Reproduced 3/3 times across two tutorial stories:**
  - `Story 11` (`00:13:05` -> `00:13:07`): `Tutorial.StartStory` -> `aligned=1 pages=4 edits=26` -> `SIGABRT` (`ApplicationExitInfo #2`).
  - `Story 21` Run 1 (`04:30:05` -> `04:30:14`, PID `1771`): `Tutorial.StartStory` -> `aligned=1 pages=2 edits=16` -> `libc++abi: terminating due to uncaught exception of type Il2CppExceptionWrapper` -> `SIGABRT` at `libil2cpp.so+0x03ff9b14` (`BuildId: ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`).
  - `Story 21` Run 2 (`04:30:56` -> `04:30:57`, PID `2585`): `Tutorial.StartStory` -> `aligned=1 pages=2 edits=16` -> identical `Il2CppExceptionWrapper` -> `SIGABRT` at `libil2cpp.so+0x03ff9b14`.
- **Verdict — Runtime Bug, NOT an Emulator Bug:**
  - Every story where `Apply()` wrote `edits=0` (`2000005`, `2000006`) survived; every tutorial story where `Apply()` wrote `edits > 0` (`Story 11: 26`, `Story 21: 16`) aborted with an uncaught managed C# exception (`Il2CppExceptionWrapper`) at the exact same `libil2cpp.so` PC (`0x03ff9b14`).
  - Note that in the fresh second launch (`ci-kokkoro-eris.log`), `SetCommandParam` and `setPrintText` were **never called** before the crash, implicating `TutorialStoryManager.StartStory` / `StoryCommandPrint.TutorialExecCommand` or a malformed string mutation written by `Apply()` / `SplitContinuationChunks()` (e.g., empty continuation chunks `""`, leading `\n`, `{0}` / `{playername}` format tokens, or `Generation::Store` / Dobby exception-unwind interaction).
- **Evidence files already archived in `ImaterialC/A@a5c5c043`:**
  - `Eris/Reports/Eris-Phase4A2-4B2-QA-3139a90d/logcat-kokkoro-crash.txt`
  - `Eris/Reports/Eris-Phase4A2-4B2-QA-3139a90d/ci-kokkoro-eris.log` & `ci-kokkoro-eris-prev.log`
  - `Eris/Reports/Eris-Phase4A2-4B2-QA-3139a90d/ci-kokkoro-tombstone-00.txt` & `ci-kokkoro-tombstone-02.txt`

### P1 (Minor Runtime Edge Case Observed in `ci-live-eris.log`) — Synchronous Continuation Re-entry in `StoryAuto`
- On `2000005` page 6 (`04:24:37`) and page 31 (`04:29:52`), `OnCompleteTypewrite` synchronously triggered the next `setPrintText` while `page.printing == true`, causing `Print()` to return early without advancing the page token and logging `completion page=6 count=2` / `completion page=31 count=2`. Inspect alongside the P0 fix so continuation lines keep clean token tracking.

### P2 (Android 15 UX Polish) — Signing Key Export to `Downloads`
- In `report.md` step 4, exporting `eris-signing.p12` to `Downloads` via SAF `CreateDocument` produced a 0-byte file with `DownloadStorageProvider SecurityException` on MuMu Android 15, while `Documents` succeeded (2,405 bytes). Track for a small error-surface / guidance polish in `patcher/app/`.

---

## 3. Emulator Assessment & Standing QA Agent Policy

- **Emulator Decision:** Keep **MuMu 6.8.24.0 (Android 15)** as the primary automated QA emulator. The `Il2CppExceptionWrapper` abort is a managed runtime defect, not a MuMu `libnb.so` fault; other Windows emulators (BlueStacks/LDPlayer/Nox) run older Android versions and worse Unity 6 compatibility. Use a **real non-root ARM64 Android phone** as the secondary sign-off device (not a second x86 emulator).
- **Standing `ImaterialC/A` Upload Policy for Automated QA Agents:**
  - QA Agents MUST publish directly to `ImaterialC/A` under `Eris/Reports/YYYY-MM-DD_<Topic>/` (never leave deliverables only in a local temp folder).
  - **Commit lightweight evidence ONLY:** `report.md`, `eris.log`, focused crash/runtime log excerpts, small `config*.json`/diffs, and key PNG/WebP screenshots.
  - **NEVER commit raw binaries or giant dumps to `ImaterialC/A`:** No `.apk`, `.xapk`, `.zip`, `.mp4`, or multi-megabyte full logcat dumps — record their SHA-256 and GitHub Actions Run/Artifact IDs in `report.md` instead.

---

## 4. Ordered Next Actions

1. **Smart Agent (P0 Root-Cause Fix):** Inspect `ci-kokkoro-tombstone-{00,02}.txt`, `libil2cpp.so+0x03ff9b14`, `storytimeline_0000021.json` / `storytimeline_0000011.json`, and `runtime/src/hooks/story_hook.cpp` + `text_utils.cpp`; fix the tutorial `Il2CppExceptionWrapper` crash (and check the `StoryAuto` synchronous continuation re-entry) in a focused PR.
2. **Owner Action (1-click on GitHub Actions):** Dispatch `Pack CI` with `full_stories: true` so a verified Full Stories pack artifact exists for `A3`/`A4`/`C1`/`C2`/`C3`.
3. **Emulator QA Agent (Re-Verification Pass):** Run automated MuMu QA against the merged P0 fix + Full Stories artifact and push lightweight evidence directly to `ImaterialC/A`.
