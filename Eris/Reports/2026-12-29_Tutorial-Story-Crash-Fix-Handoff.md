# Tutorial Story P0 Native Abort & StoryAuto Re-entry Fix — Handoff

- **PR:** https://github.com/ImaterialC/Eris/pull/18
- **Branch:** `fix/tutorial-story-il2cpp-exception` (off `main@3139a90d8a15f2bd8c6bc7b7b73d6fb1f9365fac`)
- **Commit:** `30462e6f41f27d9e77770072e1d402f4de2a8078`
- **Runtime CI (all green on `30462e6`):**
  - `Host Core Tests (ASan/UBSan)`: PASS ([PR job](https://github.com/ImaterialC/Eris/actions/runs/52403223527/job/162096698973), [push job](https://github.com/ImaterialC/Eris/actions/runs/52403148070/job/162096433681))
  - `Android NDK r27 (arm64-v8a)`: PASS ([PR job](https://github.com/ImaterialC/Eris/actions/runs/52403223527/job/162096699315), [push job](https://github.com/ImaterialC/Eris/actions/runs/52403148070/job/162096434217))
  - `Android NDK r27 (x86_64)`: PASS ([PR job](https://github.com/ImaterialC/Eris/actions/runs/52403223527/job/162096699215), [push job](https://github.com/ImaterialC/Eris/actions/runs/52403148070/job/162096434322))

---

## 1. Proven Root Cause (P0 Tutorial Story Abort)

### Evidence Chain (ELF `.eh_frame_hdr` + Both Tombstones + Dobby `0c29f641` + Story Binary)
1. **Dobby ARM64 trampoline size (`trampoline_arm64.cc:GenerateNormalTrampolineBuffer`):**
   With `dobby_set_near_trampoline(false)` (`runtime/src/platform/android/hook_engine_dobby.cpp`), Dobby `0c29f641` writes:
   - **12 bytes** (`adrp x17, page; add x17, x17, #off; br x17`) when `|target - detour| < 4 GB` (on MuMu, `liberis.so` at `0x400020840000` to `libil2cpp.so` at `0x400027aa6c4c` is 114 MB), or
   - **16 bytes** (`ldr x17, #8; br x17; .quad detour`) when `|target - detour| >= 4 GB`.
   Dobby does not check the target function's length before patching.
2. **8-byte target clobbering adjacent `StoryCommandVo.TutorialExecCommand`:**
   Auditing all 67 installed hooks from `ci-kokkoro-eris.log` against `libil2cpp.so` (`BuildId ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`) `.eh_frame_hdr` / `.eh_frame` (635,476 FDEs) and `Assembly-CSharp.dll` method order proved:
   - `Elements.StoryCommandVo.OnPlayEnd()` is at **`RVA 0x048a6c4c`** with FDE size **`0x0008` (8 bytes)**.
   - Immediately 8 bytes later at **`RVA 0x048a6c54`** (`size 0x0174`) is **`Elements.StoryCommandVo.TutorialExecCommand()`**.
   - Installing the 12-byte Dobby detour at `0x048a6c4c` (`OnPlayEnd`) overwrote **`0x048a6c54` (instruction 0 of `StoryCommandVo.TutorialExecCommand()`) with `br x17`** (confirmed by the 4 KB split page `0x400027aa6000-0x400027aa6fff` in `ci-kokkoro-tombstone-00.txt`, and already present on `04b64d6b` when Story 11 crashed).
3. **Exact crash sequence in Story 11 and Story 21:**
   - Both crashing tutorial scripts (`storydata_0000011.unity3d` and `storydata_0000021.unity3d`) run `[3] fadein ... 30` (~1 s -> matches PID 2585's exact `+972 ms` delay from `Tutorial.StartStory` at `04:30:56.216` to `SIGABRT` at `04:30:57.188`) followed immediately by **`[6] VO` (`vo_adv_0000011_000` / `vo_adv_0000021_000`)** BEFORE `[8] PRINT` (which explains why `StoryCommandPrint.SetCommandParam` / `setPrintText` were never reached in `ci-kokkoro-eris.log`, and why `StoryManager` stories `2000003`/`2000005`—which call `StoryCommandVo.ExecCommand` at `0x048a69f0`, never `TutorialExecCommand`—did not crash).
   - When `TutorialStoryManager` invoked `StoryCommandVo.TutorialExecCommand(x0=this, x1=MethodInfo*)`, instruction 0 (`br x17`) jumped via stale `x17` with `x1 = MethodInfo*` (a 0-arg `void` method whose `MethodInfo::invoker_method` at offset `+0x10` is `0x0000400026fe0074`, `RVA 0x03de0074` — the sole 12-byte leaf 0-arg `void` `RuntimeInvoker` in `libil2cpp.so`).
   - Both `ci-kokkoro-tombstone-00.txt` (PID 2585) and `ci-kokkoro-tombstone-02.txt` (PID 1771) unwind identically from `System.Text.StringBuilder.AppendFormatHelper` (`RVA 0x092fb5b8`, `format.Length == 0x26fe0074` read from `MethodInfo+0x10`, `args.Length == 1`) -> `FormatError()` (`0x092fb7f4`) -> `il2cpp_codegen_raise_exception` (`0x03ef978c`) -> `il2cpp::vm::Exception::Raise` (`0x03eef238`) -> `__cxa_throw` (`0x04014120`) -> `std::terminate()` (`0x03ff92cc`) -> `SIGABRT` (`0x03ff9b14`).
4. **Falsified hypotheses:**
   - Not Story 21/11 text edits (`\"`, empty trailing chunks `""`, `{0}` braces, leading `\n`): Story 11 had none of those, `const_text.json` had 0 malformed format braces, and `Story 2000003` with empty chunks/leading `\n` ran cleanly on live v330.
   - Not `Generation::Store` (`il2cpp_gc_wbarrier_set_field`) or hook C++ parameter/static ABI mismatches (all 67 hooks audited clean).

---

## 2. Two Additional `< 16`-Byte Dobby Hook Hazards Found & Fixed

Full `.eh_frame_hdr` audit of all 67 installed hooks identified exactly three functions shorter than 16 bytes:

| Hook | `libil2cpp.so` RVA | FDE Size | Adjacent Target Clobbered | Resolution |
| --- | --- | --- | --- | --- |
| `StoryCommandVo.OnPlayEnd` | `0x048a6c4c` | **8 B** | `StoryCommandVo.TutorialExecCommand` (`0x048a6c54`) | Removed hook (`StoryInstantAuto::OnTick` already polls `IsVoicePlay()`) + guarded in `hook_engine_dobby.cpp`. |
| `AssetManager.PreinAssetFileExists` | `0x06f18090` | **8 B** | `AssetManager.AssetNameToCryptAtRelease` (`0x06f18098`, 16 B; hooked 2 lines earlier, explaining 0 observations across all 3 logs!) | Removed hook (`Build4`/`Build5` already veto/invalidate when `pre=true`) + guarded in `hook_engine_dobby.cpp`. |
| `AssetBundle.LoadFromFile/1` | `0x094dcf80` | **12 B** | `0x094dcf8c` (4 B overwritten whenever ASLR distance >= 4 GB triggers 16 B `ldr; br; .quad`) | Only install `LoadFromFile/{1,2,3}` when `LoadFromFile_Internal` (84 B) is absent + guarded in `hook_engine_dobby.cpp`. |

The next shortest installed hook is `AssetManager.AssetNameToCryptAtRelease` at **16 bytes** (`0x0010`), which safely fits both 12-byte and 16-byte ARM64 trampolines; all remaining 63 hooks are `>= 20` bytes.

---

## 3. P1 `StoryAuto` Synchronous Continuation Re-entry Fix

- **Cause (`ci-live-eris.log` page 6 & `ci-kokkoro-eris-prev.log` page 31):** When an empty/fast chunk completed synchronously inside `setText()` (`page.printing == true`) or inside `FinishTypeWrite(true)` (`page.finishing == true`), `OnCompleteTypewrite` incremented `page.completions` to `1` and immediately dispatched the next continuation `PRINT` (`SetCommandParam` -> `setPrintText`) on the same `StoryCommandPrint` instance. `Print()` saw `(page.finishing || page.printing) && target == self` and returned early without rotating `page.token`, leaving the continuation chunk with stale `page.completions == 1` (skipping instant reveal and logging `completion page=N count=2`).
- **Fix:** Added pure constexpr `modules::ClassifyPrintReentry()` + bounded `PrintDepthGuard` (`kMaxNestedPrintDepth = 16`). Same-target nested calls *before* `OnCompleteTypewrite` (`completions == 0`) still pass through; once `completions > 0`, synchronous continuations cleanly rotate to a fresh page token and run `Drive(true)` (matching the existing `if (token != page.token) return;` invariants in `Print()` and `Drive()`).

---

## 4. Other Risks Audited in `story_hook.cpp`

- `Generation::Pin` pins `args` inside the `PreparePrint` edit loop (minor duplicate handle churn per multi-slot `PRINT`, freed cleanly in `Clear()`; non-crash).
- `Generation::Pin` uses `il2cpp_gchandle_new(obj, true)` (consistent with `font_manager.cpp` / `texture_manager.cpp` on Boehm GC; non-crash).
- `Start<1>` runs `Ready()` before and after `TutorialStoryManager.StartStory`; if a tutorial fires its first command synchronously inside `StartStory`, `PreparePrint` also invokes `Ready()`, so edits still apply before display.
- All `StoryAuto` `il2cpp_runtime_invoke` targets and field offsets (`print_storyManager`, `print_textLabel`, `labelText`, `methods.*`) are null-checked in `available.timer` before any `page.token` can be created.

---

## 5. Remaining Verification Checklist (MuMu QA Agent)

1. Pull CI `arm64-v8a` `liberis.so` artifact from PR #18 (or `main` post-merge) and deploy to MuMu Player (`jp.co.cygames.princessconnectredive` v330).
2. **P0 Tutorial Story Regression (Story 21 — Kokkoro Wave 1/2 & Story 11 — Prologue):**
   - Confirm `Tutorial.StartStory` -> `Story 21` (`pages=2 edits=16`) executes `[6] VO` (`vo_adv_0000021_000`) and displays Kokkoro's translated English dialogue cleanly with zero `Il2CppExceptionWrapper` / `SIGABRT`.
   - If re-running fresh account / Story 11, confirm `Story 11` (`pages=4 edits=26`) advances past `[6] VO` (`vo_adv_0000011_000`) cleanly.
3. **Hook Startup Log Sanity (`eris.log`):**
   - Confirm `StoryCommandVo.OnPlayEnd`, `PreinAssetFileExists`, and `LoadFromFile/1` are NOT installed.
   - Confirm `AssetNameToCryptAtRelease` (`0x06f18098`) installs cleanly and observes without crash when asset hashes are computed.
   - Confirm zero unexpected `[Hook] Skipped '...' : function too short` warnings for required hooks.
4. **P1 `StoryAuto` Continuation Check (`eris.log`):**
   - Play a multi-chunk story (`Story 2000003` or similar with `SplitContinuationChunks`) with `StoryInstantAuto` enabled; confirm `completion page=N count=1` per chunk (no `count=2` on continuation chunks) and instant reveal works on continuation lines.

---

## [HANDOFF: READY FOR TESTING & CHORES]
- **Changes:**
  - `runtime/src/hook/eh_frame.h`, `runtime/src/hook/eh_frame.cpp` (`LookupFunctionSpan`, `IsInlineHookSpanSafe`)
  - `runtime/src/platform/services.h`, `runtime/src/platform/android/symbols.cpp` (`platform::FunctionSpan` via `dl_iterate_phdr` / `PT_GNU_EH_FRAME`)
  - `runtime/src/platform/android/hook_engine_dobby.cpp` (`kMinInlineHookBytes` guard in `hook::Install`)
  - `runtime/src/hooks/story_hook.cpp` (removed 8 B `StoryCommandVo.OnPlayEnd` hook; fixed `Print()` continuation re-entry with `ClassifyPrintReentry` + `PrintDepthGuard`)
  - `runtime/src/hooks/bundle_hook.cpp` (removed 8 B `PreinAssetFileExists` hook; gated `LoadFromFile/{1,2,3}` behind `!internalSync`)
  - `runtime/src/modules/mod_story_instant_auto.h` (`PrintReentry`, `ClassifyPrintReentry`)
  - `runtime/CMakeLists.txt`, `runtime/tests/host_services.cpp`, `runtime/tests/test_eh_frame.cpp`, `runtime/tests/test_story_modules.cpp`
- **Test Focus:** Live MuMu v330 `TutorialStoryManager` Story 21 & Story 11 VO + PRINT progression (zero `SIGABRT`), `AssetNameToCryptAtRelease` stability, and `StoryAuto` continuation chunk single-completion reveal (`count=1`).
- **Remaining Chores:** On-device MuMu QA verification (checklist above) and PR #18 merge to `main`.
