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

The [Qoopy web client](https://qoopy.leadrdrk.com/assets/index-0lHs1UsW.js) supports a base APK and optional splits assembled locally. The actual 5372 response, version code, file set, URL lifetime, publisher certificate and unattended access from Android and GitHub runners remain unverified.

**Proposed validation.** Exercise metadata and download access separately on Android and a hosted runner before enabling either automatic path. Accept a merged APK or a coherent set of splits. Apply the same checks to a manual import. Verify the expected JP publisher signature against an independently trusted reference, package, common version, unique splits and required ARM64 content before patching. Reject bad input without changing the installed game. Source MD5 values alone cannot establish publisher identity.

## What Track B delivers

At the pinned baseline, [ErisPatchPipeline](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pipeline/ErisPatchPipeline.kt#L339-L365) puts signed APK files in the XAPK. It includes neither the English pack nor an installer manifest. [StorageAccessManager](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/StorageAccessManager.kt#L166-L188) installs the pack separately.

**Proposal · Let Eris finish both paths.** For Track B, Eris would verify the XAPK and its signing certificate, submit the unchanged APKs through [Android’s installer](https://developer.android.com/reference/android/content/pm/PackageInstaller), then install the complete pack after successful installation. Players could update translations without downloading the game again. Standalone English setup would require a way for the game to obtain, verify, install and refresh translations itself.

## Open questions

1. After installing the Track B XAPK, should the player use Eris for the English pack, or should the game be English-ready on its own?
2. What should Eris offer when the installed game was signed by the other track, the original publisher, or a previous device key?
3. Where should Track B publish, and how should announcements handle redistribution risk and distinguish the two downloads?

## Starting point

Use the [Eris baseline](https://github.com/ImaterialC/Eris/tree/0dc1144dcabcaf716f055936956f0806824e4c17) and the [Wave 1 and 2 decisions](https://github.com/ImaterialC/A/blob/213ec1dcbd6348c356e1e24a001ec40985a4c1b8/Eris/Plans/2026-12-30_Phase4C-W5-DualBar-and-BootToast-Plan.md). The latter calls for complete English defaults, including textures and story replacement, and progress for both the overall task and the current step.