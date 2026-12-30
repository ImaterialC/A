# Eris Wave 2 • English setup for Priconne JP

Players should be able to install Priconne JP in English and keep it updated without guessing which download to use or risking their existing game data. Both paths start from [Qoopy game 5372](https://qoopy.leadrdrk.com/).

## In scope

- **Track A · Install with Eris.** Fetch the JP game, patch and sign it on the device, guide the player through Android installation, then install the complete English pack in the same flow.
- **Track B · Install a pre-patched XAPK.** Use scheduled and manual GitHub Actions runs to fetch the game, patch it with the latest compatible `liberis.so` and bridge DEX, sign with a persistent game key, and publish a ready-to-install XAPK.
- **Updates and discovery.** Preserve signing continuity within each path. Make the correct update path clear for existing installs. Keep the Eris Android app as the primary download.
- **Source checks.** Verify what Qoopy serves for 5372, how to identify the genuine JP release, and how access differs between Android and GitHub-hosted runners. Record any unverified environments separately.

## First installation

**Decision · Start with Track A.** When no game is installed, **Install All** starts local patching by default. Offer a verified Track B build if local patching is unavailable or fails. Explain that accepting it means future game updates will use pre-patched builds. Once Android has installed either build, follow its signer on every retry.

**Proposed guided flow.** Show one overall step counter and a second progress bar for bytes or files. Use indeterminate progress when totals are unknown. Pause for required Android approvals and resume the same task when the player returns.

| Step | What the player sees | Recovery |
| --- | --- | --- |
| 1 | Checking the device and installed game | Check available space, ARM64 support and [Senbei availability](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/build.gradle.kts#L55-L57). Offer Track B if the local unpacker is missing. |
| 2 | Downloading Priconne JP | On a source outage or challenge, offer **Choose original XAPK** and validate the file. Reject unsafe or incomplete input. |
| 3 | Patching the game | On a local patch failure, offer **Use pre-patched game** if a verified compatible release exists. Never treat cancellation, low space or an integrity failure as a request to switch. |
| 4 | Waiting for Android installation | Submit one verified set of APKs. On denial, offer retry. On timeout or restart, check the session and installed game before acting again. |
| 5 | Installing English translations | Guide the storage grant for the detected mode. If interrupted, resume the pack step. |
| 6 | Checking English setup | Show **Play** on success or identify the missing component and offer repair. |

**Proposed app design.** Keep the setup step, selected track, verified input identity and Android session ID across process restarts. Use one active setup at a time. [PatchingService](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/service/PatchingService.kt#L61-L135) currently reports a generic failure and clears its workspace. Return the failing step and reason explicitly so the UI can offer the correct recovery without parsing logs.

Reuse the existing patch pipeline and personal key on Track A. Preserve the installed storage mode on updates. The CLI currently defaults to Android/media, which [requires broad storage access on Android 11 and later](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/StorageAccessManager.kt#L39-L59). Guide the existing folder grant for internal provider installs. Never mark setup complete when a grant was denied.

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

## How Install / Update All chooses an update

**Decision · Automatically maintain the installed track.** Read the installed game’s signing certificate before downloading. Use the matching path for game and runtime updates, including a new bridge or runtime at the same JP version. Never change tracks because a download failed. Recheck identity before installation and keep translation updates independent.

[Android update rules](https://developer.android.com/google/play/app-updates) require the same package, a compatible signing certificate and a version code at least as high as the installed one. The two tracks use independent keys. Replacing one with the other requires uninstalling the game, which erases local app data.

The current [signature check](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/SignaturePreflightCheck.kt#L11-L29) only compares the installed signer with the active local key. Identify the installed certificate before starting downloads or calling [KeystoreManager.material](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/crypto/KeystoreManager.kt#L61-L76), which can generate a new key.

| Installed game | Action from Install / Update All |
| --- | --- |
| Track A signed with the matching local key | Patch and sign locally again. Offer an encrypted key backup. |
| Track B signed with the pinned release key | Fetch the verified Track B update and install unchanged. If unavailable, keep the current game and offer compatible pack updates only. |
| Original JP release | Explain why an in-place patch is unavailable and how to protect account access before any manual reinstall. |
| Missing local key or unrecognized signer | Stop game replacement. Offer restoration of a matching personal key where applicable. Never request the Track B private key or automatically uninstall. |

**Proposed release identity.** Compare the JP version code and a monotonic Eris build revision for that version. A new runtime or bridge can require an update even if the game version is unchanged. Reject downgrades and conflicting hashes for the same revision. Test two successive releases on each track, a same-version rebuild, an unavailable Track B release, and a missing personal key. Check that local game data survives compatible updates and that wrong-key attempts stop before installation.

## Proposed Track B build and signing workflow

**Inputs.** Run a dedicated scheduled or manually dispatched workflow from trusted source. Resolve the latest compatible approved Eris revision once. Bind its patcher CLI, [embedded bridge DEX](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/game-bridge/build.gradle.kts#L111-L125), host Senbei CLI and ARM64 runtime by digest. Rebuild for a new JP release or a changed compatible patch component. Skip identical input sets. Translation-only changes continue through the pack feed.

**Acquisition.** Share the 5372 metadata parser and stock input checks with Android. Stage verified base and split files directly as repeated CLI inputs. Do not rely on a ready-made source XAPK. Keep untrusted downloads and metadata away from publication credentials. Stop before signing on a challenge, incomplete download, unexpected signer or incompatible game build.

**Signing.** The [CLI](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/patcher-cli/src/main/kotlin/dev/imaterial/cornelia/eris/cli/Main.kt#L144-L175) generates a disposable key if no keystore is supplied. Require an explicit dedicated game keystore and expected certificate in the protected signing job. Never use the Eris app key. Keep an encrypted offline backup and verify restore against the same fingerprint before the first release. A missing or changed key stops publication. Keep key material out of logs, caches and artifacts.

**Verification.** Reuse the [stock 327 smoke checks](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/.github/workflows/patcher-ci.yml#L339-L365) for the new output. Run CLI verification, 16 KiB alignment and Android signature checks on the appropriate files. Compare every split with the pinned game certificate, expected package, version and split inventory. Verify the injected DEX and runtime against the selected build. Only a verified result may reach the publication job. Use Eris as the supported XAPK installer and validate installation and upgrade on Android.

## Track B distribution

**Decision · Publish the game in [ImaterialC/Eris-Release](https://github.com/ImaterialC/Eris-Release/releases).** Keep the Eris Android app as the single primary download. Label the XAPK as an optional pre-patched game that requires Eris for English setup.

**Observed on 30 December 2026.** The [latest release endpoint](https://api.github.com/repos/ImaterialC/Eris-Release/releases/latest) returned `pack-en-latest`. The [stable app lookup](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/release/ErisReleaseClient.kt#L90-L93) redirected to that tag and returned 404 for `eris-release.json`. The [public release list](https://api.github.com/repos/ImaterialC/Eris-Release/releases) showed only the pack and nightly. Treat missing stable as unavailable. Do not infer the game or app download from the newest release by date.

**Proposed feeds in the shared repository**

| Purpose | Tag or route | Manifest |
| --- | --- | --- |
| Stable Eris APK | Existing `releases/latest` when a stable app exists | `eris-release.json` |
| Nightly Eris APK | `nightly` | `eris-release.json` |
| English translations | `pack-en-latest` | `eris-pack.json` |
| Optional game XAPK | Proposed `game-jp-latest` rolling prerelease | `eris-game.json` |

**Proposed publication checks.** Mark the game release [as a prerelease with `--latest=false`](https://cli.github.com/manual/gh_release_create). Serialize game publishing and limit cleanup to the game tag. Verify the primary APK link and all four lookups before and after a game publication, both with and without a stable app release.

Upload a uniquely named XAPK and versioned manifest, verify downloads, then replace the game pointer last. Keep the previous verified files and a recoverable copy of the pointer. [GitHub CLI replacement](https://cli.github.com/manual/gh_release_upload) deletes an existing asset before upload. Restore the prior pointer on failure and let clients retry temporary gaps. Never install a stale downgrade.

Include JP package and version, build revision, XAPK size and SHA-256, signer fingerprint, runtime and bridge identities, and storage mode in the manifest. Check the signer against a trusted value shipped with Eris. Never trust a replacement key supplied by the download itself.

**Rights and availability.** [Cygames’ terms, article 12](https://priconne-redive.jp/terms/) restrict modification, translation, transmission and external tools, and provide for account restrictions. Both tracks raise terms concerns. Track B also redistributes the game. No redistribution permission has been established. Review rights before public distribution. A separate tag cannot shield the shared repository from [GitHub policy enforcement](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies) or a [DMCA takedown](https://docs.github.com/en/site-policy/content-removal-policies/dmca-takedown-policy). Loss of the repository could interrupt app, pack and game downloads together.

**Proposed announcements.** Show availability in Eris to Track B users. Keep the [existing Discord announcer](https://github.com/ImaterialC/Eris/blob/0dc1144dcabcaf716f055936956f0806824e4c17/scripts/ci/announce_release.py#L15-L57) for app and pack releases only. Allow independent withdrawal of Track B downloads. Removed builds must not be restored by the next scheduled run.

## Starting point

Use the [Eris baseline](https://github.com/ImaterialC/Eris/tree/0dc1144dcabcaf716f055936956f0806824e4c17) and the [Wave 1 and 2 decisions](https://github.com/ImaterialC/A/blob/213ec1dcbd6348c356e1e24a001ec40985a4c1b8/Eris/Plans/2026-12-30_Phase4C-W5-DualBar-and-BootToast-Plan.md). The latter calls for complete English defaults, including textures and story replacement, and progress for both the overall task and the current step.