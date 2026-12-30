# Eris Phase 4C fix QA

[PR #31](https://github.com/ImaterialC/Eris/pull/31) is open at `57e7192c558d5461e95409cc0ad237a108e3b305` against `main`. All required hosted checks and both candidate builds passed. The Android crash gate failed during candidate setup. The PR remains unmerged, the pack refresh was not dispatched, and the QA release sequence has not cleared Eris to return to private.

| Gate | Result | Evidence |
| --- | --- | --- |
| Local precheck and Python tests | PASS | 19 intended files on base `81c3d0ab5c0eff849c5f4f3e8dd300fcf7f009b7`. Whitespace check passed. No `Archive/` or `Apk/` changes. All 32 tests passed using UnityPy 1.25.0. |
| Runtime CI | PASS | ASan/UBSan and both Android NDK architectures. [Run](https://github.com/ImaterialC/Eris/actions/runs/52807183359) |
| Pack CI | PASS | Compiler tests and C++ contract parity. [Run](https://github.com/ImaterialC/Eris/actions/runs/52807183474) |
| Patcher CI | PASS | JVM and bridge, host CTest, three-way contract, Senbei and AGPL-free APK jobs. [Run](https://github.com/ImaterialC/Eris/actions/runs/52807183295) |
| Signed Patcher candidate | PASS | `publish_channel=none`. [Run](https://github.com/ImaterialC/Eris/actions/runs/52807224216) |
| Pack candidate | PASS | Full stories and textures enabled, publication disabled. The JP version lookup returned HTTP 403 and the workflow fallback selected TruthVersion 10071920. 2,367 Android story bundles and 3,725 texture index entries. [Run](https://github.com/ImaterialC/Eris/actions/runs/52807217377) |
| MuMu setup and APK install | PASS | MuMu #0 Eris_Test, Android 15, `127.0.0.1:16384`, 1600×900 landscape at 240 DPI. Signed in-place update reached versionCode 730, `0.1.0-pr.57e7192`. |
| Android crash buffer | FAIL | 0 lines before install, 31 lines after install and launch. [Crash buffer](logcat-crash.txt) |
| Personal key, zero-copy repatch, installed runtime hash and pack import | UNVERIFIED | Stopped at the crash gate. |
| Revival 10209 and Event 104 duplicate textures and remote fetch | UNVERIFIED | No candidate gameplay capture or `[Texture] dup` observations. |
| Tower of Luna 779F indent, EX reopen and module rollback | UNVERIFIED | Candidate gameplay was not reached. |
| Install / Update All DNS fallback and index-only pack | UNVERIFIED | Candidate setup flow was not reached. |
| Original config integrity and game version | PASS | Backup and final device config matched `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. The config was never edited. Priconne JP remained installed at versionCode 330. |

## Stop condition

On the candidate install and launch attempt, the Android crash buffer recorded SIGABRT in MuMu's x86_64 `/system/bin/nemuinit` at 01:02:17 emulator local time. Scudo reported `invalid chunk state when deallocating`. The first MuMu frames were `ProxyOperation::~ProxyOperation()` and `OperationSet::start(...)`. The crashing process and stack are MuMu system code. The record establishes the failed zero-crash gate, with causation unverified. No game repatch, pack import, debug config change or crash-buffer clearing was performed. Requested gameplay screenshots and runtime log were unavailable at this stop. No candidate duplicate decisions can be tabulated.

## Candidate artifact SHA-256

| File | SHA-256 |
| --- | --- |
| Signed `app-release.apk` | `c5ac6a4d41969b0363bb4ae318e31c35bdfbae90597f4b921b672d29ca67efc9` |
| Patcher workflow arm64 `liberis.so`, matches the candidate APK payload | `114eaf94961d81feffee9927c6c9f493edff25003b2cb978588f3b6de77467b7` |
| Separate Runtime CI arm64 `liberis.so` | `733686e8b44875f7aefa9b81d74fe3a4cb0d25618b5cef2e558959507291f776` |
| `eris-pack.json` | `51be6fd8ded1a6e10b9bc07451cdace94f1a7b7c219a731dba5a9c0675564b71` |
| `eris-pack-en-core.zip` | `f9d8a5986b6eb159ebdebf226dc59a82ab707cb693d9ed8d02130db4b42b8693` |
| `build-report.json` | `4df6572e87fe1966ead595e793bfaea8fa2ac05a933c4d98241a12057d4af738` |

The candidate artifacts are stored outside Git under `D:/Eris-Artifacts/phase4c-fix-81c3d0a/`. The Eris checkout is clean on the pushed fix branch.
