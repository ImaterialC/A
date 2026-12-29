# APK version-code preflight QA

Verified the uncommitted patch on `fix/apk-version-code-inspect` at Eris HEAD `790bf3918b52e7080bc7b00deda1d398dde141e0`. The three-file source diff had the same SHA-256 before and after verification, `b04f94c5fc261ab17b8ad326aada716b7fea4314c038b8a81713d1788cd0fed6`. `git diff --check` passed. See the [original R8 startup QA report](https://github.com/ImaterialC/A/blob/f31c7daa67136b82c8c42dec026bb4735bd25b07/Eris/Reports/2026-12-30_R8-Startup-Fix-QA-790bf39/report.md).

## Build and regression checks

- `:game-bridge:build :patcher-core:test :patcher-cli:shadowJar` passed. Core ran 11 tests, including eight in `ApkCoreTest`. The CLI fat JAR returned 560 for both cached official APKs and for DEC, HEX, and decimal string fixtures. It also handled the major word and unsigned low word, and returned null for missing, malformed, and unsupported attributes.
- `:app:assembleRelease` passed with `-PerisIncludeSenbei=false` and `true`. The AGPL-free app unit suite passed all seven tests. Builds used JDK 21, Gradle 9.6.0, Android platform 36, and runtime/JNI payloads from the digest-verified official Senbei APK.
- Both code-560 artifacts passed `zipalign -c -P 16 4` and `patcher/app/verify_apk.py` with signature and R8 mapping checks. The filtered Android ARSCLib JAR retains the typed value reader and excludes the platform XML classes checked during QA.

## Signed in-app Nightly staging

For each flavor, installed a fixed R8 starter at code 550 on a disposable Android 15 MuMu instance. Each starter used a loopback Nightly endpoint and a test-only cleartext manifest setting. The server supplied the normal release manifest and a QA-signed code-560 target built directly from the branch diff. The regular Nightly screen, downloader, preflight, and Android installer handled the update. The QA certificate SHA-256 was `451b01c194cfb82db3b8808d39526e80b56ce345b1e0c852a17fd8f5eded1680`.

| Flavor | Result | Installed APK SHA-256 |
| --- | --- | --- |
| AGPL-free | In-app update 550 → 560, first-install timestamp retained, cold launch passed | `5e871961ccce8e2ec7852e6fd5eb43b59745cf7bba9a47bdd63e2bd4e0c8dd0c` |
| Senbei | In-app update 550 → 560, first-install timestamp retained, cold launch passed | `a16be96c30a3e3d32be6025f06ca017646a418b8ef0bcba24f72e1c1b0554d06` |

Both pulled installed APKs matched the staged files byte for byte. AGPL-free rejected a signed code-560 APK when its release manifest reported 561. Senbei rejected a signed APK with an unreadable version code. Neither rejection opened the installer. The UI suppressed the update for a release advertising 549 against installed 550.

## Remaining verification

- **Blocked — official public Nightly.** The [public manifest](https://github.com/ImaterialC/Eris-Release/releases/download/nightly/eris-release.json) still advertised pre-fix code 560. The existing QA installation was also at 560. An officially signed fixed starter and a newer officially signed Nightly are needed. The official signing password was unavailable and the public endpoint was left intact.
- **Unverified** — direct preflight downgrade rejection and download-cache cleanup after rejection. The UI suppressed the downgrade before download, and app-private storage was inaccessible in the release build.

Local logs, APKs, and screenshots are under `%TEMP%\eris-version-code-qa`.
