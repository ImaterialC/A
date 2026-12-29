# Eris public release and Android 15 QA

QA stopped on the first launch of signed Nightly 530. Android logged a fatal `IncompatibleClassChangeError` on the main thread before the signing-key import UI could be reached.

| Gate | Result | Evidence |
| --- | --- | --- |
| Public Full Stories release | PUBLISHED; canonical URL unverified | [Pack CI run 52620818591](https://github.com/ImaterialC/Eris/actions/runs/52620818591) succeeded on the pinned SHA. The [public release](https://github.com/ImaterialC/Eris-Release/releases/tag/pack-en-latest) lists all three assets. Anonymous archive HEADs returned 200. The canonical manifest URL still returned 404 from this host, including with a no-cache request. The same URL with a cache-busting query returned 200 and verified `capabilities.full_stories: true`, 2,367 Android story bundles, Core 42,820,709 bytes, and Textures 10,186,997 bytes. Manifest SHA-256 `c450077fabea09ebc3e20929ea2f7e2ef97807a5966415de75a7a51ddb3af1bf`. |
| Source worktree | PASS | Sole worktree `D:\Eris`, clean `main` at `3f388d5b24a3fe4489a929073a380a1c28423a1c`, matching fetched `origin/main`. The leftover worktree and local branch were already absent. Worktree prune and fast-forward-only merge completed. |
| Anonymous Nightly downloads and hashes | PASS | HTTP 200 for the manifest and both APKs. All pinned SHA-256 values matched, including the 540 APK's embedded arm64 runtime. |
| Android target and signing-key backup | PASS | Existing MuMu #0 `Eris_Test`, serial `127.0.0.1:16384`, Android 15, landscape 1600×900 at 240 DPI. Debug Eris showed `Key matches`. The new Documents export was 2,405 bytes. The pulled PKCS#12 contained a private key and the exact installed Priconne JP signer certificate. |
| Debug → signed 530 migration | FAIL | Only debug Eris was uninstalled. Android installed signed 530 successfully at 04:50:37 guest time. Its first launch crashed at 04:50:37.881. Key restore was blocked. |
| In-place 530 → 540 self-update | UNVERIFIED | Blocked at 530 startup. Installer session, key retention, startup cache cleanup and App row were untested. |
| Zero-copy Priconne JP repatch | UNVERIFIED | Repatch, runtime hash after repatch and Runtime row were untested. Priconne JP stayed installed at versionCode 330 with its original APK paths and install/update times. |
| In-app public Full Stories installation | UNVERIFIED | Pack discovery, size display, textures install and PackPills refresh were untested. |
| Priconne JP EN boot and account | UNVERIFIED | No game launch occurred during this QA. No new game runtime log was generated. |

## Crash evidence

```text
12-30 04:50:37.881  2560  2560 E AndroidRuntime: FATAL EXCEPTION: main
12-30 04:50:37.881  2560  2560 E AndroidRuntime: Process: dev.imaterial.cornelia.eris, PID: 2560
java.lang.IncompatibleClassChangeError: Class 'android.content.res.XmlBlock$Parser' does not implement interface 'ac2' in call to 'int ac2.next()'
at hi0.t(r8-map-id-9c80277a082e2c1817f9899e438cbc53e6014c8dad3b1fea2d5d3c18d5f96471:134)
```

Android exit-info recorded `reason=4 (APP CRASH(EXCEPTION))` for PID 2560 at 04:50:37.883. The exact stack is in [logcat](logcat-eris-530-crash.txt), with the process exit record in [exit-info](exit-info-eris-530.txt). To inspect the failing call site, retrace the stack with the R8 mapping for the public 530 APK.

## Provenance

| File or certificate | Observed SHA-256 |
| --- | --- |
| Public Nightly `eris-release.json` | `6288389f78cea6176e4f0e1c6ce24c31d6cfed936e420331b8a49bd7c2ec8ef3` |
| Public Senbei 530 APK | `83a24cbc1f6d0316473fe82849e7aa8a618e6fe87e65bc89dc4d1b446b3c2cc8` |
| Public Senbei 540 APK | `582de7d06194c865746e55ca13c3e671d8ecf01ab1317b26c52ab9269ece9ff9` |
| 540 bundled `assets/runtime/arm64-v8a/liberis.so` | `16203bc4f996272e3614f99a027b183c6bc36430e2550fd17465d34cb0040a92` |
| Public 530 and 540 APK signer certificate | `3bca1898a6c0e9cf883d5866096d8929736e9db3e5b8771289825551a9e2a091` |
| Installed Priconne JP APK signer and backup certificate | `240945718090f602a398d14693ec62b0d44fc162fca7f5e1f5845ec8800976bf` |
| Installed Priconne JP baseline runtime, extracted at `lib/arm64/liberis.so` | `8e4c67ba20915b8a712b3a699c9ddb338275b182e0bdb00e90a562a2f086ea1f` |

The [debug screenshot](debug-key-matches.png) records the pre-migration UI. The verified backup and its Windows DPAPI-protected export password are in `D:\Eris-Artifacts\3f388d5\backup-p12-DO-NOT-COMMIT\`. The supplied CI archives were inventoried. The APKs used for QA came from the pinned anonymous Nightly URLs.
