# Android 15 acceptance QA for Eris main 1742c515

**Acceptance FAIL.** The P0 Lean/JSON tutorial crash did not recur. Full Stories imported and the runtime selected an English binary script. Auto stayed on the same dialogue without advancing.

Tested on December 29, 2026 (guest time, UTC+07:00), on the existing MuMuPlayer instance #0, Eris_Test, Android 15, 1600×900 at 240 DPI. MuMuManager reported ADB at 127.0.0.1:16384. All ADB operations selected that serial and were gated on Android release 15 and an installed Priconne JP package. This run supersedes the earlier missing-artifact report for the same SHA.

| Gate | Result | Observed evidence |
| --- | --- | --- |
| Exact merged build and v330 repatch | PASS | Verified remote main at 1742c5155791a3b4ed36bff4a08f94c9ec4dadd6 (PR #18). Pulled installed Eris APK and verified the CI APK hash. Repatched Priconne JP 12.10.0, version code 330, once using on-device Senbei and Android's in-place Update. The patched ARM64 split contained the exact CI runtime. |
| P0 Lean/JSON Story 21 and both battle waves | PASS | Translation enabled, bundle swap and Story Instant & Auto disabled. At 06:22:37, Tutorial.StartStory resolved Story 21 with aligned=1, pages=2, edits=16. At 06:23:11, the Wave 2 story was Story 22, also with pages=2 and edits=16. English Kokkoro dialogue rendered in both, battle resumed and reached the post-battle story. PID 4039 survived through the Lean check. Zero Il2CppExceptionWrapper, SIGABRT or unexpected process exit in the observed Lean session. |
| Story 11 | UNVERIFIED | The existing tutorial route reached Stories 21 and 22. |
| A3 Full Stories import and PackPills | PASS after app reopen | Imported the byte-identical Pack CI ZIP through Eris with Include textures on. The app reported installation but still displayed the prior Lean pill. Reopening Eris refreshed the pill to Full Stories (2,367) with Textures. The installed scripts.json matched the CI pack hash. |
| A4 Story bundle swap prerequisites | PASS | Switched Story bundle swap on in Eris with no unmet-prerequisite banner on the settings panel. After game restart the runtime reported Verified 2367 Android bundles. |
| C1 live binary selection and English text | PASS | The existing tutorial checkpoint resumed at the indexed numeric story 2000007. At 06:28:33, the runtime logged sync storydata_2000007.unity3d bundle=… selected. At 06:28:34 it logged selected script, no writes. English dialogue rendered in the story and backlog. |
| C1 storydata_2000005 and all 32 blocks | UNVERIFIED | The pack contains the indexed bundle. Live playback was on 2000007 and stopped at the Auto failure. The 32-block requirement, including absence of the 32/31 rejection on 2000005, remains open. |
| C2 instant reveal | PASS on sampled pages | At 40 ms/char, logs recorded six FinishTypeWrite(true) calls paired with reveal events for page tokens 1, 3, 4, 5, 6 and 8. All eight observed completion tokens each had count=1. |
| C2 Auto advance | FAIL | After closing Back log and enabling the in-game Auto control, the Auto-on indicator and the same Kokkoro line persisted from the 06:29:14 capture through 06:30:56 (host screenshot times). Runtime updateAutoPlayStory and repeated onClickNextCommand(true) calls continued. No StoryAuto advance event and no new dialogue reveal occurred during the hold. PID 5560 remained live. |
| C2 manual tap, pause/backlog, choices | UNVERIFIED | Taps reached another English line and the backlog overlay displayed the same entry across a five-second hold. With Auto advance failing, cancellation of an armed timer and pause/resume were not isolated. No choice test completed. |
| C3 controlled 40 vs 60 ms/char and voice pad | UNVERIFIED | The module reported base=450, per_char=40, min=1000, max=12000, pad=300 and timeout=64163. There was no advance timestamp for a controlled comparison. The exact revision polls IsVoicePlay() and does not hook StoryCommandVo.OnPlayEnd, so the requested hook event is unavailable. |

## Artifact provenance

| Build or payload | Run / artifact | SHA-256 |
| --- | --- | --- |
| Senbei-enabled eris-android-app-debug CI archive | [Patcher CI 52405446621](https://github.com/ImaterialC/Eris/actions/runs/52405446621), artifact 18096722029 | 31dc55a1c6120b44241c0a9acc6bd4be289a3ba3c0c51d23cae2cee1d7e0021a |
| Debug APK, local and pulled from Android | Same Patcher CI artifact | 058c084092665e8189bb6aabc65b77614e307f57079222cae530702350cfa587 |
| ARM64 liberis.so, embedded in APK and pulled from the patched split | Same Patcher CI artifact | 385d753da1cc3cd3eb88454cb72d778f5e61729408fcee11a53079e34d930625 |
| Full Stories eris-pack-en.zip, host and guest | [Pack CI 52392739664](https://github.com/ImaterialC/Eris/actions/runs/52392739664), artifact 18092315026, FULL_STORIES=true | 398d489a5f783441570a1fee576f37810888c01d95fd41afdc38a643c74e195f |
| Nested eris-pack-en-core.zip | Same Pack CI artifact | 37f249e63e2d682c0e049efd8071843dbc4c44680aa3559c2a0140a4eefa016d |
| Nested and installed story_bundles/android/scripts.json | Same Pack CI artifact, 2,367 entries | 805326b2a599768156f3490a9a0c90400f4136065ca26d7d4203d855a2545bc7 |
| Existing stock Priconne JP v330 XAPK | Existing guest fixture | ce5cc7a4780c26e449b0fc89bb4b680a3bddc0e4fee20d83c49fc7d4ea461259 |

The previous Eris APK had a different signer. Before replacing it, a password-protected copy of the existing signing key was exported to Android Documents and verified. The key was then imported and Eris reported Key matches. The original and final on-device config both hashed to 642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a. The Full Stories toggles had already returned config.json to the original bytes, so restoration required no additional write. The Full Stories pack remains installed.

## Evidence

- [Lean config](config-lean.json), [Lean Eris log](eris.prev.log), [Wave 1 translated dialogue](tutorial-story21.png), [Wave 2 translated dialogue](tutorial-story22.png).
- [Import completion with stale Lean pill](pack-import.png), [refreshed Full Stories PackPills](pack-full.png), [Story bundle swap](story-swap.png), [module at 40 ms/char](story-auto-settings.png).
- [Full runtime Eris log](eris.log), [active config at failure](config-failure.json), [original and restored config snapshot](config-preflight.json), [Auto at start](auto-start.png), [Auto still on the same line](auto-stalled.png).
- [Focused runtime logcat](logcat-runtime.txt) and [activity exit-info](logcat-exit-info.txt). The crash buffer was empty. Exit-info distinguishes the intentional restart of PID 4039 at 06:28:07 from the two historical status-6 exits at 00:13:07 and 00:11:12. No destructive retry followed the Auto failure.

Implementation reference for the voice timer: [story_hook.cpp at the tested merge](https://github.com/ImaterialC/Eris/blob/1742c5155791a3b4ed36bff4a08f94c9ec4dadd6/runtime/src/hooks/story_hook.cpp).
