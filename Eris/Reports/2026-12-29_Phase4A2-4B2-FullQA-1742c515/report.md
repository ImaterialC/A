# Android 15 acceptance QA for Eris main 1742c515

2026-12-29 WIB

**Result: deployment precondition failed.** PR #18 is merged at `1742c5155791a3b4ed36bff4a08f94c9ec4dadd6`. The successful [Runtime CI run 52404539048](https://github.com/ImaterialC/Eris/actions/runs/52404539048) passed host ASan/UBSan and both Android NDK jobs. It published `liberis-arm64-v8a` (artifact `18096196977`, archive SHA-256 `9836b49a1a4b03d753adf5135c6291194be46d809a10754384cd01cf5a4e7748`) and `liberis-x86_64` (artifact `18095099163`, archive SHA-256 `1467a46e7a0fe1b1de55e9bcdad180272820db8491ced9b1e82efddc10b32c19`). Exact-head Actions queries returned one push run (Runtime CI) and zero workflow-dispatch runs. [Patcher CI at this revision](https://github.com/ImaterialC/Eris/blob/1742c5155791a3b4ed36bff4a08f94c9ec4dadd6/.github/workflows/patcher-ci.yml) has a push filter for `patcher/**` and the workflow file. The runtime-only merge did not trigger it.

| Gate | Result | Evidence |
| --- | --- | --- |
| Existing MuMu instance 0 | PASS | `Eris_Test`, ADB `127.0.0.1:16384`, Android 15, boot complete, Priconne JP 12.10.0 (`versionCode=330`). |
| PR #18 merge and Runtime CI | PASS | Exact merged SHA and three successful jobs verified. |
| Senbei-enabled debug APK and repatch | FAIL | No `eris-android-app-debug` Patcher CI artifact for the merged SHA. The previous APK artifact `18086747794` (run `52382794525`, archive SHA-256 `c113b142e26439200752ea1db35edc5599c203851b12ad2e0d694a8d62e5a027`) belongs to `3139a90d`. |
| Full Stories artifact | PASS | Supplied archive verified in the [first preflight](../2026-12-29_Phase4A2-4B2-FullQA-3139a90d/report.md). [Run 52392739664](https://github.com/ImaterialC/Eris/actions/runs/52392739664) built with `FULL_STORIES: true`. Artifact `18092315026` matched SHA-256 `398d489a5f783441570a1fee576f37810888c01d95fd41afdc38a643c74e195f`. Its nested `story_bundles/android/scripts.json` contains 2,367 entries, including `storydata_2000005.unity3d`. |
| P0 Lean tutorial, Story 21 and Story 11 | UNVERIFIED | Deployment blocked. |
| A3/A4 import, PackPills, prerequisites | UNVERIFIED | No pack import on the target build. |
| C1/C2/C3 binary swap, 32 English blocks, instant reveal, auto, manual tap cancellation, pause/backlog, choices, and timing | UNVERIFIED | No playback on the target build. The fix polls `IsVoicePlay()` in place of the removed `OnPlayEnd` hook. The voiced timing test needs an observable voice-end signal. |

At guest time `06:06:50+07:00`, the [focused logcat](logcat-preflight.txt) had zero matching lines in the crash buffer and the selected main/system window. `dumpsys activity exit-info` recorded historical `SIGNALED` status 6 at `00:13:07.734` (PID 16079) and `00:11:12.274` (PID 15431). The [retained Eris log](eris.log) and [previous log](eris.prev.log) are from earlier sessions. No new game session was started. The [active config](config-preflight.json) matched the earlier capture, SHA-256 `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. No install, repatch, signing key operation, or config write took place. Instance 1 and the Eris source repo were untouched.

To unblock acceptance, manually run [Patcher CI](https://github.com/ImaterialC/Eris/actions/workflows/patcher-ci.yml) on `main` while it points at the target SHA and confirm it publishes the Senbei-enabled `eris-android-app-debug` artifact.
