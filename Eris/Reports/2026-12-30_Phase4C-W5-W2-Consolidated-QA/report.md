# Eris Wave 1 and Wave 2 consolidated QA

[PR #28](https://github.com/ImaterialC/Eris/pull/28) is open at `16725f75d5184596e348a4fd12c0b99119d67cf8`. The remote base and local starting HEAD both matched `0dc1144dcabcaf716f055936956f0806824e4c17`.

| Gate | Result | Evidence |
| --- | --- | --- |
| Source precheck | PASS | Existing feature branch `feat/phase4c-w5-practical-ux`, one worktree, clean staged whitespace check. The 41-file commit includes the intentional runtime config default. No Archive or Apk changes. |
| Python tests | PASS | 28 passed, including all four game release tests. |
| Local Gradle | SKIPPED | Java on PATH was 8. JDK 21, SDK 36 and Gradle were not available through the host's configured toolchain. |
| PR Patcher CI and required checks | PENDING at stop | [Patcher CI run 52732124130](https://github.com/ImaterialC/Eris/actions/runs/52732124130). |
| Signed, non-publishing Patcher CI | QUEUED at stop | [Run 52732122388](https://github.com/ImaterialC/Eris/actions/runs/52732122388), exact feature SHA, `publish_channel=none`. Candidate signature and runtime hash unverified. |
| Wave 1 release notes | UNVERIFIED | Release generation and links were not exercised. |
| Wave 2 hosted dry run | BLOCKED | Dispatch with `publish=false` returned HTTP 404 before creating a run. APKPure fetch, pinned signer verification, missing-secret guard and non-publishing exit are unverified. |
| PR #27 Gate B | UNVERIFIED | Boss and Shadow rows, blocks, DB correlation, plate sizes, font telemetry and trace-off relaunch. |
| PR #27 Gate C | UNVERIFIED | Story quote rendering and formatted ConstText placeholders. |
| Wave 1 MuMu #0 | UNVERIFIED | Key continuity, Track A recognition, defaults, dual-bar completion, zero-copy repatch, runtime hash, Chibi toast and crash-free EN cold boot. |
| Wave 2 MuMu #0 | UNVERIFIED | Live APKPure metadata, signer-aware routing, cancellation and guided fallback. |
| Merge, branch cleanup, storefront README and pack refresh | NOT RUN | Required gates are incomplete. |

Python 3.12.10 initially failed collection because the local `eris_compiler` package was not installed. The passing run set process-local `PYTHONPATH=D:\Eris\compiler` and `PYTHONDONTWRITEBYTECODE=1`, then ran `python -m pytest -p no:cacheprovider -ra scripts/ci compiler`. No source fixes were needed.

GitHub CLI returned the following dispatch error.

```text
HTTP 404: workflow game-xapk-ci.yml not found on the default branch (https://api.github.com/repos/ImaterialC/Eris/actions/workflows/game-xapk-ci.yml)
```

The new workflow exists only on the feature branch. The requested dispatch needs an authorized pre-merge CI trigger. Separately, Patcher CI builds the candidate runtime from the feature revision, including the change to `runtime/src/core/config.h`. A successful build alone cannot establish that its runtime is bit-for-bit identical to the artifact from `main@0dc1144`.

No candidate artifacts were downloaded and no emulator actions, screenshots or device log captures took place. The feature checkout was clean after push. GitHub CLI used the credential-manager fallback in memory and cleared the process token on exit.
