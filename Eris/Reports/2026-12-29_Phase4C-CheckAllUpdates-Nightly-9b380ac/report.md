# Eris Phase 4C Nightly QA stop report

**Outcome:** Stopped before APK download and emulator migration. The Nightly app's release-manifest request is blocked by repository visibility.

## Release endpoint failure

- Authenticated GitHub API confirmed that `ImaterialC/Eris` is private, `main` was `9b380ac801c89610c49112f5bd6678a4645f61be`, and Nightly release `502631251` contained `eris-release.json` (asset `966062513`). GitHub reported SHA-256 `e327f853329b84f5447cbc5ebdb88088222e4c610fb285ab8e1c5d131b35c9c5`.
- An anonymous GET to `https://github.com/ImaterialC/Eris/releases/download/nightly/eris-release.json` returned **HTTP 404**. The exact Senbei APK URL also returned HTTP 404 anonymously. GitHub's authenticated release metadata listed the APK as asset `966060995` with digest `d99f9755afa1cd08b847f043167dc1eabdbedeba0c04c3fc33c84f3e15f6f943`. These are metadata digests only.
- At the pinned source, `ErisReleaseClient.kt:82` sets `bearerToken = null`, and line 92 uses the failing Nightly manifest URL. This blocks the app row's Nightly check before manifest parsing. The HTTP failure was reproduced from the host, with the on-device UI untested. Resume live QA once the Nightly manifest is reachable by the app as configured.
- The supplied playbook object `35bb4515ea80cfdcb9af1e6290b3c2262124` did not resolve. The document history identified `35bb4515ea80cfdcb9af1e6290b152c0e7551e66` as the 35bb4515 update for the exact path, and its document matched the copy on A main. Used that playbook and process-only GCM authentication.

## Pack CI

- The authenticated release-by-tag API returned HTTP 404 before dispatch. The dispatch with `full_stories=true`, `skip_textures=false`, and `publish_release=true` succeeded. Run `52563199100` reported the exact target head. [Pack CI run](https://github.com/ImaterialC/Eris/actions/runs/52563199100)
- At the stop, compiler tests and contract parity and input resolution had succeeded. The EN pack build was in progress, and the authenticated release-by-tag API still returned HTTP 404. Publication, pack version, manifest capabilities, and tier SHA-256s were unverified. The run was left active.

## Android QA

- ADB listed `127.0.0.1:16384` as connected. No emulator shell commands, app uninstalls, installs, or game writes were performed. No other device was targeted.
- Local APK and bundled runtime hashes, installed JP signer and runtime hashes, signing-key backup and restore, automatic and manual update checks, zero-copy repatch, pack installation and immediate UI refresh, and the EN Home boot with account and crash checks are all unverified. No screenshots or device logs were collected.
