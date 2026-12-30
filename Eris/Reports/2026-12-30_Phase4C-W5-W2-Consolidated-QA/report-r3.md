# PR #28 consolidated QA, revision 3

[PR #28](https://github.com/ImaterialC/Eris/pull/28) merged onto main as `5dcd478ded96481e3b23b1d2ac334f289afaf9ab` using a merge commit. The tested head was `16725f75d5184596e348a4fd12c0b99119d67cf8`, already installed as signed Senbei build 650 on MuMu #0 Eris_Test, Android 15, ADB `127.0.0.1:16384`.

| Gate | Result | Evidence |
| --- | --- | --- |
| Source precheck and Python | PASS, carried forward | 28 pytest passes. Local Gradle was skipped because the host toolchain lacked the required versions. [Verification](report.md) |
| PR CI and signed candidate CI | PASS, carried forward | [PR CI](https://github.com/ImaterialC/Eris/actions/runs/52732124130), [signed CI](https://github.com/ImaterialC/Eris/actions/runs/52732122388), [revision 2](report-r2.md) |
| Wave 1 dual progress, Chibi toast, and one-tap repatch | PASS | Prior install and runtime evidence in [revision 2](report-r2.md).  |
| Wave 1 zero-config defaults | Existing profile observed | Home and Advanced show enabled translation settings and Android/media on the retained profile. Fresh-profile defaults remain unverified. |
| Gate B Tower EX Monster | PASS | Kyaru (Princess)'s Shadow, Lv.999, unit 260301. `listMatch=1`, 1 block, 33 rows and plate sizes, `A=1 U25BA=1`. [Screenshot](luna-ex-monster.png) |
| Gate B Tower 779F Shadow | PASS | Jun's Shadow, Lv.331, unit 604701. `listMatch=1`, 4 blocks, 17 rows and plate sizes, `A=1 U25BA=1`. [Screenshot](luna-779f-shadow.png), [probe excerpt](r3-eris.log) |
| Gate B trace-off | PASS, carried forward | Trace-off relaunch passed in [revision 2](report-r2.md). The temporary trace file was removed again after capture. |
| Gate C story quotes and formatted UI | PASS | Pecorine Episode 1, `1058001`, logged two sanitized quote escapes. Both rendered as plain quotes. No literal `{0}` on the sampled Home, Quests, Deep Quest attempts, or Tower level, floor, and HP screens. [First quote](story-quote.png), [second quote](story-quote-second.png) |
| Wave 2 Track A preflight | PASS | Eris Check all updates refreshed. Home showed personal-key retention guidance, which corresponds to `TrackAMatch`. The same metadata request as the app, made from the Windows host, returned APKPure XAPK version 12.10.0, code 330, 163643024 bytes. The guided installation action can proceed to patching and was left idle. [Eris screenshot](eris-track-a.png) |
| MuMu #0 crashes | PASS | [Crash buffer](r3-logcat.txt) contained zero lines. |
| Main XAPK dry-run | PASS | [Run 52738606500](https://github.com/ImaterialC/Eris/actions/runs/52738606500), dispatched with `publish=false`. The hosted job fetched Priconne JP 12.10.0 (330), verified stock splits against Cygames JP SHA-256 `69d286e7a8ca9d137707002e3d9e5a3ba192080ea1ff2e436371ba1519b6f764`, and skipped publishing. |
| Main pack refresh | FAIL | [Run 52738611234](https://github.com/ImaterialC/Eris/actions/runs/52738611234) with `full_stories=true`, `skip_textures=false`, `publish_release=true`. Both attempts failed during compile with exit 139 after downloading the Android ConstText bundle. The publish job was skipped. [Failure excerpt](r3-pack-ci.txt) |
| Main Nightly and release notes | In progress at report publication | [Patcher CI 52738581637](https://github.com/ImaterialC/Eris/actions/runs/52738581637). |

The missing `unit_enemy_data[12]` entry is expected with the startup-warmed 256-entry DB telemetry buffer. The original configuration was restored and verified at SHA-256 `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. During story navigation a Guildhouse tap claimed 24 gifted stamina.

The feature branch and merged `fix/phase4c-boot-probe-and-text` were deleted locally and remotely. The single worktree is `D:\Eris` on clean, synced `main`. The release repository has a single-APK Quick Start and collapsed feeds table. [Public README](https://github.com/ImaterialC/Eris-Release/blob/433b59b1bf9ee992d859ffee56b8d900cc137496/README.md)
