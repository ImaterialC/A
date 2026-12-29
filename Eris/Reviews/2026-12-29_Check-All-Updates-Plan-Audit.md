# Audit — Unified "Check All Updates" & Automated GitHub Release Publishing Plan

- **Date:** 2026-12-29 (WIB)
- **Reviewer:** Lead Project AI
- **Target Plan:** `ImaterialC/A@6115eeab5800ce78fc85fdee81c5560eb3dee37b` (`Eris/Plans/2026-12-29_Check-All-Updates-and-Release-Automation-Plan.md`)
- **Verified Code Baseline:** `ImaterialC/Eris` `main@10d86af722663c1aa5c00c1478a0e700976f022c` (PR #19 merged; PR #20 open on `feat/phase4c-monster-probe@14541f76`)
- **Verdict:** **`REVISE`** (strong overall architecture; resolve the concrete edge cases and inconsistencies below before coding PR 1)

---

## 1. Check-on-Open vs Manual Behavior (Question from Owner)

- **Current `main@10d86af7`:** `AppPreferences.autoCheckPackUpdates` defaults to `false` (`AppPreferences.kt`). When enabled via `PacksScreen`'s `"Check updates on app open"` toggle, `ErisAppViewModel.refresh()` runs `previewPack(repo, automatic = true)` once per ViewModel lifetime (`checkOnLaunch` flips to `false` immediately after the first run).
- **In Plan `6115eeab`:** Hybrid model — manual **"Check all updates"** button always runs immediately; automatic check runs only when the existing toggle is enabled, applies a 30-minute `lastUpdateCheckMs` cooldown, suppresses transient error snackbars, and populates a header badge without auto-installing or popping a modal dialog.
- **Gap to clarify:** The plan does not state whether `autoCheckPackUpdates` stays `false` by default (meaning most users only get manual checks until they toggle it on) or changes to `true` on fresh installs. It also does not specify whether `automatic = true` should re-trigger on foreground resume after the 30-minute cooldown expires (current `checkOnLaunch` only fires once per ViewModel process).

---

## 2. Verified Findings & Risks

### A. Factual Mismatch on `DexInjector.kt`
- Plan cites `ErisDocumentsProvider` as the early-return marker in `DexInjector.kt:46-56`.
- Actual code in `DexInjector.kt` (`9515a871`) checks `BRIDGE_DESCRIPTOR = "Ldev/imaterial/cornelia/eris/bridge/ErisApplication;"`. The underlying stale-DEX bug is real (it returns `alreadyPresent = true` without overwriting), just the cited symbol name is wrong.
- When relaxing overwrite behavior, confirm the check cannot accidentally overwrite a non-bridge DEX that happens to reference those class names as strings (e.g., verify it is a standalone small bridge DEX or contains exact expected class defs).

### B. `repatchInstalled()` Disk Usage & `storageMode` Preservation
- The plan states `PatchingService.repatchInstalled()` will copy `app.sourceDir` + `app.splitSourceDirs` into `patch_work` before invoking `ErisPatchPipeline`. `ErisPatchPipeline` (`9515a871`) already treats `options.inputs` strictly as read-only via `ZipFile`, and enforces a `1.2 GB` free-space gate (`DEFAULT_MIN_FREE_SPACE_BYTES`). Copying all splits unnecessarily adds hundreds of MB of peak mobile disk usage and I/O time. Consider reading `sourceDir`/`splitSourceDirs` directly as read-only inputs (verifying permissions/readability on Android 15 first).
- The plan does not specify which storage mode `repatchInstalled()` writes into `assets/eris_internal_storage`. Defaulting blindly to `prefs.mode` instead of the installed game's current `game.mode` during a routine runtime repatch could silently switch storage modes and make the user's installed pack appear missing.

### C. Rolling-Tag Out-of-Order Race & `compiler_sha` Schema Drift
- `patcher-ci.yml` keeps `cancel-in-progress: false` on `main`. Two overlapping `main` runs can finish out of order; without a serialized `concurrency` group on `publish-release` **plus** a monotonicity check (`incoming.version_code >= existing.version_code` before overwriting `nightly/eris-release.json`), an older run can roll `nightly` backward. Apply the same guard to `pack-en-latest`.
- `pack-ci.yml` `check-pack-inputs` describes comparing `capabilities.compiler_sha`, while Component 1's `eris-pack.json` example omits `compiler_sha` (listing only `android_story_bundles`, `full_stories`, `truth_version`). Also ensure `compiler_sha` hashes the `compiler/` + `docs/specs/` tree specifically—not the repo `HEAD` commit—so unrelated Android/runtime commits do not force daily rebuilds of 2,367 story bundles.
- Keep `permissions: contents: read` at workflow top level, granting `contents: write` only on publish jobs.

### D. Gradle Configuration-Time Hashing & Cross-Channel `versionCode`
- Computing `BuildConfig.BUNDLED_RUNTIME_SHA256` during Gradle configuration from `build/generated/.../liberis.so` can evaluate to `""` on a clean CI build before `stageRuntime` runs. Compute it from the verified source file input (or generate a resource/asset during task execution).
- For `UpdateEvaluator`, checking `commit_sha` equality before `versionCode` can hide a `nightly (440)` → `stable (441)` transition at the same commit `N`, and switching from a newer `nightly` (`440`) to an older `stable` (`411`) needs an explicit `"Installed Nightly is newer than latest Stable"` state (since Android blocks downgrades).

### E. Self-Update Process Termination, Cache Cleanup & Pack Size Visibility
- On Android, committing an in-place self-update of `dev.imaterial.cornelia.eris` kills the running Eris process; post-install logic inside `AppSelfUpdater` (`finally` cleanup of `cacheDir/updates/*.apk`) may never execute. Clean stale downloaded APKs on app startup/refresh instead.
- Clarify that `AppSelfUpdater` always uses `SessionPackageInstaller` (or `ShizukuInstaller` if ready), even when the user's Priconne JP delivery preference is `SAVE` or `SHARE`.
- Note `ShizukuCmdService.kt` passes `-i com.android.shell`; verify on Android 15 whether Shizuku self-update works reliably while Eris is foregrounded.
- Full-stories `pack-en-latest` bundles 2,367 binary stories inside `core`: make sure `TranslationUpdateDialog` clearly displays the exact download size (MB) before downloading, and consider whether users on limited connections still benefit from a lean option later.

### F. PR Split & Parallel Conflict with PR #20
- PR 1 currently touches `runtime/CMakeLists.txt`, `compiler/`, `docs/specs/`, `patcher/`, and both CI workflows in one PR. Note that open PR #20 (`14541f76`) also modifies `runtime/CMakeLists.txt` (adding `monster_probe.cpp`). Coordinate merge order or defer the optional `ERIS_GIT_SHA` `CMakeLists.txt` edit until PR #20 lands to avoid unnecessary conflict/CI churn.
- Minor: `TierDownloader` / `GitHubReleaseClient` rely on OkHttp's default cross-host `Authorization` stripping on redirects; adding an explicit redirect/header test or guard ensures private repo tokens stay pinned to GitHub hosts.
- Minor: remind owner in the migration checklist to back up the persistent Release Keystore + passwords offline (losing it causes permanent `INSTALL_FAILED_UPDATE_INCOMPATIBLE` for all future self-updates).

---

## 3. Recommended Decision Summary (For Owner)

1. **Auto-check default:** Decide explicitly whether `autoCheckPackUpdates` stays `false` (manual-first) or defaults to `true` (silent background check with 30-min cooldown + header badge only, zero modal pop-up).
2. **PR 1 scope:** Keep PR 1 lean (either merge PR #20 first or defer the optional `ERIS_GIT_SHA` edit in `runtime/CMakeLists.txt`).
3. **All other core directions in `6115eeab` (zero-API-quota feeds, `pack-en-latest` `--latest=false`, SHA-stamped two-phase rolling tags, unified Release Keystore, signed-app-primary runtime updates, `.p12` migration guard):** Approved conceptually.
