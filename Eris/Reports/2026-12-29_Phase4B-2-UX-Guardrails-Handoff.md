# Phase 4B-2 · Android settings and pack readiness

[PR #17](https://github.com/ImaterialC/Eris/pull/17) targets `main` from `feat/phase4b2-ux-guardrails-reset`. Base `2c6feb8e2f86c2d75f66286b6933cb65002bdd5e` · head [494a91eb55fd0bff21a1581bf8360d67578e7279](https://github.com/ImaterialC/Eris/commit/494a91eb55fd0bff21a1581bf8360d67578e7279). [Spec §§1–4](../Plans/2026-12-29_Phase4B-Interconnected-UX-and-Reset-Defaults-Spec.md). W5 and the boot toast remain deferred.

## Changes

All 13 files are under `patcher/app/src/{main,test}/kotlin/dev/imaterial/cornelia/eris/`.

- `data/RuntimeConfigStore.kt`, `ui/ErisAppViewModel.kt`, `data/RuntimeConfigStoreTest.kt` (test) — `resetCategory`, `resetModule`, `Reset.undo` and `enableStoryRequirements` use one read and one existing compare-and-swap save per action. Undo restores original types and missing keys, keeps unrelated edits and rejects conflicts in the reset scope. Four new tests cover scope, Undo, prerequisite edits and customization.
- `data/AppPreferences.kt`, `MainActivity.kt` — Appearance resets and restores five preferences in one edit. Signing, storage, update and repository preferences stay intact.
- `installer/InstalledGame.kt`, `storage/StorageAccessManager.kt` — `SystemHealth` uses installed metadata from either storage mode. A missing Android index indicates Lean, an invalid index is unknown. Counts describe the manifest and index, without validating each asset. Both runtime generations report 0.1.0, so the installed library’s module marker is advisory. Live hooks need device verification.
- `ui/ErisApp.kt`, `ui/components/ErisCards.kt`, `ui/screens/{HomeScreen,PacksScreen,PatcherScreen,AdvancedScreen}.kt` — incomplete setup steps open their controls and disappear when ready. Story swap requires both parents and Full Stories to turn on. Users can still turn off a paused request. Inline actions enable both parents, open pack import or disable risky fonts. Each reset offers Snackbar Undo.

## Test Focus

Local static checks passed for `git diff --check`, 10 XML files, the CI Priconne-only grep and the app-only diff. Application ID, Senbei build switch and license text are unchanged. No local Gradle run.

[Patcher CI #52380498066](https://github.com/ImaterialC/Eris/actions/runs/52380498066) passed at the PR head. Six jobs passed and one manual job was skipped. Logs confirm [debug and `:app:testDebugUnitTest` without Senbei](https://github.com/ImaterialC/Eris/actions/runs/52380498066/job/162020344059) and [debug, R8 minification and unsigned release with Senbei](https://github.com/ImaterialC/Eris/actions/runs/52380498066/job/162020975965).

## Remaining Verification

Remaining chores focus on device behavior and the optional manual gate.

- [ ] **UNVERIFIED — MuMu Android 15 visuals and interaction.** Check portrait, landscape, readiness links and collapse, disclosure cards, large text and Snackbar visibility after rotation.
- [ ] **UNVERIFIED — MuMu pack and runtime matrix.** Check Android/media and internal provider, mismatch recovery, Lean / Full / malformed index, both missing parents, texture and font warnings, risky-mode disable and pre/post-4A-2 behavior after restarting Priconne JP.
- [ ] **UNVERIFIED — MuMu reset persistence.** Exercise Basic, Graphics, Debug, Story Instant & Auto and Appearance. Inspect saved values after Undo and relaunch, including sibling modules, future keys, concurrent edits and malformed-config confirmation.
- [ ] **UNVERIFIED — stock 327 smoke.** Skipped by design on pull requests. This gate requires manual dispatch.
