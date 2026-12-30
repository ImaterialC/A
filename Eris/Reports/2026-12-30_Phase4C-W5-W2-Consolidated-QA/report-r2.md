# Eris Wave 1 and Wave 2 consolidated QA · round 2

[PR #28](https://github.com/ImaterialC/Eris/pull/28) remains open at `16725f75d5184596e348a4fd12c0b99119d67cf8`, based on `0dc1144dcabcaf716f055936956f0806824e4c17`. The release is held at PR #27 Gate B because the Boss opens produced no correlated DB rows.

| Gate | Result | Evidence |
| --- | --- | --- |
| Source and Python | PASS | Pinned branch and base, clean diff check, 28 pytest passes from the [first pass](report.md). No local Gradle because the configured toolchain lacked JDK 21, SDK 36 and Gradle. |
| PR Patcher CI | PASS | Bridge and core checks, both release variants, APK validation and R8 checks. [Run 52732124130](https://github.com/ImaterialC/Eris/actions/runs/52732124130) |
| Signed Patcher CI | PASS | Exact PR head with `publish_channel=none`. [Run 52732122388](https://github.com/ImaterialC/Eris/actions/runs/52732122388) |
| Candidate install and repatch | PASS | Installed Senbei in place from version code 620 to 650. Personal key retained. The zero-copy repatch log showed “Refreshed Eris bridge DEX in classes5.dex,” then “Completed.” The game split runtime matched the signed CI artifact. |
| Wave 1 dual progress | PASS | Stage 2 / 4 and the MB bar rendered together during managed texture restoration. Textures finished enabled and the pack retained 2,367 story bundles. [Progress](dual-bar.png) · [Completion](pack-complete.png) |
| Wave 1 Chibi boot toast | PASS | First cold boot reached the English title. A repeat cold boot captured the bottom purple pill with Chibi Eris and `liberis.so loaded`, then its dismissal. The crash buffer had zero lines. [Toast](chibi-boot-toast.png) · [Dismissal](chibi-toast-dismissed.png) · [Logcat](boot-logcat.txt) |
| Wave 1 zero-config defaults and release notes | UNVERIFIED | Existing-profile defaults were observed with the retained key and pack. Fresh-profile defaults and generated release notes were not exercised. |
| PR #27 Gate B · trace enabled | PASS | Debug and a zero-byte trace activated the wildcard probe. |
| PR #27 Gate B · Boss telemetry | FAIL | Azold, unit 313802, and the Tower of Luna Boss, unit 302200, reported `listMatch=1`, rows 43 and 18, blocks, matching plate counts and `A=1 U25BA=1`. Neither open emitted a correlated Boss DB row. [Azold](monster-boss.png) · [Probe log](gate-b-eris.log) |
| PR #27 Gate B · Shadow telemetry | PASS | Miyako's Shadow, unit 602001, reported 24 rows and plates, four blocks, three correlated translated `skill_data[46]` rows and `A=1 U25BA=1`. The additional Shadow, unit 600701, reported 17 rows and plates with three correlated skill rows. Zero `rows=-1 skipped=1` events across all opens. [Miyako](monster-shadow.png) · [Probe log](gate-b-eris.log) |
| PR #27 Gate B · trace disabled | PASS | Cold relaunch after trace removal logged zero probe hook and `[Monster]` matches. |
| PR #27 Gate C | UNVERIFIED | Stopped at Gate B before evaluating escaped story quotes and formatted ConstText placeholders. |
| Wave 2 Track A live preflight | UNVERIFIED | APKPure metadata, signer-aware routing, cancellation and fallback remain unverified. |
| Wave 2 hosted dry run | NOT RUN | Resume instructions place the non-publishing dispatch after merge. Live fetch, JP signer verification and the missing-secret guard remain unverified. |
| Merge, branch cleanup, release README and public pack refresh | NOT RUN | Gate B blocked delivery. |

MuMu #0 Eris_Test ran Android 15 at 1600×900 and 240 DPI over ADB `127.0.0.1:16384`. The game stayed installed throughout. The trace flag was removed. The restored config matched the original SHA-256 `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. The Eris checkout remains clean on the feature branch with a single worktree.

The signed Senbei APK SHA-256 was `6cc19dbe31da5380cb065b2487ccd3bb376170df19d8110f8ed4530a3b4213e`. The installed arm64 game runtime and the signed CI runtime both had SHA-256 `ee232816d116bc959847f2c53dfb53836ad32a28131b02cf88e031814f918e7b`.

For Smart Agent follow-up, the Boss probe reads the closed-generic detail list successfully. Investigate why translated Boss comments visible in the dialog produced no correlated `unit_enemy_data[12]` or `enemy_comment_override[1]` record during either open. The Shadow path logged all three expected skill rows per open. The screenshots also show mid-word wrapping in both dialogs. This run did not compare wrapping against the baseline.
