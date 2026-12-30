# Phase 4C boot, probe, and text QA · round 2

[PR #27](https://github.com/ImaterialC/Eris/pull/27) tested at `57ee07809eace242683cc8725b890b14f0d78dda` against base `c3a8a6fbd64dac07712b700c3c8fea3e2a97053f`. The metadata-resolution commit contains the four requested files and passed `git diff --check`.

| Check | Result | Evidence |
| --- | --- | --- |
| Runtime CI | PASS | Host ASan/UBSan and NDK arm64-v8a and x86_64. [Run](https://github.com/ImaterialC/Eris/actions/runs/52666912140) |
| Pack CI | PASS | Compiler and C++ parity. Publish jobs skipped in PR CI. [Run](https://github.com/ImaterialC/Eris/actions/runs/52666912278) |
| Patcher CI | PASS | Signed Senbei APK and arm64 runtime from the exact PR head, with publishing disabled. [Run](https://github.com/ImaterialC/Eris/actions/runs/52667161934) |
| Candidate install | PASS | In-place Senbei install, Key matches, one-tap zero-copy repatch, and installed runtime hash verified. Game remained JP 330. |
| Gate A | PASS | Cold boot reached English title and Home. The crash buffer had zero lines. [Home](gate-a-home.png) |
| Gate B · wildcard activation | PASS | Debug logging and a zero-byte trace flag activated wildcard mode. All five hooks installed with zero `span=0` matches. |
| Gate B · Boss and Shadow telemetry | FAIL | Icto Galadion and Shadow detail opens reached the probe. Nine opens reported `listMatch=1 rows=-1 skipped=1`. Nine translated Shadow skill DB records appeared, with zero font telemetry records. [Boss](gate-b-boss.png) · [Runtime excerpt](gate-b-wildcard.log) |
| Gate B · trace-off cold relaunch | PASS | Removed the trace flag and cold-launched. Zero probe hook or `[Monster]` matches in the new runtime log. [Runtime excerpt](gate-b-trace-off.log) |
| Gate C · story quotes and ConstText placeholders | UNVERIFIED | Stopped functional QA at the Gate B failure. |

MuMuPlayer #0 Eris_Test ran Android 15 at 1600×900 and 240 DPI over ADB `127.0.0.1:16384`. The on-device config SHA-256 matched the original after cleanup (`642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`). The crash buffer remained empty.

The signed Senbei APK SHA-256 was `2f41f99d485481bffc39e9fdea0caeb7192d9d9ee33a067fc96590729388fcfd`. The extracted CI runtime, embedded APK runtime, and installed game split runtime shared SHA-256 `5f6b1c32ed772cae07f4be4c3b53efa52c6e055a394dcdf520bfa1e4ebcb46b7`.

PR #27 remains open. The Eris checkout is clean on the PR branch and has one worktree. Merge, branch cleanup, and public Pack CI dispatch were gated on full QA success. The runtime issue for escalation is the skipped detail-list read after a successful list identity match, as recorded in the wildcard excerpt.
