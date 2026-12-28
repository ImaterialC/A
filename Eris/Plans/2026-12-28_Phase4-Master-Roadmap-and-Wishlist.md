# Project Eris — Phase 4 Master Roadmap, Wishlist & Cross-Platform Direction

- **Date:** 2026-12-28 *(Updated 2026-12-29 with W5 Localify Loading/Toast UX, PR #11–#15 status, and live 330 trace findings)*
- **Status:** Active Roadmap & Handoff Anchor (self-contained for any AI collaborator)
- **Target Repo Baseline:** `ImaterialC/Eris` (`main` @ `5625fc81955f377174022a98d423d3fb176b5c16`, PR #15 `9a564d18343da3400e545fef0ef79931caea78a4` in review/CI)
- **Latest Handover:** `ImaterialC/A@26163cd7` (`Eris/Handovers/2026-12-29_Phase4A1-4B-Handover.md`)
- **Owner / Maintainer:** ImaterialC (Cornelia)
- **Target Rebrand (Android):** **Eris: Priconne Re:TL Localify Android** (`applicationId` remains `dev.imaterial.cornelia.eris` to preserve signing/upgrade continuity)

---

## 1. Empirical Phase 4 Baseline (MuMu Android 15, Priconne JP `12.10.0` / `330`)

Verified from live MuMu Android 15 runs (`eris.log` + in-game screenshots, `2026-12-28` -> `2026-12-29`):

### Confirmed Working
- 1-tap on-device Senbei unpack (`libsenbei_jni.so`), `ErisApplication` -> `liberis.so` cold-boot, `libsigner.so` / server check bypass, non-root `Android/media/jp.co.cygames.princessconnectredive/Eris/` storage.
- `61` Dobby hooks installed (`43/44` `Il2CppApi` symbols, `required_missing=0`), Unity version `6000.0.75f1` resolved cleanly on `UIPanel.LateUpdate`.
- Pack load: `176,170` MasterDB entries (`1,744` table hash mappings = `1,000` baseline + `744` Track A overlays), `5,508` `const_text` entries, `70,408` UI path entries, `192,290` story dict entries, `2,363` indexed stories, `437` text settings, `3,817` bundle keys (`347` bundles).
- In-game visual confirmation: `AtlasTitle` EN swap works on Title Screen; static UI dialogs (`Download Settings`, `Cancel`, `OK`) translate.
- **Confirmed on PR #13 (`04b64d6b`, 2026-12-29):**
  - `EnsureStoryListLayout()` succeeded live on `330`: `Name +16`, `Args +24`, `Category +32`, `Number +36`, `CommandStruct stride=24 alignment=8 enums=4/4`.
  - `AssetBundle.LoadFromFileAsync*` is absent on `330`; story bundles load 100% synchronously via `LoadFromFile/1` -> `LoadFromFile_Internal`.
  - `Tutorial.StartStory` lazily loaded `story 11 (4 blocks)` and aligned (`aligned=1 pages=4 edits=26`).

### Active Defects & Gaps Observed (2026-12-29)
1. **P0 — Live Crash on Tutorial Story 11 (`0000011`) right after JSON `Apply()` (`edits=26`):**
   - Immediately after `[Story] session=2 id=11 list=0x7d502fdef510 aligned=1 pages=4 edits=26` inside `Tutorial.StartStory`, the game crashed before `SetCommandParam`/`setPrintText` logged. See full forensic report: `Eris/Reports/2026-12-29_Story11-Crash-and-330-Trace-Triage.md`.
2. **P1 — Three-List `StoryLoad` Inheritance Gap (`bundle_hook.cpp`):**
   - On `330`, `ConvertBinaryToCommandList` (`0x7d502fa0afc0`), `loadStoryDataImmidately` (`0x7d502fdef540`), and `loadStoryAndLipsyncDataMain` (`0x7d502fdef510`) each return a **distinct** `List<CommandStruct>` pointer. `StoryLoad::Finish` checks `known && *known == digest` on the `immediate` list, which misses when `loadStoryDataImmidately` copies/wraps the parser list, preventing digest inheritance to `loadStoryAndLipsyncDataMain` (blocking safe `Source::Replacement` classification for sync story swaps).
3. **Dynamic UI Strings & Font Delivery (Scheduled for Phase 4C):**
   - Non-`ConstText` dynamic strings (`高画質版（約1748MB）`, `ダウンロード中 10.35%`) need curated runtime regex (`mod_ui_regex`).
   - Windows target-19 font bundles return `null` on Android; Android-native target-13 font delivery deferred to Phase 4C.
   - `Material.SetTexture(string/int)` & `_AlphaTex` hooks + 2-location offline CDN texture scope mapper (`Texture/` + `Other/Alpha/` AlphaSwap) scheduled for Phase 4C.

---

## 2. Owner Wishlist & Architectural Decisions

### W1. First-Class `storydata_*.unity3d` Asset Swap
- Primary priority for asset swap: allow clean replacement of `storydata_*.unity3d` bundles (carrying `Elements.LipSyncRecord` and native command timing alongside translated story data).
- Compiler side: stage target-13 numeric story bundles (`2,367` files) additively under `story_bundles/android/` beside `bundles/` when `full_stories: true` (keeping `min_runtime_version = 0.1.0` and scheduled runs lean); revisit Win64 target-19 (`1419001..1419004`) conversion only if JSON fallback shows a demonstrated gap.
- Runtime side: `DeleteFile*` guards (`3/3` active on 330), `BuildAssetLocalCachePath*` / `AssetNameToCryptAtRelease` path association, parser script digest correlation across nested list copies, and opt-in sync swap (`enable_story_bundle_swap`) with original retry + quarantine.

### W2. Isolated Built-in Modular Architecture (`runtime/src/modules/`)
- Do **not** blindly port monolithic `PriconneTLFixup.dll`, and avoid Android SELinux-blocked external `.so` loading from shared storage.
- Structure optional runtime features as small, isolated **built-in C++ modules** under `runtime/src/modules/` with a uniform interface (`id`, `Install()`, `ApplyConfig()`), independent `config.json` blocks under `"modules": { ... }`, and safe per-module graceful degradation:
  1. **`mod_bundle_swap`** — `storydata` / `lipsyncothers` / `movie` redirection + `DeleteFile` guard policy.
  2. **`mod_story_instant_auto`** — **Remove VN typewriter effect (instant show-all)** and **fix Auto Story Mode** to prevent freezes and 0 ms skips via configurable per-module timing (`instant_text_reveal`, `auto_base_wait_ms`, `auto_ms_per_char`, `auto_min_wait_ms`, `auto_max_wait_ms`, `auto_post_voice_pad_ms`, voice-aware max wait). Use visible character count (tag-stripped), not language-specific syllable heuristics, for multi-language accuracy.
  3. **`mod_unit_search_alias`** — EN/alias character search (`UnitSort.MatchSearchFilter` + `Other/unit_names.txt`).
  4. **`mod_battle_skill_bubble`** — Battle skill-name bubble width expansion (`LifeGaugeController.IndicateSkillName`).
  5. **`mod_skill_boss_layout`** — Overflow/scroll fixes for skill & boss detail dialogs (`PartsDialogUnitSkillDetail` / `PartsMonsterDetailTextPlate`), preferring MasterDB 1:1 translation over legacy `_detailTextList` concatenation hacks.
  6. **`mod_ui_regex`** — Curated linear-time regex matcher (`ui_regex.json`, safe non-backtracking engine + literal pre-filter + LRU cache), invoked only after `ConstText` and exact lookup miss on JP text.

### W3. Rebrand & Gakumas-Localify-Inspired Android UI Overhaul (`patcher/app/`) — *Delivered in PR #12 + PR #15*
- **App Name:** `Eris: Priconne Re:TL Localify Android` (`dev.imaterial.cornelia.eris`).
- **Visual Theme:** **Astral Purple Dark default** (optional Light/System + Material You toggle), 4-tab layout (`About`, `Home`, `Patcher`, `Advanced`), Portrait default + Portrait/Auto orientation toggle, portrait & landscape splash (`docs/design/` -> `splash_eris.webp`), full-bleed Eris launcher icon, About Eris avatar, extended purple `Launch` pill with live Priconne JP icon, Sponsor dialog (`FUNDING.yml`: Ko-fi `imaterial`, Patreon `imaterial`, PayPal `paypal.me/CorneliaCrimson`), cached 24h+ETag `ImaterialC/PriconneRe-TL` contributors (`ContributorsClient`), Translation Update diff dialog, non-destructive atomic `RuntimeConfigStore` (`config.json`), and Storage-Mode mismatch detection (`InstalledGame.inspect` + `Match game` banner).

### W4. Cross-Platform Vision (Android + Windows + iOS Compatibility)
- **Strategic Goal:** One unified **Project Eris** architecture (shared C++17 `eris_core` + Schema v1 packs + shared `config.json` module schema) compatible across **Android**, **Windows (DMM/PC)**, and **iOS** — eventually retiring **BepInEx + XUnity.AutoTranslator** on Windows.
- **Clean Layering Boundary (enforce starting Phase 4A-2):**
  - `runtime/src/{core,data,il2cpp,hooks,modules}/` MUST stay **platform-neutral C++17** (zero JNI/Win32/Obj-C calls).
  - Isolate OS glue inside `runtime/src/platform/{android,windows,ios}/`.
- **Platform Feasibility:**
  - **Windows (Phase 5 — High Priority):** Native proxy DLL (`version.dll` / `dxgi.dll`) + Dobby/MinHook + identical `eris_core` hooks/modules + shared pack format.
  - **iOS (Phase 6 — Longer Term):** Shares `eris_core`, `data/`, and IL2CPP metadata; requires `.dylib` loader/tweak adapter and `W^X`-aware hook strategy.

### W5. Localify-Style Startup / Asset-Sync Loading Screen & Runtime Loaded Toast *(Added 2026-12-29)*
- **Owner UX Reference:** Fan-translator Localify startup screen (`Initializing` header + **two stacked horizontal progress bars**: top overall stage `2/2`, bottom per-file/asset counter `43/113`, plus a **dark rounded bottom toast pill** with character avatar icon + `lib<Name>.so loaded.`).
- **Why Important for Priconne:** Priconne translation packs involve many downloadable/extractable assets from GitHub/CDN repos (core pack, MasterDB, ConstText, textures tier, optional 2,367 Android story bundles). Clear dual-bar progress eliminates "is it frozen?" anxiety during initial download/extraction/sync, and an explicit boot toast confirms `liberis.so` attached cleanly on game launch without opening `eris.log`.
- **Target Implementation Surfaces (Keep `liberis.so` Platform-Neutral):**
  1. **Eris App Pack Download / Sync / Pre-Launch Flow (`patcher/app/`):** Upgrade the single indeterminate progress line during pack download/verify/extract/sync into a clean **Localify-style dual progress view** (Stage `X/Y`: Fetch Manifest -> Download -> Verify SHA-256 -> Extract/Install; Detail `A/B`: bytes or extracted file count, e.g. `43/113`, in Astral Purple theme) — optionally runnable as an auto-update check right before launching Priconne JP when enabled.
  2. **In-Game Cold-Boot Confirmation Toast (`patcher/game-bridge/` / `ErisApplication` -> Android-only):** Show a lightweight, non-blocking dark floating toast pill (`liberis.so loaded.` + pack version badge + Eris icon) on game startup after `ErisBootstrap` loads `liberis.so` cleanly (and optionally surface a fatal storage/load warning toast if `liberis.so` fails or pack is missing). Keep any Android `Toast`/View code strictly inside `game-bridge` / `platform/android/`, never in shared C++ runtime core.
  3. **Optional Future In-Game Asset Pre-Sync Screen (Evaluate in Phase 4C+):** If Eris ever supports direct repo/delta asset downloads at game launch (like `gakumas-localify` / `MarryKotone`), host the `Initializing` two-bar Activity strictly in `game-bridge` before handing off to Unity's `MainActivity`, respecting non-root storage mode (`Android/media` vs `Internal Storage Mode`) and never blocking offline play.

---

## 3. Execution Waves (Updated 2026-12-29)

| Wave | Status | Key Deliverables |
| :--- | :--- | :--- |
| **Phase 4A-1** | **In Live 330 Verification (P0 Crash Fix Needed)** | PR #11 (`b8a267ba`), PR #13 (`04b64d6b`), PR #14 (`5625fc81`) merged. Remaining exit blockers: fix Story 11 (`Tutorial.StartStory`) crash right after `Apply()`, fix 3-list `StoryLoad` digest inheritance for sync swaps, verify `full_stories: true` sync swap & JSON fallback cleanly on MuMu 330. |
| **Phase 4B** | **Implemented + Polished (PR #12 merged, PR #15 in CI)** | Rebrand, Astral Purple Dark 4-tab UI, Sponsor/Contributors, `RuntimeConfigStore`, Portrait default + landscape splash, Launch pill w/ JP icon, full-bleed icon, Storage-Mode mismatch banner, `:app:testDebugUnitTest` in CI. Pending: MuMu visual/interaction sign-off. |
| **Phase 4A-2 (Next after 4A-1 crash fix)** | **Planned (Rev 2 §6 `1f9f5159`)** | `runtime/src/platform/android/`, platform-neutral `runtime/src/modules/` registry + `config.json` `"modules"` parser/preserver, and `mod_story_instant_auto` wired to Phase 4B sliders. |
| **Phase 4C** | **Planned** | Isolated fixup modules (`mod_ui_regex`, `mod_unit_search_alias`, `mod_battle_skill_bubble`, `mod_skill_boss_layout`), texture hooks (`Material.SetTexture` + `_AlphaTex` + offline 2-location CDN scope mapper), Android-native font delivery, **W5 Localify-style dual-bar loading UI & `liberis.so loaded.` boot toast**, and physical ARM64 phone sign-off. |
| **Phase 5** | **Planned** | Windows native runtime (`runtime/src/platform/windows/`) retiring BepInEx + XUAT while sharing 100% of `eris_core` and Schema v1 packs. |
| **Phase 6** | **Planned** | iOS compatibility adapter (`runtime/src/platform/ios/`), `W^X` hook feasibility, IPA/TrollStore packaging. |

---

## 4. Resolved Owner Decisions (Reference)

1. **Sponsor Links (`FUNDING.yml`):** Ko-fi (`imaterial`), Patreon (`imaterial`), PayPal (`paypal.me/CorneliaCrimson`).
2. **Contributors:** Fetched dynamically via cached 24h + ETag GitHub API (`ContributorsClient`) from `ImaterialC/PriconneRe-TL`.
3. **License Choice:** Currently deferred ("no comment") — keep build-flavor wording factual/neutral (`Senbei · On-device` vs `AGPL-free`).
