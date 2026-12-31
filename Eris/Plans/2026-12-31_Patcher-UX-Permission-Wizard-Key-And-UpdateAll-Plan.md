# Eris Android UX Plan — First-Run Permission Wizard, `.p12` & `liberis.so` Auto-Resolvers, and Unified `Install / Update All`

- **Date:** 2026-12-31 (WIB)
- **Target Repo:** `ImaterialC/Eris` (`main@b79c0cdeb3799b28daaa8e68913b8b0e3398b13a`)
- **Scope:** Android Patcher App (`patcher/app` only — zero changes to `runtime/` or `compiler/`)
- **Status:** Owner-approved design specification for implementation by Astra

---

## 1. Vision & Problem Statement

For everyday users who only understand two apps (**Eris** and **Priconne JP**), three UX/design defects currently cause confusion or dead-ends:

1. **Uninstalling & reinstalling Eris causes a dead-end `Key conflict`:** Eris silently generates a random personal signing key (`filesDir/keystore/eris-signing.p12`) inside its private app data. Uninstalling Eris deletes that key while Priconne JP remains signed by it. On reinstall, Eris blocks updates and tells the user to restore a `.p12` file they never created or exported.
2. **Confusing `liberis.so` runtime state & missing auto-recovery:** Users expect Eris to keep `liberis.so` updated automatically; instead, key conflicts or missing bundled runtimes leave Priconne JP stuck on an older or absent `liberis.so` without a clear automatic resolver.
3. **`Install / Update All` false-green loop & scattered permission prompts:** `GameSetup.kt` currently never calls `AppSelfUpdater`, so pressing `Install / Update All` when an Eris APK update is available reports success/green while leaving `↑ 1 update` active in a loop. Meanwhile, Android permissions (`Install unknown apps` and `All files access`) are requested reactively across multiple screens rather than verified upfront.

---

## 2. Design Specification

### 2.1 First-Run Mandatory Permission Wizard (`PermissionWizardDialog.kt`)

- **Trigger:** Shown automatically on app launch whenever either required permission is missing and the user has not explicitly opted into *Advanced mode (skip)*:
  1. **Install apps (`REQUEST_INSTALL_PACKAGES` / `canRequestPackageInstalls()`, Android 8+):** Explained simply as needed to install Eris and Priconne JP updates directly. Button opens `Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES` scoped to Eris.
  2. **File access (`MANAGE_EXTERNAL_STORAGE` on Android 11+ / `WRITE_EXTERNAL_STORAGE` on Android 7–10):** Explained simply as needed to install translations, manage config, and store automatic key recovery inside Priconne's media folder. Button opens `Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION` (API 30+) or runtime storage permission prompt (API ≤ 29).
- **Live re-evaluation:** Re-check both permissions automatically on `LifecycleResumeEffect` as soon as the user returns from Android Settings, updating each row to a green checkmark in real time.
- **Completion & escape hatch:**
  - Primary button (**"Continue to Eris"**) remains disabled until both permissions are green.
  - Secondary low-emphasis link (**"Advanced mode (skip)"**) with a brief confirmation dialog explaining that 1-tap `Install / Update All` and automatic `.p12` recovery require both permissions (intended for power users on `Save/Share` or `Internal SAF` modes).
  - Once File Access is granted (inside or right after the wizard), immediately trigger the `.p12` Auto-Resolver before landing on `Home`.

### 2.2 Persistent `.p12` Recovery in Priconne Folder + Auto-Resolver + Education Pop-up

#### A. Durable Recovery Backup Location (Survives Eris Uninstall)
- **Primary path (`ANDROID_MEDIA`):** `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/.recovery/eris-signing.p12` + `key-meta.json` (`schema_version`, `cert_sha256`, `updated_at`).
- **Secondary path (`INTERNAL_PROVIDER` when SAF tree is granted):** `<SAF root>/.recovery/eris-signing.p12` + `key-meta.json`.
- Stored strictly **outside `translations/`** so `PackInstaller` / `ChecksumPruner` never prune it during pack updates or resets.
- **When written (with anti-overwrite guard):**
  - Written automatically whenever a personal key is first created & used to patch Priconne JP, or after a user imports a `.p12`/`.jks` manually.
  - **Hard anti-overwrite rule:** Never overwrite an existing `.recovery/eris-signing.p12` whose verified certificate SHA-256 already matches the currently installed Priconne JP package.
- **Recovery password trade-off:**
  - Active keystore inside Eris (`filesDir/keystore/eris-signing.p12`) remains wrapped with `AndroidKeyStore` as before.
  - The `.recovery/eris-signing.p12` copy uses an Eris-derivable recovery password so auto-recovery works zero-touch after Eris uninstall without prompting everyday users for a password.
  - Keep manual password-protected **Export `.p12`** in `Advanced` intact for device migration / cloud backup.

#### B. Automatic `.p12` Resolver
Runs automatically during `ErisAppViewModel.refresh()` and Phase 0 of `Install / Update All` whenever `SignaturePreflightCheck` reports `IncompatibleOther` and storage access is available:
1. Read the installed Priconne JP signing certificate SHA-256 (`installedSha`).
2. Locate `.recovery/eris-signing.p12` in Priconne's folder.
3. Load and cryptographically verify the keypair (sign/verify challenge + exact `primaryCertSha256.equals(installedSha, ignoreCase = true)`).
4. On match: import silently into `KeystoreManager`, refresh status to `TrackAMatch` (`Personal key`), and display a non-blocking confirmation message (e.g., *"Signing key automatically restored from Priconne folder"*).

#### C. User-Friendly `KeyConflictDialog` (Fallback When No Matching `.p12` Exists)
Shown only if auto-recovery finds no matching `.p12` (never left as a vague one-liner telling the user to restore a nonexistent file):
- **Plain-language explanation:**
  - *What the key does:* Android requires every Priconne JP update to carry the same digital signature as the installed game.
  - *Why this happened:* Uninstalling Eris removed the previous local signing key (or Priconne JP was installed from a different signer), and no matching backup was found in Priconne's folder.
  - *How to fix it:* Offer two direct actions inside the dialog:
    1. **Reinstall Priconne JP (for users without a `.p12` backup):** Clear warning to link **Cygames ID / Data Link Password** first + direct **"Open Priconne JP"** button to check Data Link + **"Uninstall old Priconne JP"** (`ACTION_DELETE`) button so Eris can immediately run `Install / Update All` with a fresh key (which will then be backed up to `.recovery/`).
    2. **Import `.p12` / `.jks` manually:** Direct document-picker button right inside the dialog (no hunting in `Advanced`).

### 2.3 `liberis.so` Auto-Resolver

| Detected State | Automatic Behavior |
|---|---|
| Priconne JP installed (`Personal key`), embedded `liberis.so` differs from Eris's bundled runtime | Surface a 1-tap **"Update `liberis.so` in Priconne JP"** banner on `Home`, and execute fast **in-place repatch** (reading `/data/app/` splits directly, 0 APKPure download) automatically during `Install / Update All`. |
| Bundled `assets/runtime/arm64-v8a/liberis.so` is absent (e.g., AGPL-free build) or `Eris-Release` has a newer verified `liberis.so` for the active channel | Automatically download `liberis-arm64-v8a-*.so` from `ImaterialC/Eris-Release`, verify **SHA-256 + ELF ARM64 16 KB alignment** (`Elf16KbValidator`), cache it, and feed it into repatch. |
| Download fails (offline) and no local `.so` is available | Show a clear recovery message with **Retry** and manual `.so` selection link in `Patcher` (never report success). |

### 2.4 Unified 4-Phase `Install / Update All` (Zero False-Green)

Fix `GameSetup.kt` + `ErisAppViewModel.kt` so `Install / Update All` truly covers **Eris App + Priconne JP (`liberis.so` & bridge) + Translation Pack**, and only reports green when every component is actually verified up to date:

1. **Phase 0 — Preflight & Auto-Resolvers:**
   - Missing required permissions → open `PermissionWizardDialog`.
   - `Key conflict` (`IncompatibleOther`) → run `.p12` Auto-Resolver; if still unresolved, open `KeyConflictDialog` and stop (never report success).
   - `StockCygamesJp` → show clear guidance/uninstall flow (never report success).
2. **Phase 1 — Eris App Self-Update (`AppSelfUpdater`):**
   - Check `ErisReleaseClient` on the active update channel (`Stable` / `Nightly`).
   - If `AppUpdateStatus.UpdateAvailable`:
     - Persist a bounded continuation marker (`pendingUpdateAllAtMs`, e.g., 15-minute TTL) in `AppPreferences`.
     - Download, verify signature/flavor/versionCode, and commit via `SessionPackageInstaller`.
     - If user cancels or install fails → clear marker and report failure (never green).
     - When Android restarts Eris after self-update commit, detect the fresh `pendingUpdateAllAtMs` marker and automatically resume (or present a prominent 1-tap resume prompt) into Phases 2 & 3.
3. **Phase 2 — Priconne JP & `liberis.so` / `eris-bridge.dex`:**
   - Compare installed `versionCode`/`versionName`, `runtimeSha256`, and `eris-bridge.dex` against target.
   - **Fast path (same game version, only `liberis.so` or bridge outdated):** Run **in-place repatch** directly from installed `/data/app/` splits (saving bandwidth & time; no APKPure re-download).
   - **Full path (game missing or newer Priconne JP version available):** Download stock XAPK (or Track B pre-patched if applicable), patch, sign with active key (saving `.recovery/` backup), and install.
   - Post-install verification must confirm `versionCode`, `runtimeSha256`, and `bridge` match; otherwise fail explicitly.
4. **Phase 3 — Translation Pack (`pack-en-latest`):**
   - Download & install `pack-en-latest`, verify `textures-index.scoped.json` / core checksums.
5. **Final Anti-False-Green Gate:**
   - Re-evaluate `UnifiedUpdateSummary` (app, runtime, pack) from actual on-device state after completion.
   - Display green **"Everything is up to date"** **ONLY** when `app` is `UpToDate`/`InstalledNewerThanChannel`, `runtime` is `UpToDate`, and `pack` is `UpToDate`.
   - If any component remains pending, failed, or unreachable, display the exact remaining item(s) and an explicit action button—never show a false green state.

---

## 3. Target Files (`patcher/app`)

- `crypto/KeystoreManager.kt` — `.recovery/eris-signing.p12` + `key-meta.json` persistence, anti-overwrite guard, and auto-recovery import helper.
- `storage/StorageAccessManager.kt` — `.recovery/` read/write helpers outside `translations/` for `ANDROID_MEDIA` and `INTERNAL_PROVIDER`.
- `data/AppPreferences.kt` — `permissionWizardSkipped` and `pendingUpdateAllAtMs` (with TTL).
- `service/GameSetup.kt` & `service/PatchingService.kt` — `.p12`/`.so` auto-resolvers, fast in-place repatch branch when game version already matches, and post-self-update continuation support.
- `ui/ErisAppViewModel.kt` — 4-phase `Install / Update All` orchestration (including `AppSelfUpdater`), honest post-run re-evaluation, wizard & conflict dialog state.
- `ui/ErisApp.kt`, `ui/components/PermissionWizardDialog.kt` *(new)*, `ui/components/KeyConflictDialog.kt` *(new)*, `ui/components/GameSetupActions.kt`, `ui/components/UpdatesCard.kt` — UI integration.
- `patcher/app/src/test/...` — JVM unit tests for `.p12` auto-recovery & anti-overwrite guard, `liberis.so` resolver selection, `Install / Update All` 4-phase state transitions & anti-false-green checks, and permission wizard gating.

---

## 4. Verification Criteria

1. `./gradlew :patcher-core:test :app:testDebugUnitTest` passes cleanly (including new unit tests).
2. Clean install of Eris on MuMu `#0` shows the **Permission Wizard** upfront and unlocks cleanly once both permissions are granted.
3. Uninstalling and reinstalling Eris on a device with an already-patched Priconne JP automatically recovers `.p12` from `.recovery/` without showing `Key conflict`.
4. Removing `.recovery/` triggers `KeyConflictDialog` with plain-language explanation + direct Data Link / uninstall / `.p12` import actions.
5. Running `Install / Update All` from an older Eris APK actually triggers Eris self-update first, resumes into `liberis.so` in-place repatch + pack update, and never reports a false-green completion when updates remain.
