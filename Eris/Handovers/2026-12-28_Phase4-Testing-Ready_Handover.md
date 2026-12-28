# Project Eris — Session Context Handover (Entering Phase 4 Device/Emulator Testing)

- **Date:** 2026-12-28
- **Project:** Project Eris — Clean-sheet, Priconne-only non-root Android localization runtime (`liberis.so`), multi-language pack compiler (`eris-compile`), and 1-tap Android self-patcher + pack manager app (`dev.imaterial.cornelia.eris`) for *Princess Connect! Re:Dive JP* (`jp.co.cygames.princessconnectredive`)
- **Active Role:** Lead Project AI (Web AI with GitHub MCP)
- **User Language:** Indonesian for chat; English for code, commits, PRs, and Agent prompts

---

## 1. Working Contract & Git Permissions

- **Coordination Repo (`ImaterialC/A`):** Authorized to read/write plans (`Eris/Plans/`), reports (`Eris/Reports/`), and handovers (`Eris/Handovers/`) directly on `main` via GitHub MCP; always link commit-pinned references.
- **Target Repo (`ImaterialC/Eris`):**
  - Keep `main` clean (feature branches -> PR -> green CI -> squash/merge).
  - **Protected paths:** Never modify `Archive/` or `Apk/` in feature PRs.
  - **Hygiene / Copyright / Security:** Never commit raw Cygames JP game text, SQLite DBs, proprietary APKs, or signing secrets. Keep `patcher/app/` 100% Priconne-only (zero Umamusume/Tracen/Hachimi/UPE/libsu) and preserve AGPL-3.0-only isolation (`patcher/senbei-bridge/`, `-PerisIncludeSenbei=true|false`).
- **Local Host Caveat:** Owner's Windows workstation (`D:\Eris`) lacks JDK 21, Android SDK/NDK, Rust/Cargo, and CMake/CTest on PATH. **GitHub Actions (`ubuntu-latest`)** is the primary build and verification engine.
- **Honest Verification Rule:** Never claim emulator/hardware behavior is verified from CI alone; keep untested runtime/device items explicitly marked `UNVERIFIED`.

---

## 2. Exact Pinned Repository State (Verified Live 2026-12-28)

- **Primary Repo:** `ImaterialC/Eris`
- **`main` HEAD:** `3987c275eeb3b7e0e0600f5829a83b4a3f2a5ca0` (PR #10 merged 2026-12-27)
- **Open PRs / Open Issues:** `0` open PRs, `0` open issues.
- **Remote Branches:**
  - `main` @ `3987c275eeb3b7e0e0600f5829a83b4a3f2a5ca0`
  - `chore/update-archive-refs` @ `9562ebbe6be61a37dcc4bace6f3e1d32a782a490` (stale housekeeping branch; superseded by owner's `f28de1b0` `upgrade` commit on `main`, safe to delete once confirmed unneeded)
- **Pinned Upstream & Toolchain Stack:**
  - `jmpews/Dobby` @ `0c29f641` (NDK r27c Android ELF `:lo12` relocations)
  - `Tenshou170/Senbei` @ `899badab75fd35a1d88602650bcf3c6ef4ba3460` (`senbei-engine` only, AGPL-3.0-only, 16 KB ELF via `build.rs` + `.cargo/config.toml`)
  - `ImaterialC/PriconneRe-TL` (default upstream EN corpus; default editable repo slug in Android Packs Manager)
  - `Expugn/priconne-database` (`master_jp.db` via Git LFS `media.githubusercontent.com/media/Expugn/priconne-database/master/master_jp.db`)
  - Build stack: JDK 21, Gradle `9.6.0`, AGP `9.4.1` (built-in Kotlin, no `kotlin-android`), Kotlin `2.4.21`, `compileSdk`/`targetSdk = 36`, `minSdk = 24`, `build-tools;36.0.0`, NDK `r27c`, Compose BOM `2026.03.00`, `ARSCLib 1.3.1`, `apksig 9.4.1`, `BouncyCastle 1.86`, `Shizuku 13.1.5`.
- **Important Active Config / Reference Caveats:**
  - **Temporary Lightweight Texture Testing Mode ON:** `compiler/profiles/priconne-retl-en.json` sets `"texture_test_mode": true`, `"test_include_atlas_stems": ["AtlasTitle"]`, `"test_include_texture_dirs": ["Banner"]` so test packs stay small instead of ~353 MB. Flip `"texture_test_mode": false` (or pass `--full-textures` / workflow input `full_textures=true`) before official release.
  - **Refreshed Reference Archive (`f28de1b0`):** Owner updated `Archive/DaringTact-main` (major changes incl. `android_gui.cpp`, `story_hook.cpp`, `ui_hook.cpp`, `texture_mgr.cpp`, `translation_mgr.cpp`, `master_tables.inl`), `Archive/HachiDroid-main` (`v1.2.2`), and added `Apk/jp.co.cygames.princessconnectredive-330-42191036-1797995577.apk` directly on `main` (`f28de1b0`). Diff has NOT yet been audited for Eris backports.

---

## 3. Completed Milestones (All Merged & CI-Green on `main`)

1. **Phase 1 — Android Runtime (`runtime/` -> `liberis.so`, PR #1–#3):** Clean-sheet C++17 runtime, zero-race `ErisBootstrap` JNI path handoff, metadata-first IL2CPP resolution (no hardcoded offsets/RVAs), CJK-safe provenance styling, sync+async AssetBundle swap (`crc=0`), host ASan/UBSan CTest, and NDK r27c `arm64-v8a`/`x86_64` 16 KB ELF CI (`.github/workflows/runtime-ci.yml`).
2. **Phase 2 — Open Pack Spec v1 & Compiler (`docs/specs/`, `compiler/`, PR #4, #6, #9):** `eris-compile` CLI, zero credit-stripping (`Caution Splash screen.txt` preserved in `ui_paths.json["*"]`), Unity 6000 `UnityFS` + UnityPy `Font` audit, `stories/index.json` + `trans_name`/`trans_text` timelines, normalized `"sprites"` atlases, `skip-ambiguous` texture quarantine, Git LFS `media.githubusercontent.com` resolution, toggleable `texture_test_mode` (`AtlasTitle` + `Banner/`), and `.github/workflows/pack-ci.yml`.
3. **Track A — Rotation-Resilient MasterDB De-Obfuscation (PR #8):** `compiler/data/master_anchors.json` (376 hashed-only SHA-256 `16-hex` entries, zero raw JP text in Git) + `master_deobfuscator.py` (372 logical tables / 744 active `Gen N`+`Gen N+1` aliases, 8 ambiguous hashes withheld, `unit_data` col `2` kana excluded; live EN pack produced 176,170 translated master entries across 354 tables) + host-testable `eris::text::ExtractTableNameFromSql()` in `runtime/src/core/text_utils.{h,cpp}` & `db_hook.cpp` query-state/warning hardening.
4. **Phase 3A — Shared Patcher Core, Game Bridge, Senbei Bridge & Path 1 CLI (PR #5, #7):** `patcher/game-bridge/` (`ErisApplication` extends `android.app.Application` directly to bypass deleted `lib__*.so`, reflects `EntryApplication.mContext`, main-process guard), `patcher/senbei-bridge/` (`AGPL-3.0-only` Rust crate: host `eris-senbei-cli` + 16 KB `libsenbei_jni.so`), `patcher/patcher-core/` (pure-JVM Kotlin APK/XAPK/manifest/DEX/16 KB align/v2+v3 sign + zero-API-quota Schema v1 Pack Manager), `patcher/patcher-cli/`, and `.github/workflows/patcher-ci.yml` (`three-way-pack-contract` + `smoke-327` 5/5 green on real stock `327`: 6/6 required + 21/22 optional `Il2CppApi` symbols, `zipalign -c -P 16 -v 4`, `apksigner verify`).
5. **Phase 3B — Clean-Sheet Priconne-Only Android App (`patcher/app/` -> `dev.imaterial.cornelia.eris`, PR #10):** Material 3 Compose 4-tab UI (`Home`, `Patcher`, `Packs`, `Settings`), 1-tap `SenbeiJniUnpacker` + `-PerisIncludeSenbei=false` AGPL-free build, `PatchingService` (`dataSync` FGS + `onTimeout()`), zero-reflection Shizuku `cmd package` `UserService`, `SessionPackageInstaller` + `SignaturePreflightCheck`, `XapkExporter`, `KeystoreManager`, `StorageAccessManager` (`MANAGE_EXTERNAL_STORAGE` `Android/media/` + opt-in strictly-jailed `ErisDocumentsProvider` Internal Storage Mode + local bundle ZIP import), and Android APK CI jobs (`android-app-apk` + `android-app-agpl-free`, 6/6 green on Run `52111700909` and post-merge Run `52113012278`).

---

## 4. Active Slice: Phase 4 — Emulator & Real-Device Testing

### Ready-to-Test Artifacts Built from `main` @ `3987c275`
- **Android App:** `eris-android-app-debug` (`18.6 MB`, `app-debug.apk`, Senbei + bundled `liberis.so`) from Patcher CI Run `52113012278`.
- **Lightweight EN Test Pack:** `eris-pack-en` (`1` artifact, `AtlasTitle` + `Banner/` + Track A MasterDB + core) from Pack CI Run `#20` (`3987c275`, Success, 3m 3s).

### Test Sequence Agreed With User
User is starting Phase 4 non-root testing on **MuMu Player (Android 15)** first (with root disabled, `>= 4–6 GB` RAM, `>= 2 GB` free disk, latest stock Priconne JP APK/XAPK, `app-debug.apk`, and direct bundle import of `eris-pack-en.zip`), before validating on a physical ARM64 Android phone.

### Explicitly `UNVERIFIED` Until Device/Emulator Results Arrive
1. On-device `libsenbei_jni.so` unpack latency and memory stability on ~310 MB `libil2cpp.so` (note: MuMu x86_64 ARM64 translation is slower and can cause Dobby inline-hook differences vs native ARM64 phones).
2. Cold-boot through `ErisApplication` -> `liberis.so` -> `il2cpp_init`, and whether `libsigner.so` or Cygames servers reject re-signed `330`+ builds.
3. Non-root Android 14–17 cross-app `MANAGE_EXTERNAL_STORAGE` writes to `Android/media/jp.co.cygames.princessconnectredive/Eris/translations/` followed by game reads (plus opt-in `ErisDocumentsProvider` Internal Storage Mode fallback).
4. In-game verification: `eris.log` load counts, `AtlasTitle`, `Caution Splash` credits (`Priconne TL Team`), MasterDB translations + preserved 50-on kana sorting, `Banner/` textures, font rendering (`font_base.unity3d` vs JP fallback), UI layout (`text_settings.json`), and Story dialogue/choices/log.
5. `SessionPackageInstaller` & zero-reflection Shizuku `cmd package` multi-split install/upgrade UX.
6. `workflow_dispatch` `smoke-327` re-run on `3987c275` (skipped on normal push/PR triggers).

---

## 5. Immediate Next Actions

1. **Diagnose User's MuMu Android 15 Test Output:** Inspect `eris.log`, Patcher Studio logs, UI screenshots, or `adb logcat` (`Eris`/`FATAL`/`SIGSEGV`) reported by the user. Distinguish MuMu ARM64-translation quirks from real bugs in `liberis.so`, `patcher-core`, `patcher/app`, or `compiler/`.
2. **Fix Any Phase 4 Regressions:** Ship minimal, surgical PRs on `ImaterialC/Eris` for any confirmed runtime/patcher/pack issues, then validate on a physical non-root ARM64 Android device.
3. **Optional Follow-Ups After Phase 4 Smoke Passes:**
   - Audit upstream `f28de1b0` diff (`Archive/DaringTact-main` & `Archive/HachiDroid-main v1.2.2`) for Android/Unity 6000 fixes worth cleanly adopting into Eris.
   - Delete stale remote branch `chore/update-archive-refs` (`9562ebbe`).
   - Prepare official release: flip `"texture_test_mode": false` in `compiler/profiles/priconne-retl-en.json` and set up signed release APK workflow.

---

## 6. Key Pinned Documents in `ImaterialC/A`

- Phase 3 Master Blueprint (Rev 3): `ImaterialC/A@bc1841269bee682912890cbb6a778ac969dd6809` — `Eris/Plans/2026-12-25_Phase3-Patcher-Plan.md`
- Phase 3B Android App Plan: `ImaterialC/A@d2229eb63f56142696b529bf86210a8fb0b7f24a` — `Eris/Plans/2026-12-25_Phase3B-Android-App-Plan.md`
- Track A MasterDB Rotation Plan (Rev 3): `ImaterialC/A@a54a67a4bb55c9ac244fee3dff605d4d9a0fa5f9` — `Eris/Plans/2026-12-25_MasterDB-Hash-Rotation-Plan.md`
- Track A Delivery & Hosted CI Report: `ImaterialC/A@ce7adb3b02f6fc5ecedfa058cc87e5f36d97ee68` — `Eris/Reports/2026-12-27_Track-A-Ready-for-PR.md`
- Phase 3B Implementation Report: `ImaterialC/A@4661e0a1700a02948afc99632e942562c1485b25` — `Eris/Reports/2026-12-27_Phase3B-Android-App-Implementation.md`
- Phase 3B PR #10 CI & Merge Report: `ImaterialC/A@9ffa8b94891f859bf53cb4e502168fdb4abd7323` — `Eris/Reports/2026-12-27_Phase3B-PR10-CI.md`
