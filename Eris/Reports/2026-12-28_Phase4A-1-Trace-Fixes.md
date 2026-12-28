# Phase 4A-1 trace fixes · MuMu Android 15 · JP 12.10.0 (330)

[PR #13](https://github.com/ImaterialC/Eris/pull/13) · `fix/phase4a1-330-trace-fixes` · [d723cfbd15f182d41fd4be5ab0a522abecef2c7e](https://github.com/ImaterialC/Eris/commit/d723cfbd15f182d41fd4be5ab0a522abecef2c7e) from `b8a267ba48aa12e694b0e183defcea08d465815a`.

## Changes

- The supplied trace narrows the failure to before field logging. It cannot identify the rejected check. In `il2cpp_api` and `metadata_resolver`, `EnsureStoryListLayout` now isolates live story offsets from open generic defaults, accepts the alternate type lookup export, checks inline value size against available array metadata and logs rejection reasons. It still requires inline CommandStruct and validated boxed offsets and enums.
- In `story_hook` and `bundle_hook`, `Loaded` and `StoryLoad` carry a weak list’s digest to a distinct manager result only for one nested immediate call with matching thread, manager, ID and parser evidence. Existing list evidence takes precedence. Independent loads cannot inherit by ID. DeleteFile guards and staged GC writes are unchanged.
- The resolver accepts dotted, plus and slash spellings of EventDelegate.Callback. `story_assets.cpp` reports empty index causes and rejection counts. `test_translation_store.cpp` adds valid, missing and tampered pack cases.

## Test Focus

Replay 2000003 with JSON alone. Check field, stride, session and observed setPrintText lines. With guarded sync swaps, verify inherited script and no JSON writes on selected commands. Exercise original retry, ambiguous and concurrent preloads, reentry and protected deletes. Confirm the immediate call actually nests inside the manager call. If loads are independent, trace the copy site before extending ownership.

## Remaining Chores

`git diff --check` passed. One MSVC /Zs attempt failed on GNU logger attributes and missing CMake ERIS_RUNTIME_VERSION. The ELF loader was excluded. No local tests or builds ran. Runtime CI ASan/UBSan CTest, NDK r27c, live playback, lint and source documentation remain unverified.
