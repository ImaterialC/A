# Eris Android 15 acceptance QA

**Result: FAIL at the merged-build precondition.** The task specified `<NEW_MAIN_SHA>` as a placeholder. At the 2026-12-29 preflight, remote `ImaterialC/Eris/main` resolved to `3139a90d8a15f2bd8c6bc7b7b73d6fb1f9365fac`. The [PR #18](https://github.com/ImaterialC/Eris/pull/18) head was `30462e6f41f27d9e77770072e1d402f4de2a8078`. Its test merge ref was `444060c6180b108c28e75c4888002a17c54372ad`. The ancestry check exited 1, and the live main revision still binds the `StoryCommandVo.OnPlayEnd` hook that the fix removes. The directory suffix identifies the observed main revision.

| Acceptance check | Status | Evidence |
| --- | --- | --- |
| Existing MuMu #0 and Priconne v330 | PASS | `MuMuManager.exe info -v 0` identified the powered-off `Eris_Test`. Launched index 0 and re-read its ADB endpoint `127.0.0.1:16384` after `start_finished`. Scoped ADB verified Android 15, `sys.boot_completed=1`, active landscape display 1600×900 at 240 DPI, and existing Priconne JP `12.10.0` (`versionCode=330`) with base and arm64 split APKs. |
| Exact merged P0 fix and Senbei APK | FAIL | Current main precedes the fix. The available main APK is from the earlier revision. Deployment, pulled-APK comparison, signing-key export, and repatch were skipped. |
| Full Stories CI artifact | PASS | CI job succeeded with `FULL_STORIES: true`. The supplied download matched the Actions digest byte for byte. Its Android script index contains 2,367 entries and the archive includes `storydata_2000005.unity3d`. |
| P0 Lean tutorial (Stories 21 and 11) | UNVERIFIED | No tutorial was launched. Retained logs and exit history are from earlier sessions. |
| A3/A4 Full Stories import, PackPills, swap readiness | UNVERIFIED | No pack import or UI changes were made. |
| C1 story 2000005 bundle selection, English text, and all 32 blocks | UNVERIFIED | ZIP membership verified on the host. Live selection, 32/31 rejection behavior, and block coverage require playback. |
| C2 Story Instant & Auto | UNVERIFIED | No live reveal, per-page completion, auto advance, manual cancellation, pause/backlog, or choice testing. |
| C3 40 vs 60 ms/char and post-voice pad | UNVERIFIED | No timing samples. PR #18 removes the `OnPlayEnd` hook and polls `IsVoicePlay()`. The requested `OnPlayEnd` marker needs an observable voice-end signal from the fixed build or independent capture. |

## Artifact provenance

- [Full Stories Pack CI run 52392739664](https://github.com/ImaterialC/Eris/actions/runs/52392739664), [build job 162061617096](https://github.com/ImaterialC/Eris/actions/runs/52392739664/job/162061617096), [artifact 18092315026](https://github.com/ImaterialC/Eris/actions/runs/52392739664/artifacts/18092315026). Head `3139a90d8a15f2bd8c6bc7b7b73d6fb1f9365fac`. The supplied `eris-pack-en.zip` was copied to scratch outside Git and rehashed. Its 51,807,816-byte archive SHA-256 was `398d489a5f783441570a1fee576f37810888c01d95fd41afdc38a643c74e195f`. The inner `eris-pack-en-core.zip` SHA-256 was `37f249e63e2d682c0e049efd8071843dbc4c44680aa3559c2a0140a4eefa016d`. The exact `story_bundles/android/scripts.json` SHA-256 was `805326b2a599768156f3490a9a0c90400f4136065ca26d7d4203d855a2545bc7`. The archive also contained `eris-pack-en-textures.zip`.
- [Earlier Patcher CI run 52382794525](https://github.com/ImaterialC/Eris/actions/runs/52382794525), [Senbei debug artifact 18086747794](https://github.com/ImaterialC/Eris/actions/runs/52382794525/artifacts/18086747794), head `3139a90d8a15f2bd8c6bc7b7b73d6fb1f9365fac`. GitHub lists archive SHA-256 `c113b142e26439200752ea1db35edc5599c203851b12ad2e0d694a8d62e5a027`. The [prior QA report](../Eris-Phase4A2-4B2-QA-3139a90d/report.md) records extracted APK SHA-256 `03b5afa9fb13fcdc1c7927469b549876fde2458c4332088b42e4bc4ef63bf602`. This artifact was not deployed in this run.

## Preflight evidence

- At guest time `2026-12-29T06:00:11+0700`, the crash buffer was empty. [Focused logcat](logcat-preflight.txt) includes relevant Eris file diagnostics from the current boot. The [current retained Eris log](eris.log) ended at `04:30:56` after Story 21 logged `aligned=1 pages=2 edits=16`. The [previous Eris log](eris.prev.log) also records a prior Story 21 session.
- `dumpsys activity exit-info jp.co.cygames.princessconnectredive` returned historical `SIGNALED` status 6, including `00:13:07.734` (PID 16079) and `00:11:12.274` (PID 15431). These timestamps precede the acceptance preflight.
- [Preflight config](config-preflight.json) SHA-256 `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. The existing snapshot already enabled story translation, bundle swap, and Story Instant & Auto at 40 ms/char. This run made no config writes, so restoring the snapshot was unnecessary. MuMu instance 1 and the Eris source checkout were untouched.

Acceptance can resume when remote `main` contains the P0 fix and its successful Patcher CI run publishes the Senbei APK.
