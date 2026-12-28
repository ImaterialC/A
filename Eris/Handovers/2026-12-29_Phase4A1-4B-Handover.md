# Project Eris — Session Context Handover (Post-PR #14: Phase 4A-1 Fixes + Phase 4B UI Polish)

- **Date:** 2026-12-29 (WIB)
- **Project:** **Eris: Priconne Re:TL Localify Android** — Clean-sheet, Priconne-only non-root localization runtime (`liberis.so`), multi-language pack compiler (`eris-compile`), and 1-tap self-patcher + pack/config manager app (`dev.imaterial.cornelia.eris`) for *Princess Connect! Re:Dive JP* (`jp.co.cygames.princessconnectredive`, target `12.10.0` / `330`), designed for future cross-platform compatibility (**Android -> Windows -> iOS**) to eventually retire BepInEx/XUAT on Windows.
- **Active Role:** Lead Project AI (Web AI with GitHub MCP)
- **User Language & Preferences:** Indonesian for chat; English for code, commits, PRs, and Agent prompts. Owner explicitly welcomes candid pushback, critiques, and better alternatives. License choice is currently **deferred ("no comment")** — keep build-flavor wording factual/neutral until owner decides.

---

## 1. Working Contract & Git Permissions

- **Coordination Repo (`ImaterialC/A`):** Authorized to read/write plans (`Eris/Plans/`), reports (`Eris/Reports/`), and handovers (`Eris/Handovers/`) directly on `main` via GitHub MCP; always link commit-pinned references.
- **Target Repo (`ImaterialC/Eris`):**
  - Keep `main` clean (feature branch -> PR -> green CI -> squash/merge).
  - **Protected paths:** Never modify `Archive/` or `Apk/` in feature PRs.
  - **Hygiene / Copyright / Security:** Never commit raw Cygames JP text, SQLite DBs, proprietary APKs/icons, or signing secrets. Keep `patcher/app/` 100% Priconne-only (zero Umamusume/Tracen/Hachimi/UPE/libsu tokens) and preserve strict AGPL-3.0-only isolation (`patcher/senbei-bridge/`, `-PerisIncludeSenbei=true|false`).
  - **Cross-Platform Layering:** Keep `runtime/src/{core,data,il2cpp,hooks,modules}/` platform-neutral C++17 (no JNI/Win32/Obj-C in shared code); isolate OS glue under `platform/{android,windows,ios}/`.
- **Local Host Caveat:** Owner's Windows workstation (`D:\Eris`) lacks JDK 21, Android SDK/NDK, Rust/Cargo, and CMake/CTest on PATH (also note editable Python install previously pointed at `D:\Eris-TrackA\compiler`; use `PYTHONPATH="D:/Eris/compiler"` or reinstall editable in `D:\Eris`). **GitHub Actions (`ubuntu-latest`)** is the primary build and verification engine.
- **Honest Verification Rule:** Never claim emulator/hardware playback or CI-omitted checks passed without direct evidence; keep untested runtime/device items explicitly marked `UNVERIFIED`.

---

## 2. Exact Pinned Repository State (Verified Live 2026-12-29)

- **Primary Repo:** `ImaterialC/Eris`
- **`main` HEAD:** `5625fc81955f377174022a98d423d3fb176b5c16` (PR #14 merged 2026-12-28 16:00 UTC)
- **Open PRs / Open Issues:** `0` open PRs, `0` open issues.
- **Remote Branches:**
  - `main` @ `5625fc81955f377174022a98d423d3fb176b5c16`
  - `chore/update-archive-refs` @ `9562ebbe6be61a37dcc4bace6f3e1d32a782a490` (stale housekeeping branch; safe to delete once confirmed unneeded)
- **Active Config / Build Caveats:**
  - `compiler/profiles/priconne-retl-en.json` keeps `"texture_test_mode": true` (`AtlasTitle` + `Banner/` only) for lightweight test packs. Flip to `false` (or `--full-textures`) before official release.
  - `min_runtime_version` stays `0.1.0` (Schema v1); Android numeric story bundles (`2,367` target-13 files) are staged additively under `story_bundles/android/` beside `bundles/` only when `Pack CI` runs with `full_stories: true` (scheduled runs remain lean).
  - `patcher/app/` `applicationId` stays `dev.imaterial.cornelia.eris` (preserving signing/upgrade continuity) while display name is `Eris: Priconne Re:TL Localify Android`.
  - Design assets are neatly organized under `docs/design/` and `docs/design/ref_gakumas/`.
  - Owner's verified sponsor handles (`FUNDING.yml`): Ko-fi (`imaterial`), Patreon (`imaterial`), PayPal (`paypal.me/CorneliaCrimson`).

---

## 3. Completed Milestones (Merged & CI-Green on `main` @ `5625fc81`)

1. **Phase 1–3B (PR #1–#10, through `3987c275`):** Clean-sheet C++17 runtime (`liberis.so`, Dobby `0c29f641`, 16 KB ELF), Pack Spec v1 + `eris-compile`, Track A rotation-resilient MasterDB de-obfuscator (`176,170` entries, `744` overlays), `game-bridge` (`ErisApplication` / `ErisBootstrap`), AGPL-isolated `senbei-bridge`, `patcher-core`, `patcher-cli`, and clean-sheet Priconne-only Android app (`patcher/app/`).
2. **Phase 4A-1 (PR #11 @ `b8a267ba`):** Typed IL2CPP method/field reflection + `[330]` observation logging, deferred `Application.get_unityVersion()` on `UIPanel.LateUpdate`, `DeleteFile*`-guarded sync story bundle swap (`story_bundles/android/`, `enable_story_bundle_swap`), `StoryHook` staged GC-barrier writes, `ConstText.Format` provenance fix + `Pack CI` `--fetch-const-text` (`5,508` entries), and compiler Android target-13 font filtering.
3. **Phase 4B UI Overhaul (PR #12 @ `666cffab`):** Rebranded to `Eris: Priconne Re:TL Localify Android`, Astral Purple Dark-default Gakumas-inspired 4-tab UI (`About`, `Home`, `Patcher`, `Advanced`), collapsible gradient cards, Translation Update diff dialog, Sponsor dialog (`FUNDING.yml`), cached 24h+ETag `ImaterialC/PriconneRe-TL` contributors (`ContributorsClient`), non-destructive atomic `RuntimeConfigStore` for `<ErisDir>/config.json` (Android/media + SAF), and root design assets moved to `docs/design/`. (`Patcher CI` 6/6 PASS.)
4. **Phase 4A-1 JP 330 Trace Fixes (PR #13 @ `04b64d6b`):** Fixed all 4 defects found in the live MuMu Android 15 (`12.10.0`) trace (`eris (1).log`):
   - `EnsureStoryListLayout()` isolated live `storyItems`/`storySize` from open generic defaults, added `il2cpp_class_from_il2cpp_type` & `il2cpp_array_element_size` fallbacks, and logs exact layout rejection reasons.
   - `StoryLoad` RAII scope propagates parser script digest from nested `loadStoryDataImmidately` to distinct `loadStoryAndLipsyncDataMain` list returns.
   - `StoryCommandPrint.setPrintText` matches `EventDelegate.Callback` (dotted/plus/slash).
   - `IndexStoryAssets()` logs exact reasons for 0/rejected Android bundles (+ host tests in `test_translation_store.cpp`). (`Runtime CI` + `Pack CI` 4/4 PASS.)
5. **Pack CI TruthVersion Recovery (PR #14 @ `5625fc81`):** Added retry/backoff + fallback to `Expugn/priconne-database` `version.json` + optional manual `truth_version` pin in `.github/workflows/pack-ci.yml` after the primary JP version endpoint returned HTTP 520.

---

## 4. Active Slice Status & Empirical MuMu Android 15 (`12.10.0` / `330`) Findings

### Verified on MuMu Android 15 (`eris (1).log` from PR #11 build)
- `liberis.so` cold-booted cleanly with **61 Dobby hooks**, `43/44` `Il2CppApi` symbols (`required_missing=0`), `Unity version 6000.0.75f1`, `const_text=5508`, `master=176170`, `guarded delete routes 3/3`, `parser=1`, `sync opt-in=1`.
- Confirmed `AssetBundle.LoadFromFileAsync*` is **absent** on Android `330` — game loads `storydata_2000003.unity3d` **100% synchronously** via `LoadFromFile/1` -> `LoadFromFile_Internal` (`/data/data/.../files/a/<sha1>`).
- Confirmed live hits for Phase 4A-2 targets: `updateAutoPlayStory`, `onClickNextCommand(false)`, `StoryCommandVo.OnPlayEnd`, `StartStory`, `SetCommandParam`, plus `FinishTypeWrite` resolved.

### Active Friction & In-Flight Work (End of Session)
1. **MuMu Post-PR #12/#13 Re-Test Hit Storage-Mode Mismatch:**
   - User tested the Phase 4B UI APK on MuMu; `Internal Storage Mode` was toggled **ON** at one point, then toggled back **OFF** (`Android/media` `Storage OK` + pack imported), leaving the installed game APK displaying unmodded JP title screen with `No runtime log available` (most likely because Priconne JP was patched while `Internal Storage Mode` was ON, embedding `assets/eris_internal_storage` so the game reads `/data/data/.../files/Eris` instead of `Android/media`).
   - Action given to user: repatch Priconne JP once with `Internal Storage Mode = OFF` (and if still blank/JP, capture `adb logcat` for `ErisApplication` / `Eris` / `UnsatisfiedLinkError`), plus run `Pack CI` with `full_stories: true` to test PR #13 `storydata_2000003` JSON fallback and sync bundle swap.
2. **Phase 4B UI Polish Prompt Issued (Awaiting Smart Agent Execution on `fix/phase4b-ui-polish`):**
   - **Portrait default orientation** (+ optional Portrait/Auto toggle in `Advanced`) because MuMu landscape squished the settings view. *(Owner also plans to supply a dedicated landscape splash artwork later.)*
   - **Clear Launch button:** Replace cryptic `›` FAB with an extended purple pill showing Priconne JP's live installed icon (`PackageManager.getApplicationIcon`, fallback Play icon) + `"Launch"` text.
   - **Full-bleed Eris launcher icon** (fix oversized dark border on `ic_launcher_foreground.png`) and replace generic star icon on `About` tab with Eris avatar/dedicated icon.
   - **Storage-Mode mismatch detection:** Detect installed game's `$GAME.eris.documents` provider via `PackageManager.resolveContentProvider` and display an explicit warning banner when installed game mode conflicts with app mode.
   - **CI coverage:** Add `:app:testDebugUnitTest -PerisIncludeSenbei=false` to `.github/workflows/patcher-ci.yml` so `RuntimeConfigStoreTest` runs automatically.

### Explicitly `UNVERIFIED` Items
1. Live MuMu `330` trace & playback on **PR #13** (`04b64d6b`): `CommandStruct stride=...`, `[Story] session=...`, `Installed 'setPrintText'`, JSON fallback on `2000003`, and guarded sync swap with `full_stories: true` pack (`[Story] Verified 2367 Android bundles` + `[330] inherited script`).
2. Live `Pack CI` `workflow_dispatch` (`full_stories: true`) after **PR #14** (`5625fc81`).
3. `fix/phase4b-ui-polish` PR implementation, `:app:testDebugUnitTest`, and MuMu/physical ARM64 UI verification.
4. Physical non-root ARM64 Android phone sign-off.

---

## 5. Immediate Next Actions (Ordered)

1. **Review & Merge `fix/phase4b-ui-polish` (PR #15):** When Smart Agent returns its handoff report/PR, audit diff + green `Patcher CI` (including `:app:testDebugUnitTest`), merge to `main`, and add owner's landscape splash (`res/drawable-land-nodpi/splash_eris.webp`) when provided.
2. **Verify Phase 4A-1 Exit on MuMu Android 15 (`330`):** Inspect user's `eris.log` from repatched `04b64d6b`+ (`Internal Storage Mode = OFF`) for both JSON fallback and `full_stories: true` sync swap on `storydata_2000003`.
3. **Execute Phase 4A-2 (per Rev 2 §6 `ImaterialC/A@1f9f5159`):** Move Android platform services behind `runtime/src/platform/android/`, add platform-neutral `runtime/src/modules/` registry + `config.json` `"modules"` parser/preserver, and implement **`mod_story_instant_auto`** (instant text reveal + voice-aware anti-freeze / anti-0ms-skip `ms_per_char` Auto Story timer, wired to the sliders already built in Phase 4B UI).
4. **Plan & Execute Phase 4C:**
   - Isolated fixup modules: `mod_ui_regex` (curated linear-time + cache), `mod_unit_search_alias` (`UnitSort.MatchSearchFilter` + `unit_names.txt`), `mod_battle_skill_bubble`, `mod_skill_boss_layout`.
   - Texture & font upgrades: `Material.SetTexture(string/int)` + `_AlphaTex` hooks, `(bundle_scope, name)` lookup + offline 2-location CDN auto-mapper (`eris-compile map-texture-scopes` covering both `Texture/` and `Other/Alpha/` AlphaSwap against owner's complete local CDN dump), per-sprite atlas overlay resilience, and Android-native font delivery.
5. **Phase 5 & 6 (Cross-Platform Roadmap):** Windows native runtime (`platform/windows/`) retiring BepInEx/XUAT, followed by iOS adapter (`platform/ios/`).

---

## 6. Key Pinned Documents in `ImaterialC/A`

- Phase 4 Master Roadmap & Wishlist: `ImaterialC/A@2e366fc04d7b4e691f83e5dd08ffaea1011951f2` — `Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`
- Phase 4A Story Swap & Modular Runtime Plan (Rev 2 — READY): `ImaterialC/A@1f9f5159a99735999cb74c7f4e846450fb02301b` — `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`
- Phase 4B UI Overhaul & Module Config Plan (Rev 2 — READY): `ImaterialC/A@7288b73793b8d1d2048ae78d06552f9acc8f1382` — `Eris/Plans/2026-12-28_Phase4B-UI-Overhaul-and-Module-Config-Plan.md`
- Phase 4A-1 Implementation Handoff: `ImaterialC/A@7c8508fadfa18fa8932b1ce3d4b5f9e8785085cc` — `Eris/Reports/2026-12-28_Phase4A-1-Implementation-Handoff.md`
- Phase 4A-1 JP 330 Trace Fixes (PR #13): `ImaterialC/A@49a067ae927e2a18f83634eec992d6c0d852dee0` — `Eris/Reports/2026-12-28_Phase4A-1-Trace-Fixes.md`
- Phase 4B UI Implementation (PR #12): `ImaterialC/A@fefa21c223333922f90a98b03b60f8a4d5accd57` — `Eris/Reports/2026-12-28_Phase4B-UI-Implementation.md`
- Pack CI TruthVersion Recovery (PR #14): `ImaterialC/A@99b4d3e7dea106df9285549a6192fa9395bb62d9` — `Eris/Reports/2026-12-28_Pack-CI-TruthVersion-Fix.md`
- Previous Session Handover: `ImaterialC/A@8b743313a41e34941918c4199e16c7eebd5a5d35` — `Eris/Handovers/2026-12-28_Phase4-Testing-Ready_Handover.md`
