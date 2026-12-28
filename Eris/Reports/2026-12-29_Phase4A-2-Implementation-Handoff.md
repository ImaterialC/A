# Phase 4A-2 implementation handoff

[PR #16](https://github.com/ImaterialC/Eris/pull/16) targets `main` at `2c6feb8e2f86c2d75f66286b6933cb65002bdd5e`. Branch `feat/phase4a2-modules-story-auto` is open and unmerged at [f011b5e543a00e42eb846ec1ed3134131eee6286](https://github.com/ImaterialC/Eris/commit/f011b5e543a00e42eb846ec1ed3134131eee6286).

## Changes

All 23 files are under `runtime/`. The implementation follows [Rev 2, section 6](https://github.com/ImaterialC/A/blob/1f9f5159a99735999cb74c7f4e846450fb02301b/Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md).

- `CMakeLists.txt`, `src/platform/services.h`, `src/platform/android/{entry,hook_engine_dobby,services,symbols}.cpp`, `src/core/logger.{h,cpp}`, `src/data/bundle_index.cpp`, `src/il2cpp/il2cpp_api.{h,cpp}` and `tests/host_services.cpp` build the same shared hooks on both targets. Entry and Dobby moved from `src/android/` and `src/hook/`. Link-time services isolate paths, logcat and symbol lookup.
- `src/core/config.{h,cpp}`, `src/modules/story_config.h` and `src/modules/registry.{h,cpp}` implement Phase 4B bounds, unique built-in IDs, one installation and per-module health. `ParseJson` defaults the module off. `SerializeJson` merges owned keys and retains unknown fields, modules, numeric precision and invalid blocks.
- `src/hooks/story_hook.cpp` owns detours and managed handles. `src/modules/mod_story_instant_auto.{h,cpp}` owns page snapshots and active-time decisions. Instant reveal requires timer ownership and completion bindings. Tutorials stay native. `Drive` polls the typewriter and samples the final label. Only a true click inside the matching native Auto update is withheld while Auto is on. Voice-end notifications are advisory and live playback takes precedence. Scene ticks recheck feed and voice state. The independent watchdog releases only the voice wait.
- `src/hooks/bundle_hook.cpp` propagates a single unambiguous script digest through copied lists without overwriting conflicting evidence. `Ready` logs deduplicated rejection reasons.
- `tests/test_config_and_manifest.cpp` and `tests/test_story_modules.cpp` cover preservation, invalid input, registry health, copied lists and simulated timing.

## Verification

Local `git diff --check` and the staged check passed. Platform include and call grep found no matches across shared sources. Local CMake and NDK builds were UNVERIFIED on Windows.

[PR Runtime CI](https://github.com/ImaterialC/Eris/actions/runs/52378480484) and [push Runtime CI](https://github.com/ImaterialC/Eris/actions/runs/52378448619) passed on this head. Host ASan/UBSan CTest passed 4/4. NDK r27c built arm64-v8a and x86_64. Both PR jobs verified 16 KB ELF alignment, dependencies and exports for stripped and symbol builds.

## Remaining Verification

- [ ] **UNVERIFIED - MuMu Android 15, JP 12.10.0 (330) real playback first.** Back up the active config. Compare absent and disabled against 4A-1. Cold-start enabled and check effective capabilities, scene tick, native Auto click context and one completion and advance per eligible page. Restore and restart afterward.
- [ ] **UNVERIFIED - Test Focus.** Compare EN/ID bundle and JSON dialogue, combined accents, tags, continuations and empty pages. The counter targets Latin dialogue and common emoji clusters. Check 50 silent characters at 40 and 60 ms per character (2,450 and 3,450 ms), delayed, missing and stuck voice, post-voice pad, no same-frame feed, pause, backlog, choices, manual advance, Auto toggles, skip and exit.
- [ ] **UNVERIFIED - Trace regressions.** Confirm story 11 across three list identities with native tutorial behavior. Check story 2000005 with a full pack and confirm the 32/31 timeline mismatch still rejects safely.
- [ ] **UNVERIFIED - Remaining Chores.** Device fallback with missing bindings, broader lint and source documentation remain with testing and chores.
