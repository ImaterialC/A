# DaringTact Runtime Core Audit

**Scope:** read-only inspection of `Archive/DaringTact-main/` at Eris baseline `2c7b2500c81605effb7c713ab72f8ffd67b3ba56` (local `main`; clean worktree). This follows the [lead baseline audit](https://github.com/ImaterialC/A/blob/1d4d3f92c3b6e6bc2735acd74483b02de6b84fc1/Eris/Reports/2026-12-22_Baseline-Audit-Lead.md). No Eris files were changed and no build was run.

## Findings

- **Naming and storage:** the surface consistently brands the product `DaringTact`; Android module name is `daringtact` (`jni/Android.mk:10-12`). Windows config path is `DaringTact` and log is `daring_tact.log`; Android config searches `/sdcard/Android/media/.../DaringTact`, `/storage/emulated/0/Android/media/.../DaringTact`, app `Android/data` and `/data/{data,user}/0` locations (`src/config.cpp:33-74`). Android file log is `daringtact.log`, while its guide documents `daring_tact.log`; logcat tag is `DaringTact` (`src/logger.h:19-21,58-72`; `ANDROID_GUIDE.md:18-27`). README credits MinHook, Dear ImGui and Hachimi-Edge, and disclaims Cygames/DMM affiliation (`README.md:193-203`).
- **Plugin claim:** no C++ discovery of `libdaringtact_*.so` exists. Android loader calls found are for `libil2cpp.so` only (`src/il2cpp/il2cpp_api.cpp:47-54`). The README’s `LibNative.Runtime.dll` claim is Windows-specific (`README.md:18`); the optional Android plugin-prefix claim in the lead material is not implemented in this runtime.
- **Android parity:** Android uses Dobby where Windows uses MinHook and page warming; Android `EnsureAddressDecrypted` returns true without the Windows decrypt/page-protection path (`src/hook/detour.cpp:16-77`). The Android makefile includes `graphics_hook.cpp`, but CMake’s source list does not (`jni/Android.mk:20-36`; `CMakeLists.txt:8-23`). Android builds target `arm64-v8a` and `x86_64`, API 24, with a 16 KiB max-page linker flag (`jni/Application.mk:1-2`; `jni/Android.mk:41`). The Android makefile does not include the Windows GUI sources, so the Windows F1 overlay is not part of this Android target.
- **Movies:** binary movie path redirection is implemented via AssetBundle and CRI movie hooks (`src/hooks/bundle_hook.cpp:57-103,124-146`) and the bundle manager indexes `translations/movies` as files (`src/translation/bundle_mgr.cpp:74-126`). The DaringTact-Tools README promises `translations/movies/movie_<id>.json` cue manifests and overlay playback (`Archive/DaringTact-Tools-main/README.md:29-32,236`). No movie JSON reader, cue scheduler, or subtitle overlay is present in this C++ runtime; `.json` handling found in texture code is atlas metadata (`src/translation/texture_mgr.cpp:559`). Movie subtitle JSON playback is **missing** from this runtime.
- **Fonts, textures and Android fault handling:** custom Unity Font AssetBundle discovery/loading is present (`src/translation/font_mgr.cpp:240-320`); texture replacement and `LoadImage` calls are present (`src/translation/texture_mgr.cpp:406-420,559,674-682`; `src/hooks/texture_hook.cpp:193-228`). These features are not evidence of Android parity under live Unity. `platform.h` maps Android `__try` / `__except` to ordinary `if` / unreachable `else if` (`src/platform.h:38-43`), so Windows SEH guards do not catch Android faults. Font loading adds a process-wide SIGSEGV handler and shared `sigjmp_buf`/flag around Unity calls (`src/translation/font_mgr.cpp:64-133`); signal delivery on other threads can interact with that shared jump state. This is a code-level crash risk, not a reproduced failure.
- **IL2CPP fragility:** `il2cpp_api.cpp` falls back to fixed `libunity` table RVAs (22 entries, `:157-181`) and a fixed ARM64 byte signature plus fixed `.text` base/size (`:188-198`). These depend on Unity build/layout. No numeric C# vtable slot lookup was found; `db_hook.cpp` does depend on positional method enumeration indices 8, 9, 18, 29, 33, 55 guarded by `methods.size()==56` (`:499-518`).

## Hardcoded layout and identifier inventory

Offsets below are literal object/array layout assumptions, with citations to their uses (duplicate reads/writes omitted). These values are not validated against runtime metadata:

| File | Offsets / positional indices | Evidence |
|---|---|---|
| `src/hooks/ui_hook.cpp` | `0x10`; `0x288,0x294`; `0x1A0,0x221,0x22C`; `0x60`; `0x1A8,0x1B0,0x1B8,0x1DC,0x20C,0x210,0x220,0xAC,0xB0,0x190,0x198`; `0x58,0x250,0x1E0,0x25C,0x2C0`; `0x80,0x298` | `:124-180,246-293,364-413,528-564,582-809,1287-1365`; comment-only method RVAs `0x3322960,0x3325A70,0x3321790,0x3328E70` at `:1415-1439` |
| `src/hooks/story_hook.cpp` | `0x00,0x10,0x18,0x430,0x28,0x30,0x60,0x78,0x20`; element stride `24`; `0x08,0x14`; `0x198,0x304,0x38,0x88,0x80,0x90,0x48,0x50` | `:57-73,194-196,276-279,398-442,731-735,812-853` |
| `src/hooks/db_hook.cpp` | `0x18`; method-order indices `8,9,18,29,33,55` | `:103-105,499-518` |
| `src/hooks/texture_hook.cpp` | `0x20,0x1D0` | `:79,91` |
| `src/translation/texture_mgr.cpp` | SpriteData fields `0x10,0x18,0x1C,0x20,0x24,0x28,0x2C,0x30,0x34,0x38,0x3C,0x40,0x44`; Unity/List fields `0x10,0x18,0x28` | `:172-184,310,324,337-338` |
| `src/translation/font_mgr.cpp` | Unity object cached pointer `0x10` | `:164-168` |

Obfuscated identifiers explicitly tried by runtime: `story_hook.cpp:135-154` classes `BEEMCBAGCAE`, `JNMONIALJPG`; methods `BCLGOLJFIHD`, `GBBKCPKMALH`, `PAHKBAIHOBF`, `FGGNGJDACAC`, `HPLIALLHNAG`, `LNJJODDLLHJ`. `db_hook.cpp:514-518` method alternatives `FOLKHKIMOIO`/`OBFLFPCEPIA`, `PJGDCBGAJNH`/`GBJKHKANIJO`, `NAMHGBJCOGC`/`DLEODIJLJNG`, `NAPBKDBEEDK`/`AOOFMDLCKCJ`. Other discovered IL2CPP names are readable Unity/game API identifiers rather than obfuscated symbols.

## Build and workstation readiness

- Read-only probes: `ANDROID_NDK_HOME`, `ANDROID_NDK_ROOT`, `ANDROID_HOME` unset; `ndk-build.cmd`, `cmake`, `ninja`, `cl` not found. `where.exe` for each returned `INFO: Could not find files for the given pattern(s).`
- `python3` resolves to the Windows Store alias and prints: `Python was not found; run without arguments to install from the Microsoft Store, or disable this shortcut from Settings > Apps > Advanced app settings > App execution aliases.` `py -3 --version` reports Python 3.15.1; UnityPy import fails with `ModuleNotFoundError: No module named 'UnityPy'`; Pillow 12.3.0 is installed.
- Bundled Dobby archives exist (arm64-v8a 232,876 bytes; x86_64 256,588 bytes). Internal archive members, object ABI, and page alignment are **UNVERIFIED** because archive/ELF inspection tools were unavailable. The linker flag alone does not verify a produced `.so`’s load-segment alignment. No Android/Windows build was attempted.

**Overall:** the source includes substantial Android runtime functionality, but the README overstates movie subtitle playback and Windows parity. Runtime-specific Unity RVAs, ARM64 signature/range, positional method slots, and raw structure offsets are the primary update fragility. Build readiness is **UNVERIFIED** on this workstation.
