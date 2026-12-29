# Eris Android 15 acceptance QA for main 10d86af7

**Acceptance blocked during preflight.** At `2026-12-29 07:46:54.525923795 +07:00`, the Android `uiautomator` process (PID `1958`) crashed with `SIGSEGV` (`SEGV_MAPERR`) on its shutdown thread. The scoped `shell uiautomator dump` command returned exit status `139`. Android wrote `tombstone_02`. The crash log names `uiautomator`, and `dumpsys activity activities` still listed the existing Eris `MainActivity` as resumed on display 2. The requested stop-on-crash rule ended the run before APK installation, game launch, or repatch. [Crash log](logcat-crash.txt) · [Runtime excerpt](logcat-runtime.txt) · [Eris screen after the crash](preflight-after-crash.png)

| Gate | Result | Evidence |
| --- | --- | --- |
| Target merge and automatic Patcher CI | PASS | PR #19 is merged. GitHub reported `main` at `10d86af722663c1aa5c00c1478a0e700976f022c`. The exact-head Patcher CI run `52415871093` had event `push`, branch `main`, and conclusion `success`. |
| Emulator and installed game | PASS | `MuMuManager.exe info -v 0` returned powered-off instance `0` named `Eris_Test`. `control -v 0 launch` brought it to `start_finished`. The manager reported `127.0.0.1:16384`, which scoped every ADB command. Android release `15`, boot complete `1`, active landscape viewport `1600x900`, density `240`, and `jp.co.cygames.princessconnectredive` `12.10.0` (`versionCode=330`) were verified. All MuMu actions targeted instance `0`. |
| Input artifact provenance | PASS | The automatic Patcher CI archives and pinned Pack CI archive matched the published digests. The APK contained Senbei JNI and the runtime matched the separately published `liberis.so`. Pack CI logged `FULL_STORIES=true`. The nested core contained 2,367 Android story bundles. |
| Device tooling preflight | FAIL | `uiautomator` crashed while inspecting the already installed Eris UI. The crash buffer contained one fresh `SIGSEGV` record from the shell tool. |
| Exact Eris APK install and v330 repatch | UNVERIFIED | The pre-existing Eris APK read back as `058c084092665e8189bb6aabc65b77614e307f57079222cae530702350cfa587`. Installation of the candidate, pullback of the resulting APK, and repatch/runtime verification were unrun. |
| A3 immediate PackPills refresh | UNVERIFIED | The pre-existing Eris showed `Full Stories (2,367)` and `Textures`. The installed story index matched the pinned archive. The on-completion refresh with textures enabled requires an import on the candidate APK. |
| C1 binary swap | UNVERIFIED | Candidate gameplay, `selected` / `selected script, no writes`, and English dialogue were unobserved. |
| C2 StoryAuto | UNVERIFIED | Candidate multi-page advance, open `MENU`, Back log hold/resume, manual cancellation, and choice handling were unobserved. |
| C3 controlled timing | UNVERIFIED | Candidate 40 vs 60 ms/char telemetry, unvoiced advance, and voice completion plus 300 ms pad were unobserved. |
| Tutorial regression and required hooks | UNVERIFIED | Candidate Tutorial Stories 21 and 22, both battle waves, and checks for `SIGABRT`, `Il2CppExceptionWrapper`, and required hook skips were unrun. Activity exit-info shows historical Priconne exits with status `6` at `00:13:07` and `00:11:12`, before this run. |

## Artifact provenance

| Payload | Run / artifact | SHA-256 |
| --- | --- | --- |
| Senbei-enabled debug APK archive | [Automatic Patcher CI 52415871093](https://github.com/ImaterialC/Eris/actions/runs/52415871093), `18100267447` | `8afb923cbf75f698597057de2d597e48384eea8dd98186a5704ab1b67be402ac` |
| Extracted `app-debug.apk` | `18100267447` | `de0c18138accd40de55cf749d1d07670bfdd27cc29d8994c80ca784409020a97` |
| ARM64 runtime archive | Same automatic run, `18100486400` | `ce45fbcb37e5e3404460482666106840b720b693dd71353d1cf717e88d55b723` |
| APK embedded and separately published ARM64 `liberis.so` | `18100267447` and `18100486400` | `8e4c67ba20915b8a712b3a699c9ddb338275b182e0bdb00e90a562a2f086ea1f` |
| Full Stories ZIP, downloaded and existing guest copy in Documents | [Pack CI 52392739664](https://github.com/ImaterialC/Eris/actions/runs/52392739664), `18092315026` | `398d489a5f783441570a1fee576f37810888c01d95fd41afdc38a643c74e195f` |
| `story_bundles/android/scripts.json`, archive and pre-existing installation | `18092315026` | `805326b2a599768156f3490a9a0c90400f4136065ca26d7d4203d855a2545bc7` |
| Supplied manual Patcher CI debug archive | [Run 52418357728](https://github.com/ImaterialC/Eris/actions/runs/52418357728), `18099614674` | `8c32c1e166a4dc75876c0d52a0b13d862510b69cf0ba2d8dc9b5603dfb7ed991` |
| Supplied manual Pack CI archive | [Run 52418332688](https://github.com/ImaterialC/Eris/actions/runs/52418332688), `18101132386` | `1cfe8b759364923b5f35b839e9360925c5a3f2606bfd4d7eb5bc0262b868b7f3` |

The automatic-run artifacts were downloaded to host scratch outside Git. The two supplied archives were checked for provenance and were unused in device QA. [PR #19](https://github.com/ImaterialC/Eris/pull/19)

## Preserved device state and evidence

The initial and post-crash `config.json` snapshots both hashed to `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. No configuration write or restore was needed. Full Stories remained installed. The existing Eris key backups were present in Android Documents, and the existing Eris screen displayed `Key matches`. The stop left both packages installed and used no uninstall, signing-key operation, repatch, or retry. The Eris source checkout was read-only throughout. [Config snapshot](config-preflight.json)

The on-device `eris.log` and `eris.prev.log` are historical. Their runtime start timestamps are `06:28:08` and `06:21:50`, before the `07:46:54` tooling crash. The focused crash and runtime excerpts have 23 and 19 lines, respectively. [Existing Eris log](eris.log) · [Previous Eris log](eris.prev.log) · [Activity exit-info](logcat-exit-info.txt)
