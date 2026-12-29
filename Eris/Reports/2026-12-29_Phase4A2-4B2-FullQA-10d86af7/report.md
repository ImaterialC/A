# Eris Android 15 acceptance QA for main 10d86af7

**Acceptance failed at C2.** Auto advanced through consecutive English dialogue and continued with `MENU` open. Back log paused the story, but closing it left Auto off and page 22 stayed on screen. QA stopped at that failure. This report supersedes the [preflight-only report](https://github.com/ImaterialC/A/blob/8577fecfcd5c675bbac4eca4a53791e7f9739627/Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-10d86af7/report.md).

| Check | Result | Evidence |
| --- | --- | --- |
| Candidate APK and v330 repatch | PASS | Installed APK and the runtime pulled from the updated ARM64 split both match CI. |
| A3 immediate PackPills refresh | PASS | Completion screens show `Full Stories (2,367)` with `No textures`, then `Textures`, in the same Eris process. |
| C1 binary swap | PASS | Story `2000007` was selected from the verified 2,367-bundle index. The runtime reported `selected script, no writes`, and English dialogue rendered. |
| C2 consecutive Auto advances and open MENU | PASS | Three consecutive dialogue groups advanced automatically. Page 10 advanced with `menu=1` and `mask=0x0`. |
| C2 Back log pause | PASS | Page 22 was blocked for 6.6 seconds. Screenshots at the beginning and end of the hold were byte-identical. |
| C2 Back log resume | FAIL | `StartHide` cleared the mask, but the Auto indicator disappeared and there was no page 22 advance. |
| C2 manual cancel | PASS | A dialogue tap produced `cancel page=15 reason=manual`. |
| C2 choices | UNVERIFIED | No choice appeared before the stop. |
| C3 40 ms/char and voice wait | PASS | Sampled unvoiced timing met the read budget. Two voiced pages waited 300 ms and 318 ms after voice completion. |
| C3 40 vs 60 ms/char | UNVERIFIED | The C2 stop prevented the 60 ms/char UI change and cold restart. |
| Crash and required-hook regression | PASS | Through the stop, there were zero fresh app crashes, unexpected app exits, or `< 16 B` required-hook skips. |
| Tutorial battle regression | UNVERIFIED | The save resumed after the tutorial battles. Candidate battle waves and Tutorial Stories 21/22 were not replayed. |

## Device and artifact identity

MuMu Manager reported existing instance `0`, `Eris_Test`, already running. Every ADB command used `-s 127.0.0.1:16384`. Android release was `15`, landscape was `1600x900` at `240 DPI`, and Priconne JP `jp.co.cygames.princessconnectredive` was `12.10.0` (`versionCode=330`). All emulator actions targeted instance 0. The Eris source checkout was read-only. UI actions used screenshots and input commands.

The preflight verified the merge and successful automatic `push` run of Patcher CI on `main@10d86af722663c1aa5c00c1478a0e700976f022c`. Pack CI logged `FULL_STORIES=true`. The resumed run verified the cached payloads and the Full Stories copy in Android Documents. [PR #19](https://github.com/ImaterialC/Eris/pull/19) · [Patcher CI 52415871093](https://github.com/ImaterialC/Eris/actions/runs/52415871093) · [Pack CI 52392739664](https://github.com/ImaterialC/Eris/actions/runs/52392739664)

| Payload | Artifact | SHA-256 |
| --- | --- | --- |
| Patcher CI debug archive | `18100267447` | `8afb923cbf75f698597057de2d597e48384eea8dd98186a5704ab1b67be402ac` |
| Candidate `app-debug.apk`, extracted and pulled after install | `18100267447` | `de0c18138accd40de55cf749d1d07670bfdd27cc29d8994c80ca784409020a97` |
| ARM64 `liberis.so`, CI and pulled installed split | `18100267447`, also published in `18100486400` | `8e4c67ba20915b8a712b3a699c9ddb338275b182e0bdb00e90a562a2f086ea1f` |
| Full Stories ZIP, host cache and guest Documents | `18092315026` | `398d489a5f783441570a1fee576f37810888c01d95fd41afdc38a643c74e195f` |
| Stock local v330 XAPK used by Senbei | Local patch input | `ce5cc7a4780c26e449b0fc89bb4b680a3bddc0e4fee20d83c49fc7d4ea461259` |
| Patched ARM64 split pulled from Priconne | Device output | `e81e92ae99ae59ddec59c0133dbb8a648ef8126d3456d8c855f112dc5baa0301` |

The candidate APK had a different signer from the previously installed Eris APK. The password-protected signing-key backup in Android Documents was verified against the existing game certificate before uninstalling only Eris. After installing the candidate, its UI showed `Key matches` with the restored key. Eris ran one on-device Senbei repatch and Android accepted the in-place v330 update. [Restored key](key-restored.png) · [Patch completion](patch-outcome.png)

## A3 and C1 evidence

Starting with Full Stories and textures installed, two imports of the same verified ZIP, first with `Include textures` off and then on, updated the pill while the `Installed` message was still visible. Eris PID `2633` was identical before and after both imports. [Textures off](a3-first-import.png) · [Textures on](a3-second-import.png)

At 07:56:09 the runtime reported `[Story] Verified 2367 Android bundles`. At 07:56:36 it logged `sync storydata_2000007.unity3d bundle=0x7fe3bbc6d1a0 selected` and `[Story] session=1 id=2000007 ... selected script, no writes`. [Native log](eris.log#L396) · [English dialogue before Auto](auto-start.png) · [English dialogue after advances](auto-after.png)

## C2 and C3 runtime evidence

At 40 ms/char, three consecutive dialogue groups ended on internal pages 4, 8 and 10 and advanced at 07:56:56, 07:57:07 and 07:57:13. Interim page IDs were superseded by new dialogue lines. The page 10 advance followed `mask=0x0 (backlog=0 menu=1 wait=1 feed=0)`. On a separate Back log interaction, a dialogue tap canceled page 15 at 07:57:37 with `reason=manual`. [Native log](eris.log#L435)

For the Back log resume check, the UI showed `Auto-on` and page 19 advanced automatically at 08:00:05. Page 22 was revealed at 08:00:07, with 100 characters and `read_ms=4450`. Opening Back log at 08:00:12.074 set `mask=0x1 (backlog=1 menu=1 wait=1 feed=0)`. Closing it at 08:00:18.696 restored `mask=0x0`. With no further game input, the menu showed `Auto` and the dialogue remained on page 22 in the follow-up screenshots. The native log records no page 22 advance. This establishes a resume failure on the exercised route. [Auto enabled](auto-reenabled.png) · [Back log held](backlog-auto-held.png) · [Dialogue after close](backlog-stalled.png) · [Timestamped runtime excerpt](logcat-runtime.txt)

| Page | Characters | Calculated read (ms) | Voice ended (ms) | Advance (ms) | Voice pad (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4, unvoiced | 91 | 4,090 | — | 4,094 | — |
| 8, voiced | 113 | 4,970 | 5,865 | 6,165 | 300 |
| 10, voiced | 54 | 2,610 | 3,832 | 4,150 | 318 |

Each read budget matches `clamp(450 + chars * 40, 1000, 12000)`. Both voiced pages were revealed with `expect_voice=1 playing=1` and reached `playing=0` before advancing. [Timing telemetry](eris.log#L435)

## Crash scope and final state

Guest deployment started at `2026-12-29T07:52:23+07:00`. The fresh crash buffer was empty. App-specific exit-info had no new records, and the fresh runtime log showed only the intentional package-manager stops during Eris replacement and the v330 update. The log contained no `SIGABRT`, `Il2CppExceptionWrapper`, or `< 16 B` hook skip. It recorded 64 installed hooks and one `CriMana.Player.SetFile` skip with a null target. Eris PID `2633` and Priconne PID `3610` were present at the end. [Crash buffer check](logcat-crash.txt) · [App exit-info](logcat-exit-info.txt) · [Native log](eris.log)

Full Stories stayed installed with textures. At the stop, the pulled config still matched the original byte for byte, with `auto_ms_per_char=40`, debug logging, bundle swap enabled, and StoryAuto enabled. Its SHA-256 was `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. QA ended without a further input, repatch, or config write. [Active config at stop](config-failure.json)
