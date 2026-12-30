# Phase 4C Boot SIGSEGV, Monster Probe & Text Fixes — Implementation Handoff

- **Date:** 2026-12-30 (WIB)
- **Plan Reference:** [`ImaterialC/A@a1a2a0b0`](https://github.com/ImaterialC/A/blob/a1a2a0b0d6c27b77aebbbc253e636b9d155178a2/Eris/Plans/2026-12-30_Phase4C-Boot-SIGSEGV-Probe-and-Text-Fixes-Plan.md)
- **Target Repo & Branch:** `D:\Eris` (`ImaterialC/Eris`), uncommitted changes on `fix/phase4c-boot-probe-and-text` off `main@c3a8a6fbd64dac07712b700c3c8fea3e2a97053f`
- **Recommended Commit Split (3 atomic commits in 1 PR):**
  1. **Boot SIGSEGV fallback fix:** `boot_policy.h`, `il2cpp_api.{h,cpp}`, `graphics_hook.{h,cpp}`, `entry.cpp` (boot chunks), `test_config_and_manifest.cpp`
  2. **Monster probe generalization:** `monster_probe.{h,cpp}`, `entry.cpp` (trace-file read chunk), `test_story_modules.cpp`
  3. **UI `{0}` & Story `\"` fixes:** `text_utils.{h,cpp}`, `ui_hook.cpp`, `story_hook.cpp`, `guards.py`, `story_binary.py`, `builders/stories.py`, `test_utf_and_text.cpp`, `test_story_and_textures.py`

---

## Changes

### 1. First-Boot IL2CPP Fallback Null-Dereference `SIGSEGV` Fix
- `runtime/src/core/boot_policy.h` (`FallbackPollState`, `FallbackAction`): Pure platform-neutral fallback state machine that never triggers before `il2cpp_get_corlib() != nullptr`, disarms immediately once `g_il2cppInitEntered` or `g_hooksInitialized` is true, requires a 1500 ms settling window for genuine late-attach, and exits cleanly at the 60 s cap without forcing a blind fallback.
- `runtime/src/il2cpp/il2cpp_api.{h,cpp}`: Added optional `il2cpp_get_corlib`, `il2cpp_thread_current`, and `il2cpp_thread_detach`; updated `AttachCurrentThread()` to return `Il2CppThread*` and added `DetachCurrentThread()`.
- `runtime/src/hooks/graphics_hook.{h,cpp}`: Added `Install(bool applyImmediately = true)` and `g_pendingInitialApply` so off-main-thread late fallback defers `Application::set_targetFrameRate` to the first `UIPanel.LateUpdate` tick on `UnityMain`.
- `runtime/src/platform/android/entry.cpp`: Added `g_il2cppInitEntered`, optional `Hook_il2cpp_init_utf16`, `ScopedIl2CppThread` attach/detach guard for `!onUnityMain` fallback, and replaced the blind 5-second sleep with the `FallbackPollState` loop.
- `runtime/tests/test_config_and_manifest.cpp`: Added host regression tests covering cold boot >5 s, slow `o_il2cpp_init`, 60 s timeout exit without blind fallback, genuine late-attach settling, and missing `il2cpp_get_corlib`.

### 2. Generalized Opt-In `monster_probe`
- `runtime/src/hooks/monster_probe.{h,cpp}`: Removed hardcoded `kBoss = 301803`, `kYui = 600201`, and 6-skill DB predicates. Added `ProbeFilter::Parse()` (empty `monster_detail.trace` = wildcard capture for any boss/shadow; optional `unit=`/`enemy=`/`skill=`/bare IDs and `#` comments), `OpenBudget` (2 opens/unit, 16 tracked units, 32 total opens), and a 256-entry mutex-guarded `DbRingBuffer` covering `unit_enemy_data[12]`, `enemy_comment_override[1]`, and `skill_data[46]` that flushes correlated records on `Initialize()` plus immediate scoped logging while `building > 0`.
- `runtime/src/platform/android/entry.cpp`: Preserved the JP 330 Build ID gate (`ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`) and reads up to 4 KB of `<modDir>/monster_detail.trace` into `InstallProbe(traceText)`.
- `runtime/tests/test_story_modules.cpp`: Added `MonsterProbeHelpers()` testing wildcard/filtered parsing, budget caps, newest-wins DB ring-buffer deduplication, and `unit`/`enemy`/`shadowUnit`/block-hash correlation.

### 3. UI `{0}` Placeholder & Story Literal `\"` Escaping Fixes
- `runtime/src/core/text_utils.{h,cpp}`: Updated `FixLiteralEscapes` to unescape `\"` -> `"` (without collapsing `\\`), added `UnescapeLiteralQuotes` for swapped binary story scripts, and added pure `HasIntroducedPlaceholder`, `PlaceholderParityOk`, and `HasBalancedFormatBraces` helpers.
- `runtime/src/hooks/ui_hook.cpp`: Marked `LastConstTextEval::isFormatted` so `ConstText.Format` never persists a format-template `textId` into `TrackedLabelInfo::constTextId`; required `hasJp` before `constTextId` fallback; guarded all `EvaluateLabelText` and `Hook_UIText_set_text` sinks with `!HasIntroducedPlaceholder(currentStr, cand)`; added reentrant RAII `SetTextScope` (save/restore `t_setTextScope`) and template parity/brace validation in `Hook_CustomUILabel_SetText`; added `HasBalancedFormatBraces` guard in `Hook_ConstText_Format`.
- `runtime/src/hooks/story_hook.cpp`: Added atomic `SanitizeReplacementQuotes()` for `bundle::Source::Replacement` (fast UTF-16 scan over `PRINT`/`CHOICE`/`TITLE`/`OUTLINE`, validates `args` element class == `stringClass`, stages/pins all edits and re-verifies headers/slots before any `Generation::Store` commit; zero writes when no `\"` present).
- `compiler/eris_compiler/{guards.py,story_binary.py,builders/stories.py}`: Added `unescape_story_quotes` (applied in `decode_story_blocks` and timeline matching, preserving `\\`) and `has_introduced_placeholders` (applied to `story.json` so Home Screen/Story entries cannot introduce `{0}` absent from JP while preserving dropped `{playername}` -> `"Knight-kun"`).
- `runtime/tests/test_utf_and_text.cpp` & `compiler/tests/test_story_and_textures.py`: Added regression tests for `\"` vs `\\`, `HasIntroducedPlaceholder`, `PlaceholderParityOk`, `HasBalancedFormatBraces`, `decode_story_blocks`, and `build_stories` `story.json` filtering.

---

## Local Verification & Unverified Items

- **Passed locally:**
  - `git diff --check` in `D:\Eris` — **PASS** (zero whitespace/conflict issues across 18 modified + 1 new file).
  - `python -m pytest -p no:cacheprovider -ra` in `D:\Eris\compiler` — **24/24 passed** in 5.07 s.
- **Unverified (no local C++/NDK/JDK toolchain on PATH; owned by Chores/CI & MuMu QA):**
  - Host C++17 CTest (`ASan/UBSan`) build & execution (`Runtime CI`).
  - Android NDK r27c `arm64-v8a` and `x86_64` `liberis.so` build & 16 KB ELF / `liberis.map` verification (`Runtime CI`).
  - Manual `Patcher CI` dispatch on the PR branch SHA to bundle the new `liberis.so` into a QA APK.
  - Live MuMu `#0 Eris_Test` (Android 15, Priconne JP v330) QA.

---

## Test Focus

1. **Host CTest (`Runtime CI` ASan/UBSan):** Confirm all 5 test binaries (`test_eh_frame`, `test_story_modules`, `test_utf_and_text`, `test_config_and_manifest`, `test_translation_store`) compile cleanly under `-Wall -Wextra` and pass.
2. **Android NDK r27c (`Runtime CI`) & `Patcher CI`:** Confirm `arm64-v8a` + `x86_64` `liberis.so` build cleanly with zero warnings and package cleanly via `Patcher CI`.
3. **MuMu `#0 Eris_Test` First-Boot Cold Launch After Repatch:** Repatch Priconne JP v330 and cold-launch immediately -> verify zero `SIGSEGV`, clean `Hook_il2cpp_init(IL2CPP Root Domain)` (even if startup exceeds 5 s), and localized EN Title/Home on the first attempt.
4. **MuMu `#0` Generalized Monster Probe:** Place an empty `monster_detail.trace` alongside `config.json` (`log_level=debug`) -> open any accessible Boss and any Shadow (e.g., Tower of Luna Kokkoro Shadow) -> confirm `[Monster] unit=<id> open=1` blocks, correlated DB rows (`unit_enemy_data[12]` / `enemy_comment_override[1]` / `skill_data[46]`), plate metrics, and `A=1 U25BA=...` font checks; remove `monster_detail.trace` and confirm zero probe hooks/logs.
5. **MuMu `#0` Story `\"` & UI `{0}` Verification:** Play a `\"`-bearing story (e.g., Tutorial Story 21/22 or `storydata_2000007`) in both Lean JSON and Full Stories binary swap modes -> confirm clean `"` (no `\"`); inspect formatted `ConstText` UI screens (`Lv.`, `Stage`, `Remaining`, Home Screen) -> confirm zero literal `{0}` overwrites/leaks.

---

## Remaining Chores

- Stage and split the working tree into 3 atomic commits on `fix/phase4c-boot-probe-and-text` (note: `runtime/src/platform/android/entry.cpp` has hunks for Commit 1 and Commit 2; include untracked `runtime/src/core/boot_policy.h` in Commit 1).
- Push branch, open PR against `ImaterialC/Eris:main`, verify `Runtime CI` + `Compiler CI` green, and manually dispatch `Patcher CI` on the PR head for MuMu `#0 Eris_Test` live QA.
- After merge and verification, refresh pack via `Pack CI` so newly compiled `stories/**/*.json` and `story.json` also reflect the compiler fixes.
