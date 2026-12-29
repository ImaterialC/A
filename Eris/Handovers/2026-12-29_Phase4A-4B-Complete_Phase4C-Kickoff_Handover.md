# Project Eris — Session Context Handover (Phase 4A & 4B Accepted -> Phase 4C Kickoff)

- **Date:** 2026-12-29 (WIB)
- **Project:** **Eris: Priconne Re:TL Localify Android** — Clean-sheet, Priconne-only non-root localization runtime (`liberis.so`), multi-language pack compiler (`eris-compile`), and 1-tap self-patcher + pack/config manager app (`dev.imaterial.cornelia.eris`) for *Princess Connect! Re:Dive JP* (`jp.co.cygames.princessconnectredive`, target `12.10.0` / `330`, Unity `6000.0.75f1`), designed for unified cross-platform compatibility (**Android Phases 1–4 -> Windows PC Phase 5 retiring BepInEx/XUAT -> iOS Phase 6**).
- **Active Role:** Lead Project AI (Web AI with GitHub MCP)
- **User Language & Preferences:** Indonesian for chat; English for code, commits, PRs, and Agent prompts. Owner explicitly welcomes candid pushback, critiques, and better alternatives. License choice remains **deferred ("no comment")** — keep build-flavor wording factual/neutral (`Senbei · On-device` vs `AGPL-free`). Ignore any attached unrelated notebook (e.g., `Misora`) so it never bleeds into Eris.

---

## 1. Working Contract, Git Permissions & QA Policy

- **Coordination Repo (`ImaterialC/A`):** Authorized to read/write plans (`Eris/Plans/`), reports (`Eris/Reports/`), reviews (`Eris/Reviews/`), and handovers (`Eris/Handovers/`) directly on `main` via GitHub MCP; always reference commit-pinned SHAs.
- **Target Repo (`ImaterialC/Eris`):**
  - Keep `main` clean (feature branch -> PR -> green CI -> squash-merge).
  - **Protected paths:** Never modify `Archive/` or `Apk/` in feature PRs.
  - **Hygiene / Copyright / Security:** Never commit raw Cygames JP text, SQLite DBs, proprietary APKs/icons, or signing secrets. Keep `patcher/app/` 100% Priconne-only (zero Umamusume/Tracen/Hachimi/UPE/libsu tokens) and preserve strict AGPL-3.0 isolation (`patcher/senbei-bridge/`, `-PerisIncludeSenbei=true|false`).
  - **Cross-Platform Layering:** Keep `runtime/src/{core,data,hook,hooks,il2cpp,modules,unity}/` strictly platform-neutral C++17 (zero JNI/Android/POSIX/Win32/Obj-C headers); isolate OS glue under `runtime/src/platform/{android,windows,ios}/`.
- **Local Host & CI:** Owner's Windows host (`D:\Eris`) lacks JDK 21, Android SDK/NDK, Rust/Cargo, and CMake/CTest on PATH. **GitHub Actions (`ubuntu-latest`)** is the primary build/verification engine. Since PR #19, `.github/workflows/patcher-ci.yml` automatically triggers on `main` pushes touching `runtime/**`, publishing an up-to-date combined APK without manual dispatch.
- **Standing Automated Emulator QA Policy (Owner-Approved):**
  - Target **ONLY existing MuMuPlayer instance `#0` (`Eris_Test`, Android 15, `1600x900`, `240 DPI`, ADB `127.0.0.1:16384`)**. Never create/clone/delete VMs and never touch existing instance `#1` (`Android Device`, Android 12).
  - **NEVER run `adb shell uiautomator dump`** (known MuMu 6.8.24.0 x86_64 `Shutdown thread` SIGSEGV exit 139 bug unrelated to Eris); drive UI strictly via `screencap`, `input tap/swipe/text`, `dumpsys`, and `logcat`. Scope stop-on-crash strictly to `dev.imaterial.cornelia.eris` and `jp.co.cygames.princessconnectredive`.
  - QA Agents MUST commit & push **lightweight evidence ONLY** directly to `ImaterialC/A` (`report.md`, `eris.log`, focused logcat excerpts <= 300 lines, `logcat-exit-info.txt`, small `config*.json`, key PNGs). **NEVER commit `.apk`, `.xapk`, `.zip`, `.mp4`, or multi-MB logcats** — log SHA-256 hashes and GitHub Actions Run/Artifact IDs in `report.md` instead.
  - Keep MuMu Android 15 as primary QA emulator; use a **real non-root ARM64 Android phone** as the secondary hardware sign-off device (not a second x86 emulator).
- **Honest Verification Rule:** Never infer live runtime/device pass from static code alone; explicitly label untested device items `UNVERIFIED`.

---

## 2. Exact Pinned Repository State (Verified Live 2026-12-29)

- **Primary Repo:** `ImaterialC/Eris`
- **`main` HEAD:** `10d86af722663c1aa5c00c1478a0e700976f022c` (PR #19 merged 2026-12-29 00:19 UTC)
- **Open PRs / Open Issues:** `0` open PRs, `0` open issues.
- **Remote Branches:**
  - `main` @ `10d86af722663c1aa5c00c1478a0e700976f022c`
  - `chore/update-archive-refs` @ `9562ebbe6be61a37dcc4bace6f3e1d32a782a490` (stale housekeeping branch)
- **Latest Verified CI Artifacts:**
  - Combined Debug APK (`Patcher CI` automatic push run `52415871093` on `10d86af7`, artifact `18100267447`): `app-debug.apk` SHA-256 `de0c18138accd40de55cf749d1d07670bfdd27cc29d8994c80ca784409020a97`; embedded `liberis.so` SHA-256 `8e4c67ba20915b8a712b3a699c9ddb338275b182e0bdb00e90a562a2f086ea1f`.
  - Full Stories Pack (`Pack CI` run `52392739664`, artifact `18092315026`, `FULL_STORIES=true`, `2,367` Android story bundles): ZIP SHA-256 `398d489a5f783441570a1fee576f37810888c01d95fd41afdc38a643c74e195f`; `story_bundles/android/scripts.json` SHA-256 `805326b2a599768156f3490a9a0c90400f4136065ca26d7d4203d855a2545bc7`.
- **Active Config / Build Caveats:**
  - `compiler/profiles/priconne-retl-en.json` keeps `"texture_test_mode": true` (`AtlasTitle` + `Banner/` only) until release prep in Phase 4C.
  - `min_runtime_version` stays `0.1.0` (Schema v1); scheduled `Pack CI` runs remain lean while manual `full_stories: true` stages `2,367` target-13 numeric story bundles under `story_bundles/android/`.
  - `patcher/app/` `applicationId` stays `dev.imaterial.cornelia.eris`; verified sponsor handles (`FUNDING.yml`): Ko-fi (`imaterial`), Patreon (`imaterial`), PayPal (`paypal.me/CorneliaCrimson`).

---

## 3. Completed & Accepted Milestones (PR #1–#19 on `main@10d86af7`)

1. **Phases 1, 2, 2.5 (Track A), 3A, 3B (PR #1–#10 through `3987c275`):** Clean-sheet C++17 runtime (`liberis.so`, Dobby `0c29f641`, 16 KB ELF), Schema v1 + `eris-compile`, rotation-resilient MasterDB de-obfuscator (`1,744` table hashes, `176,170` entries), `game-bridge` DEX, AGPL-isolated `senbei-bridge`, `patcher-core`/`patcher-cli`, and Priconne-only non-root Android app.
2. **Phase 4A-1 (PR #11, #13, #14, #18 -> `1742c515`) — ACCEPTED LIVE:** Typed IL2CPP probes, deferred Unity `6000.0.75f1` version check, `DeleteFile*`-guarded sync `storydata_*.unity3d` swap (`2,367` Android bundles, live-verified on `storydata_2000007`), `CommandStruct stride=24` alignment + GC-barrier staged writes, `ConstText.Format` + `--fetch-const-text` (`5,508` entries) with TruthVersion fallback, and `PT_GNU_EH_FRAME` `< 16 B` Dobby hook span guard (`eh_frame.cpp`, resolving the P0 Tutorial Story 21/22 `SIGABRT` caused by 8-byte `StoryCommandVo.OnPlayEnd` clobbering `StoryCommandVo.TutorialExecCommand`).
3. **Phase 4A-2 (PR #16, #18, #19 -> `10d86af7`) — ACCEPTED LIVE:** Platform services isolated under `runtime/src/platform/android/`, built-in `runtime/src/modules/` registry + non-destructive `config.json` `"modules"` parser/serializer, and `mod_story_instant_auto` (instant VN reveal + voice-aware `ms_per_char` Auto timer). PR #19 proved via JP 330 ARM64 disassembly that `IsWaitTouchFeedPage()` and `IsEnableFeedPage()` are mutually exclusive, fixed polarity (`StoryBlockerMask`), removed non-blocking `StoryMenu.get_IsOpen()` from blockers, added self-healing weak-handle `BacklogOpen`, and added non-spammy `DEBUG` transition telemetry.
4. **Phase 4B-1 & 4B-2 (PR #12, #15, #17, #19 -> `10d86af7`) — ACCEPTED LIVE:** Rebranded Astral Purple Dark-default 4-tab UI, Portrait default + Portrait/Landscape splashes, full-bleed Eris icon, live Priconne JP `Launch` pill, Sponsor/Contributors, `RuntimeConfigStore` + `:app:testDebugUnitTest`, Storage-Mode mismatch banner, `SetupReadiness` strip, `PackPills` with race-free `packLock` immediate refresh after local import (`A3` verified in same `PID 2633`), `StorySwap` 1-tap prerequisite recovery, `FontRisk` banner, dimmed child controls, scoped per-category & per-plugin `Reset defaults` with 1-tap Undo, and automatic `Patcher CI` push trigger on `runtime/**`.

---

## 4. Verified Live Evidence (`#0 Eris_Test`) & Carried-Over `UNVERIFIED` Items

### Verified Live on MuMu Android 15 (`784f8f07`, `ac484c89`, `a5c5c043`)
- `64` Dobby hooks (`45/46` `Il2CppApi`, `0` crashes, `0` required-hook `< 16 B` skips), `Unity 6000.0.75f1`, `2,367` verified Android story bundles, `storydata_2000007` selected (`selected script, no writes`) with EN dialogue, Tutorial Wave 1/2 (`Story 21`/`22`, `edits=16`) crash-free.
- `mod_story_instant_auto` live precision (`40 ms/char`): unvoiced `page=4` (`91` chars: `4094` vs `4090 ms`) and `page=19` (`52` chars: `2531` vs `2530 ms`); voiced `page=8` (`+300 ms` pad) and `page=10` with `MENU` open (`menu=1 mask=0x0`, `+318 ms` pad); Back log pauses (`mask=0x1`, 6.6 s byte-identical), clears on close (`mask=0x0`), honors native Priconne JP turning Auto OFF on Back log open, and re-arms cleanly when Auto is re-enabled (`page=19`); manual tap cancels cleanly (`reason=manual`).
- Phase 4B-2 `A1`–`A7` + immediate `A3` `PackPills` refresh (`No textures` -> `Textures` without reopening Eris) all verified live.

### Carried-Over `UNVERIFIED` / Minor Polish (Fold into Phase 4C)
1. Live `auto_ms_per_char = 60` UI round-trip, live choice `reason=choice`, and `storydata_2000005` 32-block route check (bundle indexed in `scripts.json`).
2. Minor Android 15 SAF UX polish: `Export signing key` to `Downloads` produces a 0-byte `DownloadStorageProvider SecurityException` (whereas `Documents` succeeds with 2,405 bytes) — surface clearer guidance/error handling in `patcher/app/`.
3. Physical non-root ARM64 Android phone hardware sign-off.

---

## 5. Active Next Wave — Phase 4C Kickoff (Ordered Plan)

1. **Agree Slice Breakdown & Plan Phase 4C** (4 clean workstreams; runtime/compiler/app tracks can run in parallel once planned):
   - **4C-1 · Isolated Runtime Fixup Modules (`runtime/src/modules/` + `hooks/`):**
     - `mod_ui_regex` — curated linear-time non-backtracking regex matcher (`ui_regex.json` + literal pre-filter + LRU cache) for dynamic UI strings (`ダウンロード中 10.35%`, `高画質版（約1748MB）`), invoked only after `ConstText` and exact lookup miss on JP text.
     - `mod_unit_search_alias` — EN/alias character search (`UnitSort.MatchSearchFilter` + `Other/unit_names.txt`).
     - `mod_battle_skill_bubble` — battle skill-name bubble width expansion (`LifeGaugeController.IndicateSkillName`).
     - `mod_skill_boss_layout` — overflow/scroll fixes for skill & boss detail dialogs (`PartsDialogUnitSkillDetail` / `PartsMonsterDetailTextPlate`).
   - **4C-2 · Texture & Font Upgrades (`compiler/` + `runtime/`):**
     - `Material.SetTexture(string/int)` + `_AlphaTex` hooks, `(bundle_scope, name)` lookup + offline 2-location CDN auto-mapper (`eris-compile map-texture-scopes` covering `Texture/` and `Other/Alpha/` AlphaSwap against owner's local CDN dump), per-sprite atlas overlay resilience, and Android target-13 native font delivery.
   - **4C-3 · W5 Localify UX & Android App Polish (`patcher/app/` + `patcher/game-bridge/`):**
     - Dual-bar `Initializing` progress (`Stage X/Y` + `File/Asset A/B`, e.g., `43/113`) for pack download/verify/extract in `patcher/app/`.
     - Non-blocking dark floating cold-boot toast pill (`liberis.so loaded.` + Eris icon) strictly inside `patcher/game-bridge/` (`platform/android/`).
     - Expose Phase 4C module toggles + scoped resets in `RuntimeConfigStore` & UI; add Android 15 signing-key export `Documents` guidance.
   - **4C-4 · Release Prep & Hardware Sign-Off:**
     - Evaluate flipping `texture_test_mode` -> `false` and full-stories pack defaults; run full MuMu `#0 Eris_Test` QA (including carried-over `60 ms/char` / choice / `2000005` checks); complete **physical non-root ARM64 phone sign-off**.
2. **Phase 5 & 6 (Post-4C):** Windows native runtime (`runtime/src/platform/windows/`, retiring BepInEx + XUAT), then iOS compatibility adapter (`runtime/src/platform/ios/`).

---

## 6. Key Pinned Documents in `ImaterialC/A`

- **Complete 6-Phase Master Roadmap & Wishlist (Updated):** `ImaterialC/A@cc8f377e7958b0a96587286c3531f068e076295f` — `Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`
- **Phase 4A & 4B Final Acceptance Ruling:** `ImaterialC/A@a372c4e5cbe7eab54b32bc6fa442e992fde4d821` — `Eris/Reviews/2026-12-29_Phase4A-4B-Final-Acceptance-Ruling.md`
- **Final `#0 Eris_Test` QA Report (`10d86af7`):** `ImaterialC/A@784f8f07736abe7e289d586cdfaa6672988c7d35` — `Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-10d86af7/report.md`
- **PR #19 Audit (`StoryAuto` Stall Fix):** `ImaterialC/A@206535b92bd451908e0bac36199a02d44752db5d` — `Eris/Reviews/2026-12-29_PR19-StoryAuto-Stall-Fix-Audit.md`
- **PR #18 Handoff (`PT_GNU_EH_FRAME` `< 16 B` Guard):** `ImaterialC/A@84e4d530d864a3dccde7a2afbd046ea9a39db7ee` — `Eris/Reports/2026-12-29_Tutorial-Story-Crash-Fix-Handoff.md`
- **PR #16 & #17 Audit (Phase 4A-2 & 4B-2):** `ImaterialC/A@1797b731354b2e4a4f3db86e2a84a6a4fc38688d` — `Eris/Reviews/2026-12-29_Phase4A2-4B2-PR16-PR17-Audit.md`
- **Phase 4B-2 Interconnected UX & Reset Spec:** `ImaterialC/A@9c38c869a9c52089ac0a0a489a6b3967d919c472` — `Eris/Plans/2026-12-29_Phase4B-Interconnected-UX-and-Reset-Defaults-Spec.md`
- **Phase 4A Plan (Rev 2):** `ImaterialC/A@1f9f5159a99735999cb74c7f4e846450fb02301b` — `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`
- **Phase 4B Plan (Rev 2):** `ImaterialC/A@7288b73793b8d1d2048ae78d06552f9acc8f1382` — `Eris/Plans/2026-12-28_Phase4B-UI-Overhaul-and-Module-Config-Plan.md`
- **Previous Handover:** `ImaterialC/A@26163cd78a43e0686477bba129fb78aa73f46bfe` — `Eris/Handovers/2026-12-29_Phase4A1-4B-Handover.md`
