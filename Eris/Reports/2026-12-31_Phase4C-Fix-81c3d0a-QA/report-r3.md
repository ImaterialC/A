# Phase 4C live Android QA, round 3

PR #31 received the `GetPixels32_Injected` fix at [`02aecbfda3d102e33fe18578eaf5d72a9e8e05d0`](https://github.com/ImaterialC/Eris/commit/02aecbfda3d102e33fe18578eaf5d72a9e8e05d0). The PR remains open. Runtime CI and the manual Patcher CI build passed for this exact commit. The live gates did not complete, so merge and release publication remain blocked.

## CI and candidate provenance

| Check | Result | Evidence |
|---|---|---|
| Runtime CI, run 52811970747 | PASS | Host ASan/UBSan and Android NDK arm64-v8a and x86_64 jobs completed successfully. [Run](https://github.com/ImaterialC/Eris/actions/runs/52811970747) |
| Patcher CI, run 52811963928 | PASS | Signed app build and runtime jobs completed successfully. [Run](https://github.com/ImaterialC/Eris/actions/runs/52811963928) |
| Signed candidate APK | PASS | `app-release.apk`, SHA-256 `0a7c55c953b01374eda4aa99b9953f9f202b259efcbe56bac9c9511a1df53196`. The APK'\''s `assets/runtime/arm64-v8a/liberis.so` exactly matched the Patcher CI artifact. |
| Runtime CI arm64 artifact | PASS | SHA-256 `4f6132dc684975f7aca4e21ae41cef85d5bd6bddcb03974e48906cd0ec0707d5`. |
| Patcher CI arm64 artifact | PASS | SHA-256 `d305643ee364a03aa78d09427f96f6241df4cf0814869ec9f9f02b13e848febd`, different from the prior `114eaf94961d81feffee9927c6c9f493edff25003b2cb978588f3b6de77467b7`. |
| Emulator and candidate app | PARTIAL | MuMu #0 `Eris_Test` was Android 15 at 1600×900 and 240 DPI. The signed Eris update installed as `0.1.0-pr.02aecbf` (versionCode 740). The Personal key indicator remained visible. |
| Candidate game runtime repatch | UNVERIFIED | The Eris status screen still showed installed game runtime prefix `114eaf94` after the attempted Android installer flow. The new runtime hash was not observed installed in Priconne JP. |

## Live QA gates

| Gate | Result | Evidence |
|---|---|---|
| 1. Revival 10209 and Event 104 10222 duplicate texture scope, remote fetch, hot-swap, and stock fallback | UNVERIFIED | Gameplay screens and duplicate decision lines were not captured in this round. No r3 `[Texture] dup` decisions are available. |
| 2. Tower of Luna 779F hanging indent, EX recycled plates, and rollback | UNVERIFIED | Not run. |
| 3. Install / Update All, DoH fallback, and index-only pack acceptance | UNVERIFIED | Not run. |
| Crash check | PASS for captured buffer | The crash buffer was empty after the attempted game launch. This does not establish completion of gameplay gates. |
| Config and texture index integrity | PASS | Device config SHA-256 `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. Device `translations/textures-index.json` SHA-256 `f2816aa4a0a436478c6c3591a6e6c968654959fdad36f00d876be44bfcc16408`. |

The app log excerpt shows the index loaded and a custom `AtlasTitle` texture loaded. It contains no duplicate decision diagnostics. The captured patcher screen continues to report the old game runtime hash, which prevents attributing those runtime log lines to the new candidate library.

## Evidence

- [Eris home after candidate update](r3/preinstall.png)
- [Patcher status showing installed runtime prefix](r3/patcher-status.png)
- [Android installer flow](r3/android-installer-flow.png)
- [Focused Eris log excerpt](r3/eris-log-excerpt.txt)
- [Crash buffer output](r3/logcat-crash.txt)

No gameplay screenshots for the requested revival, Event 104, Tower of Luna, or Install / Update All screens were produced in this round. No duplicate-texture decision table can be reported for r3.

PR #31 was not merged. The `main` branch pack workflow and Nightly publication were not dispatched. `ImaterialC/Eris` is not confirmed clear to return to PRIVATE.

