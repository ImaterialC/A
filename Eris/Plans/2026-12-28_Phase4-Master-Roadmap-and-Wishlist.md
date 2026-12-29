# Project Eris — Complete 6-Phase Master Roadmap, Wishlist & Status Anchor

- **Date:** 2026-12-28 *(Updated 2026-12-29 WIB — synced to `main@10d86af7`, PR #1–#19 complete)*
- **Status:** Active Master Roadmap & Handoff Anchor (self-contained for any AI collaborator)
- **Target Repo Baseline:** `ImaterialC/Eris` `main` @ `10d86af722663c1aa5c00c1478a0e700976f022c` (PR #19 merged; `0` open PRs)
- **Owner / Maintainer:** ImaterialC (Cornelia)
- **Android Brand:** **Eris: Priconne Re:TL Localify Android** (`applicationId` remains `dev.imaterial.cornelia.eris` to preserve signing/upgrade continuity)
- **Cross-Platform Vision:** Unified clean-sheet C++17 runtime + Schema v1 translation packs spanning **Android (Phases 1–4) -> Windows PC (Phase 5, retiring BepInEx/XUAT) -> iOS (Phase 6)**.

---

## 1. Master 6-Phase Architecture & Stage Breakdown (Exact Status @ `10d86af7`)

Project Eris consists of **6 major phases** (with **10 concrete execution stages** across Phases 1–6):

| Phase | Sub-Stage | Focus & Core Deliverables | PRs / Anchors | Status (2026-12-29) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1** | Runtime Foundation | Clean-sheet C++17 runtime (`liberis.so`), pinned Dobby `0c29f641` ARM64/x86_64 inline hooks, 16 KB ELF page alignment, `Il2CppApi` dynamic/ELF symbol resolution, metadata resolver, core hooks (`db`, `ui`, `story`, `texture`, `bundle`, `graphics`), and NDK r27c + Host ASan/UBSan CI. | PR #1, #2, #3 (`Runtime CI`) | **DONE (Merged & Verified)** |
| **Phase 2** | Pack Spec v1 & Compiler | Open Schema v1 pack format (`eris-pack.json`, tiered `core` + `textures` ZIPs, SHA-256 checksums), `eris-compiler` Python CLI (`eris-compile`), XUnity corpus parser (zero credit-stripping), `text_settings` `**`/`*` contract parity, `Pack CI`, and MasterDB Git LFS / `texture_test_mode` support. | PR #4, #6, #9 (`Pack CI`) | **DONE (Merged & Verified)** |
| **Phase 2.5 (Track A)** | MasterDB Rotation Resilience | Rotation-resilient MasterDB de-obfuscator, multi-generation `master_tables.json` overlay (`1,000` baseline + `744` overlays = `1,744` mappings, `176,170` entries), and SQL parser hardening so Priconne JP DB hash rotations do not break translations. | PR #8 | **DONE (Merged & Verified)** |
| **Phase 3** | **3A · Patcher Core, Bridge & CLI** | Shared `patcher-core`, `game-bridge` DEX (`ErisApplication`, `ErisBootstrap`, `ErisDocumentsProvider`), AGPL-3.0-isolated Rust `senbei-bridge` (`libsenbei_jni.so`, 16 KB ELF), Path 1 `patcher-cli`, `Patcher CI`, 3-Way Pack Contract, and real stock v327 unpack/patch smoke gate. | PR #5, #7 (`Patcher CI`) | **DONE (Merged & Verified)** |
| **Phase 3** | **3B · Non-Root Android App** | Clean-sheet Priconne-only Jetpack Compose Android app (`dev.imaterial.cornelia.eris`), 1-tap on-device Senbei unpacking, Android Installer / Shizuku / Save / Share delivery, Keystore backup/import, non-root `Android/media` + SAF `Internal Storage Mode`, and R8 + Senbei/AGPL-free APK gates. | PR #10 (`3987c275`) | **DONE (Merged & Verified)** |
| **Phase 4** | **4A-1 · Story Swap, Alignment & ConstText** | Typed IL2CPP probes & `[330]` observation logging, deferred Unity `6000.0.75f1` version query, `DeleteFile*`-guarded sync `storydata_*.unity3d` swap (`story_bundles/android/`, `2,367` target-13 bundles), `StoryHook` `CommandStruct` (`stride=24`) alignment + GC-barrier staged writes, `ConstText.Format` provenance + `--fetch-const-text` (`5,508` entries) with TruthVersion fallback, and `PT_GNU_EH_FRAME` `< 16 B` Dobby hook guard (fixing P0 Tutorial Story 21/22 `SIGABRT`). | PR #11, #13, #14, #18 (`1742c515`) | **DONE (Live Verified on MuMu Android 15)** |
| **Phase 4** | **4A-2 · Platform Layer, Module Registry & `mod_story_instant_auto`** | Cross-platform layering (`runtime/src/platform/android/` vs platform-neutral `runtime/src/{core,data,hook,hooks,il2cpp,modules,unity}/`), built-in `runtime/src/modules/` registry, non-destructive `config.json` `"modules"` parser/serializer, `mod_story_instant_auto` (instant VN reveal + voice-aware `ms_per_char` Auto timer), plus PR #19 polarity fix (`IsEnableFeedPage` busy polarity + weak-handle self-healing `BacklogOpen` + non-spammy `DEBUG` transition telemetry). | PR #16, #18, #19 (`10d86af7`) | **MERGED & CI-GREEN — Awaiting Final `#0 Eris_Test` QA (`C2`/`C3`)** |
| **Phase 4** | **4B-1 · UI Rebrand & Runtime Config Editor** | Rebrand to `Eris: Priconne Re:TL Localify Android`, Astral Purple Dark-default 4-tab UI (`About`, `Home`, `Patcher`, `Advanced`), Portrait default + Portrait/Landscape splashes (`docs/design/`), full-bleed Eris icon, live Priconne JP `Launch` pill, Sponsor dialog (`FUNDING.yml`), cached 24h+ETag `ContributorsClient`, Translation Update diff dialog, non-destructive atomic `RuntimeConfigStore`, Storage-Mode mismatch detection (`InstalledGame` + `Match game`), and `:app:testDebugUnitTest` in CI. | PR #12, #15 (`2c6feb8e`) | **DONE (Live Verified on MuMu Android 15)** |
| **Phase 4** | **4B-2 · Interconnected UX Guardrails & Scoped Reset** | `SystemHealth` live state, auto-collapsing 4-step `SetupReadiness` strip, `PackPills` (`Core`, `Full Stories (2,367)` vs `Lean`, `Textures`, `Fonts`, `ConstText`), 1-tap `StorySwap` prerequisite recovery (`Enable required`, `Import Full pack`), persistent `FontRisk` banner (`Disable risky mode`), dimmed child controls, non-destructive per-category & per-plugin `Reset defaults` with 1-tap Snackbar `Undo`, plus PR #19 race-free `packLock` immediate `PackPills` refresh & `Patcher CI` auto-build on `main` `runtime/**` merges. | PR #17, #19 (`10d86af7`) | **MERGED & CI-GREEN — Awaiting Final `A3` Refresh Check on `#0 Eris_Test`** |
| **Phase 4** | **4C · Fixup Modules, Texture/Font Delivery, W5 UX & Hardware Sign-Off** | 1. Isolated runtime modules (`mod_ui_regex` linear-time + LRU cache for dynamic UI like `ダウンロード中 10.35%`, `mod_unit_search_alias`, `mod_battle_skill_bubble`, `mod_skill_boss_layout`).<br>2. Texture & Font upgrades (`Material.SetTexture(string/int)` + `_AlphaTex` hooks, `(bundle_scope, name)` lookup + offline 2-location CDN mapper `eris-compile map-texture-scopes` for `Texture/` + `Other/Alpha/`, per-sprite atlas resilience, Android target-13 native font delivery).<br>3. **W5 Localify UX** (dual-bar `Initializing` pack download/extract progress in `patcher/app/`, non-blocking `liberis.so loaded.` cold-boot toast pill in `patcher/game-bridge/`, Android 15 signing-key export guidance).<br>4. Production release prep (flip `texture_test_mode` -> `false`, default `full_stories` evaluation) & **physical non-root ARM64 phone sign-off**. | Not started yet | **NEXT UP (After `10d86af7` QA Passes)** |
| **Phase 5** | **Windows Native Runtime (`eris.dll`)** | Implement `runtime/src/platform/windows/` proxy DLL (`version.dll` / `dxgi.dll`) + Dobby/MinHook + Windows CI sharing 100% of `runtime/src/{core,data,il2cpp,hooks,modules}/` and Schema v1 packs — cleanly retiring BepInEx + XUnity.AutoTranslator on Windows DMM/PC. | Not started yet | **PLANNED** |
| **Phase 6** | **iOS Compatibility Adapter** | Implement `runtime/src/platform/ios/` `.dylib` adapter, evaluate `W^X` / non-jailbroken sideload/TrollStore hook strategy, and define IPA packaging contract sharing `eris_core` and Schema v1 packs. | Not started yet | **PLANNED (Longer Term)** |

---

## 2. Empirical Baseline Verified on MuMu Android 15 (`#0 Eris_Test`, JP `12.10.0` / `330`)

### Confirmed Working Live (Through `main@1742c515` + Automatic CI on `main@10d86af7`)
- **Patcher & Packaging:** 1-tap on-device Senbei unpack, in-place v330 XAPK repatch, non-root `Android/media` storage, signing key backup/restore (`Documents`), automatic `Patcher CI` build on `main@10d86af7` (Run `52415871093`, artifact `18100267447`).
- **Runtime Core (`liberis.so`):** `64`–`67` Dobby hooks with `PT_GNU_EH_FRAME` `< 16 B` span protection, `45/46` `Il2CppApi` symbols (`required_missing=0`), `Unity version 6000.0.75f1`, `176,170` MasterDB entries (`1,744` table hashes), `5,508` ConstText entries, `67,889` UI path entries, `192,290` story dict entries, `2,363` lazy JSON stories, `2,367` verified Android binary story bundles (`full_stories=true`).
- **Live Story & Tutorial Playback:**
  - Tutorial Battle Wave 1 (`Story 21`, `edits=16`) & Wave 2 (`Story 22`, `edits=16`) rendered translated EN Kokkoro dialogue with zero crash (`0` `SIGABRT`).
  - Full Stories sync binary swap selected `storydata_2000007.unity3d` (`selected script, no writes`) and rendered clean EN dialogue in main box and Backlog.
  - Instant reveal (`FinishTypeWrite(true)`) logged clean single completions (`count=1`).
- **Phase 4B-2 UX:** `SetupReadiness`, `PackPills`, `StorySwap` prerequisite recovery, `FontRisk` (`Disable risky mode`), dimmed disabled parents, and all 5 scoped Resets + 1-tap Undo verified byte-for-byte on Android 15.

### Explicitly `UNVERIFIED` (Pending Final `#0 Eris_Test` QA Run on `main@10d86af7`)
1. `A3`: Immediate `PackPills` transition (`No textures` <-> `Textures`) right after local import without reopening Eris (PR #19 `packLock`).
2. `C2`: Live multi-page `StoryAuto` advance, open `MENU` drawer compatibility (`menu=1`, `mask=0x0`), Back log pause/resume (`mask=0x1` -> `0x0`), manual tap cancel (`reason=manual`), and choice handling (`reason=choice`) after PR #19's `IsEnableFeedPage` polarity fix.
3. `C3`: Controlled `40` vs `60 ms/char` unvoiced advance and `IsVoicePlay()` `1->0` + `300 ms` post-voice pad verified via PR #19's `DEBUG` transition logs.
4. `C1` (`storydata_2000005` 32-block check) and `Story 11` (Prologue) if reachable on route.
5. Physical non-root ARM64 Android phone hardware sign-off (scheduled for Phase 4C).

---

## 3. Owner Wishlist & Architectural Pillars (W1–W5)

- **W1 · First-Class `storydata_*.unity3d` Binary Asset Swap:** *Delivered in Phase 4A-1 (PR #11/#13/#18) and live-verified on `storydata_2000007` (`2,367` Android bundles).* Keep Schema v1 / `0.1.0` compatibility; revisit target-19 Win64 (`1419001..1419004`) conversion only if JSON fallback shows a demonstrated gap.
- **W2 · Isolated Built-in Modular Architecture (`runtime/src/modules/`):** *Framework + `mod_story_instant_auto` delivered in Phase 4A-2 (PR #16/#19).* Remaining Phase 4C modules: `mod_ui_regex`, `mod_unit_search_alias`, `mod_battle_skill_bubble`, `mod_skill_boss_layout` (plus optional `mod_bundle_swap` policy wrapper).
- **W3 · Rebrand, Gakumas-Inspired Astral Purple UI & Interconnected UX (`patcher/app/`):** *Delivered in Phase 4B-1 & 4B-2 (PR #12/#15/#17/#19).* Includes Portrait/Landscape splash, live JP Launch pill, Sponsor (`FUNDING.yml`), cached Contributors, `RuntimeConfigStore`, Storage-Mode mismatch banner, `SetupReadiness`, `PackPills`, dependency guardrails, and per-category/per-plugin `Reset defaults` + Undo.
- **W4 · Cross-Platform Compatibility (Android -> Windows -> iOS):** *Platform layering boundary enforced in Phase 4A-2 (`runtime/src/platform/android/` vs platform-neutral `eris_core`).* Windows (`Phase 5`) and iOS (`Phase 6`) adapters plug into `platform/services.h` + `hook/hook_engine.h`.
- **W5 · Localify-Style Dual-Bar Loading UI & `liberis.so loaded.` Boot Toast:** *Scheduled for Phase 4C.*
  1. Dual-bar `Initializing` progress (`Stage X/Y` + `Asset/File A/B`, e.g., `43/113`) for pack download/verify/extract in `patcher/app/`.
  2. Non-blocking dark floating cold-boot toast pill (`liberis.so loaded.` + Eris icon) strictly inside `patcher/game-bridge/` (`platform/android/`).
  3. Optional pre-launch delta asset-sync evaluation (non-root compatible, never blocking offline play).

---

## 4. Standing Engineering, QA & Governance Contracts

1. **Protected Paths:** Never modify `Archive/` or `Apk/` in feature PRs; never commit raw Cygames JP text, SQLite DBs, proprietary APKs/icons, or signing secrets.
2. **Hygiene & Licensing:** Keep `patcher/app/` 100% Priconne-only and preserve strict AGPL-3.0 isolation (`patcher/senbei-bridge/`, `-PerisIncludeSenbei=true|false`). Owner license choice remains deferred ("no comment") — keep build wording factual/neutral.
3. **Sponsor Handles (`FUNDING.yml`):** Ko-fi (`imaterial`), Patreon (`imaterial`), PayPal (`paypal.me/CorneliaCrimson`).
4. **Automated Emulator QA Policy:**
   - Strictly target existing MuMuPlayer `#0 Eris_Test` (Android 15, `127.0.0.1:16384`); never create VMs or touch `#1 Android Device` (Android 12).
   - Never run `adb shell uiautomator dump` (known MuMu x86_64 `Shutdown thread` SIGSEGV bug); use `screencap`, `input`, `dumpsys`, and `logcat`.
   - Commit ONLY lightweight evidence directly to `ImaterialC/A` (`report.md`, `eris.log`, focused logcat excerpts, small `config*.json`, key PNGs — zero `.apk`/`.xapk`/`.zip`/`.mp4`).

---

## 5. Key Pinned Documents in `ImaterialC/A`

- **Phase 4A Plan (Rev 2):** `ImaterialC/A@1f9f5159` — `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`
- **Phase 4B Plan (Rev 2):** `ImaterialC/A@7288b737` — `Eris/Plans/2026-12-28_Phase4B-UI-Overhaul-and-Module-Config-Plan.md`
- **Phase 4B-2 UX & Reset Spec:** `ImaterialC/A@9c38c869` — `Eris/Plans/2026-12-29_Phase4B-Interconnected-UX-and-Reset-Defaults-Spec.md`
- **PR #19 `StoryAuto` Stall Plan (Rev 2):** `ImaterialC/A@aa3bb4f9` — `Eris/Plans/2026-12-29_StoryAuto-Stall-and-QAPolish-Plan.md`
- **PR #16 & #17 Exact-HEAD Audit:** `ImaterialC/A@1797b731` — `Eris/Reviews/2026-12-29_Phase4A2-4B2-PR16-PR17-Audit.md`
- **PR #18 Tutorial Crash Fix Handoff:** `ImaterialC/A@84e4d530` — `Eris/Reports/2026-12-29_Tutorial-Story-Crash-Fix-Handoff.md`
- **PR #19 Exact-HEAD Audit:** `ImaterialC/A@206535b9` — `Eris/Reviews/2026-12-29_PR19-StoryAuto-Stall-Fix-Audit.md`
- **Latest QA Runs (`#0 Eris_Test`):** `ImaterialC/A@ac484c89` (`1742c515`) & `ImaterialC/A@8577fecf` (`10d86af7` preflight)
