# Eris Phase 4C QA

**Merge blocked.** The signed PR candidate passed CI, installed in place, and reached the localized title and Home on its first cold launch. The opt-in monster probe disabled itself during the next launch. QA stopped at that failure.

| Gate | Result | Evidence |
| --- | --- | --- |
| Source precheck | PASS | Base `c3a8a6fb`, 18 modified files plus `runtime/src/core/boot_policy.h`, `git diff --check` clean, compiler pytest 24/24. |
| Runtime CI | PASS | Host ASan/UBSan and NDK r27 `arm64-v8a` and `x86_64`. [Run 52662157935](https://github.com/ImaterialC/Eris/actions/runs/52662157935) |
| Pack CI | PASS | Compiler tests and C++ contract parity. [Run 52662157866](https://github.com/ImaterialC/Eris/actions/runs/52662157866) |
| Patcher CI | PASS | Exact PR head, `publish_channel=none`, signed Senbei APK and ARM64 runtime produced. [Run 52662467330](https://github.com/ImaterialC/Eris/actions/runs/52662467330) |
| Candidate install and repatch | PASS | Eris 610 installed via `adb install -r`, retained `Key matches`, and updated Priconne JP v330 in place. The installed ARM64 runtime matched both CI copies. [Candidate and repatch screen](repatch-ready.png) |
| A · First cold boot | PASS | PID `3056` started immediately after the update and reached English `Touch To Start` and Home on the same launch. Exact `Hook_il2cpp_init(IL2CPP Root Domain)` and `path=il2cpp_init` logged. Zero fresh crashes or `SIGSEGV` through the QA stop. [Home](first-boot-home.png) · [Logcat](logcat.txt) |
| B · Wildcard opt-in | FAIL | The empty trace and `debug` reached probe initialization. `createDetailStringList` failed the hook preflight with `span=0`. The probe disabled itself before any Boss or Shadow telemetry could be collected. [Runtime excerpt](eris.log) |
| B · Trace-off relaunch | UNVERIFIED | Trace removed during cleanup. The stop condition precluded the separate post-removal launch. |
| C · Story quotes and formatted UI | UNVERIFIED | Full Stories (2,367 bundles) was active. The quote-bearing story and formatted screens were not exercised after Gate B failed. |

## Candidate and device

[PR #27](https://github.com/ImaterialC/Eris/pull/27) is open at `325fc457b6a27c0aabddb3a4f4676de37abe3d6f`. The three handoff commits are `17ee7f8`, `1aa9557`, and `325fc45`.

QA used only MuMu #0 `Eris_Test` at `127.0.0.1:16384`, Android 15 with a 1600×900 game display at 240 DPI. The Android installer replaced the installed v330 splits at 09:34:46 WIB via Eris’s bundled-runtime repatch action. Both Eris and Priconne retained their original `firstInstallTime`.

| Payload | Artifact ID | SHA-256 |
| --- | --- | --- |
| Signed Senbei `app-release.apk` | `18203768317` | `2dc6f1d9665308946caf3703f9d58819046fc84e93c253b1e8007f82eb2597c4` |
| `liberis-arm64-v8a.so`, Senbei asset, and Priconne installed split member | `18203368868` | `3c2682346c39f5e2a075feb8ad2bce55f488c89470d3d1350a8a3b98c493fa74` |

## Smart Agent escalation

At 09:35:44.674 WIB the candidate logged `[Monster] createDetailStringList missing or unsafe span=0. Probe disabled.` The preceding v330 resolver logged `PartsDialogMonsterDetail.createDetailStringList(JJJBDCNAJBB.FCHMBNEFNCJ,MNMMJNDCBKG.HMFABHEGAPI)` as `resolved only`. The candidate binding requests the corresponding `Elements.Data` type names. The logs do not distinguish a null hook target from a resolved target with a zero function span. Start with the typed lookup and `FunctionSpan` in `InstallProbe`. [Candidate source](https://github.com/ImaterialC/Eris/blob/325fc457b6a27c0aabddb3a4f4676de37abe3d6f/runtime/src/hooks/monster_probe.cpp#L652-L685) · [Exact resolver and failure lines](eris.log)

The temporary trace was removed, and the final `config.json` hash matched the original, including the original `debug` level. The PR remains open and `D:\Eris` is clean on `fix/phase4c-boot-probe-and-text`. Merge, branch deletion, and public pack and Nightly dispatches did not run.
