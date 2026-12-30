# Eris Wave 2 • English setup for Priconne JP

Players should be able to install Priconne JP in English and keep it updated without guessing which download to use or risking their existing game data. Both paths start from [Qoopy game 5372](https://qoopy.leadrdrk.com/).

## In scope

- **Track A · Install with Eris.** Fetch the JP game, patch and sign it on the device, guide the player through Android installation, then install the complete English pack in the same flow.
- **Track B · Install a pre-patched XAPK.** Use scheduled and manual GitHub Actions runs to fetch the game, patch it with the latest compatible `liberis.so` and bridge DEX, sign with a persistent game key, and publish a ready-to-install XAPK.
- **Updates and discovery.** Preserve signing continuity within each path. Make the correct update path clear for existing installs. Keep the Eris Android app as the primary download.
- **Source checks.** Verify what Qoopy serves for 5372, how to identify the genuine JP release, and how access differs between Android and GitHub-hosted runners. Record any unverified environments separately.

## When Qoopy is unavailable

**Decision · Try automatically, then guide the player.** Track A offers a local XAPK picker if the automatic download fails. Explain the failure and resume the same setup after validating the selected file. Track B waits for a later run and keeps the last verified release. A skipped build must not announce a new release or claim the retained build is current.

**Observed on 30 December 2026.** The [QooApp listing](https://apps.qoo-app.com/en/app/5372) associates 5372 with `jp.co.cygames.princessconnectredive`. The Qoopy homepage returned 200 from the research network. Its metadata request (`POST /api/v2/app` with `{"id":"5372"}`) returned 403 and HTML with [Cloudflare’s challenge header](https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/). A successful homepage request does not prove download access.

The [Qoopy web client](https://github.com/LeadRDRK/qoopy-ui/blob/242c485bf6032528c61ac6caa07029235ed76d41/src/index.ts#L315-L390) supports a base APK and optional splits assembled locally. The actual 5372 response, version code, file set, URL lifetime, publisher certificate and unattended access from Android and GitHub runners remain unverified.

**Proposed validation.** Exercise metadata and download access separately on Android and a hosted runner before enabling either automatic path. Accept a merged APK or a coherent set of splits. Apply the same checks to a manual import. Verify the expected JP publisher signature against an independently trusted reference, package, common version, unique splits and required ARM64 content before patching. Reject bad input without changing the installed game. Source MD5 values alone cannot establish publisher identity.

## What Track B delivers

At the pinned baseline, [ErisPatchPipeline](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pipeline/ErisPatchPipeline.kt#L339-L365) puts signed APK files in the XAPK. It includes neither the English pack nor an installer manifest. [StorageAccessManager](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/StorageAccessManager.kt#L166-L188) installs the pack separately.

**Decision · Eris manages translations on both tracks.** Track B skips on-device patching. Eris guides installation of the pre-patched game, then installs and updates the complete English pack separately. Players who already installed a verified Track B build can go directly to English setup.

**Proposed install flow.** Verify the release hash and the pinned Track B certificate on every APK. Pass the unchanged APKs to [Android’s installer](https://developer.android.com/reference/android/content/pm/PackageInstaller) in one session. Keep the session ID and step across interruptions. After Android approval, confirm the installed signer, version, runtime and storage mode before writing the pack. If pack installation fails, offer **Resume English setup** without reinstalling the game.

**Proposed completion check.** For fresh defaults, verify the compatible runtime actually installed in the game, full core with Android story bundles, textures, and active story and texture settings. Preserve deliberate opt-outs on update. The [pack build](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/.github/workflows/pack-ci.yml#L311-L322) can produce a lean core. The current [readiness check](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt#L568-L591) alone cannot confirm complete English setup.

## Proposed update behavior

[Android update rules](https://developer.android.com/google/play/app-updates) require the same package, a compatible signing certificate and a version code at least as high as the installed one. The two tracks use independent keys. Replacing one with the other requires uninstalling the game, which erases local app data.

The current [signature check](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/SignaturePreflightCheck.kt#L11-L29) only compares the installed signer with the active local key. Identify the installed certificate before starting downloads or calling [KeystoreManager.material](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/crypto/KeystoreManager.kt#L61-L76), which can generate a new key.

| Installed game | Proposed action from Install / Update All |
| --- | --- |
| Track A signed with the matching local key | Patch and sign locally again. Offer an encrypted key backup. |
| Track B signed with the pinned release key | Fetch the verified Track B update and install unchanged. If unavailable, keep the current game and offer compatible pack updates only. |
| Original JP release | Explain why an in-place patch is unavailable and how to protect account access before any manual reinstall. |
| Missing local key or unrecognized signer | Stop game replacement. Offer restoration of a matching personal key where applicable. Never request the Track B private key or automatically uninstall. |

## Open questions

1. Should Eris automatically select the matching game update for both tracks, or should Track B players obtain each new XAPK themselves?
2. Where should Track B publish, and how should announcements handle redistribution risk and distinguish the two downloads?

## Starting point

Use the [Eris baseline](https://github.com/ImaterialC/Eris/tree/0dc1144dcabcaf716f055936956f0806824e4c17) and the [Wave 1 and 2 decisions](https://github.com/ImaterialC/A/blob/213ec1dcbd6348c356e1e24a001ec40985a4c1b8/Eris/Plans/2026-12-30_Phase4C-W5-DualBar-and-BootToast-Plan.md). The latter calls for complete English defaults, including textures and story replacement, and progress for both the overall task and the current step.