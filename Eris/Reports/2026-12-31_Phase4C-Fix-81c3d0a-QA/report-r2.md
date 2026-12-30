# Phase 4C live Android QA, round 2

[PR #31](https://github.com/ImaterialC/Eris/pull/31) remains open at `57e7192c558d5461e95409cc0ad237a108e3b305`. Gate 1 failed on MuMu #0 `Eris_Test` (Android 15, 1600×900 at 240 DPI). The merge and public pack refresh are blocked.

| Gate | Result | Evidence |
|---|---|---|
| Python, hosted CI, and signed candidates | PASS | Reused the 32 Python tests and five green CI runs from the [prior report](https://github.com/ImaterialC/A/blob/8b81b3f318e907b30ab35fb0680977fc8fddd689/Eris/Reports/2026-12-31_Phase4C-Fix-81c3d0a-QA/report.md) at the same SHA. |
| Candidate setup | PASS | Eris 730 (`0.1.0-pr.57e7192`) retained its Personal key. In-place repatch preserved Priconne JP. The installed arm64 `liberis.so` matched CI at SHA-256 `114eaf94961d81feffee9927c6c9f493edff25003b2cb978588f3b6de77467b7`. Candidate manifest and core ZIP were imported. The device texture index matched the ZIP member at SHA-256 `f2816aa4a0a436478c6c3591a6e6c968654959fdad36f00d876be44bfcc16408`. |
| 1. Revival and Event 104 duplicate textures | FAIL | Both top screens retained stock duplicate logos and large buttons after waiting and re-entering. Quest UI text was visibly translated. No swapped art was observed in these captures. Correct scoped replacement, remote fetch or hot-swap, and unknown-variant behavior remain unverified. |
| 2. Tower of Luna 779F indentation, EX and rollback | UNVERIFIED | Stopped after Gate 1. |
| 3. Install / Update All, DoH and index-only pack | UNVERIFIED | Stopped after Gate 1. |
| Crash buffer and config restoration | PASS | Crash buffer cleared at start and returned zero lines at end. Restored config SHA-256 `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. The prior MuMu `nemuinit` crash was external to the app gate. |

## Duplicate texture diagnostics

All 22 decisions returned `stock` with `reason=missing_method=Texture2D.GetPixels32/0/1`, `best=-1.000`, `second=-1.000`, and `margin=0.000`. The runtime emitted no usable distance or remote fetch/hot-swap lines. The table counts each matching log line, including re-entry attempts.

| Name | WxH | `seven_eventdata_10209` | `seven_eventdata_10222` |
|---|---|---:|---:|
| `Btn_SubContents` | 256x256 | 2 | 0 |
| `Btn_SubContents_lockBack` | 256x256 | 2 | 0 |
| `Btn_EvQuest` | 512x256 | 2 | 2 |
| `Btn_EvGacha` | 256x256 | 2 | 2 |
| `Btn_EvStory` | 512x512 | 2 | 2 |
| `event_logo_00000` | 512x512 | 2 | 2 |
| `quest_boss_01` | 1024x1024 | 1 | 1 |
| **Total** | | **13** | **9** |

- Revival 10209 [top](r2/revival-top.png), [quest](r2/revival-quest.png)
- Event 104 / Happy Team M.I.C. 10222 [top](r2/event104-top.png), [quest](r2/event104-quest.png)
- [Exact runtime excerpt](r2/eris-texture-excerpt.log) and [crash command result](r2/logcat-crash.txt)

The readback method-resolution failure needs a runtime fix and another live pass. The repository is still public and the requested release gates have not cleared a return to private.
