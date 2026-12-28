# Phase 4A-1 — Ready for PR

- **Repository:** `ImaterialC/Eris`
- **Base (`origin/main`):** `53433f508a29478b8635e51a9522b0ac50b341d6`
- **Branch:** `feat/phase4a1-story-swap`
- **Head SHA:** `2ce7a1dbe0e3f64ec110e8f451f757cefb553a4b`
- **Commit Message:** `feat(phase4a1): guarded story bundle swap, StoryHook alignment, typed IL2CPP probes, and ConstText CI`
- **Handoff Reference:** `ImaterialC/A@7c8508fadfa18fa8932b1ce3d4b5f9e8785085cc` (`Eris/Reports/2026-12-28_Phase4A-1-Implementation-Handoff.md`)

## Local Verification Results

- `git diff --check`: **PASS** (exit 0; LF-to-CRLF warnings only)
- YAML syntax check (`.github/workflows/pack-ci.yml`): **PASS** (`YAML OK`)
- `PYTHONPATH="D:/Eris/compiler" pytest compiler/tests -v`: **PASS** (`23 passed in 5.93s`)
- `PYTHONPATH="D:/Eris/compiler" python -m eris_compiler.contract_fixture --out "$TEMP/eris-4a1-contract" --schema docs/specs/eris-pack.schema.json`: **PASS**

> **Environment Note:** The system Python editable install of `eris_compiler` currently resolves to `D:\Eris-TrackA\compiler\eris_compiler`, which caused an initial `TypeError` on `PackProfile(..., texture_test_mode=True)` when `PYTHONPATH` was not set. No source changes were needed in `D:\Eris`; re-running with `PYTHONPATH="D:/Eris/compiler"` confirmed all 23 pytest cases and the contract fixture pass against the branch's compiler source tree. The editable install was left untouched to avoid disrupting `D:\Eris-TrackA`.

## Changed Files (26 files, +1535 / -748)

### Added
- `runtime/src/data/story_assets.cpp`
- `runtime/src/data/story_assets.h`

### Modified
- `.github/workflows/pack-ci.yml`
- `compiler/eris_compiler/builders/assets.py`
- `compiler/eris_compiler/builders/stories.py`
- `compiler/eris_compiler/builders/ui_and_const.py`
- `compiler/eris_compiler/cli.py`
- `compiler/eris_compiler/extractors.py`
- `compiler/eris_compiler/packager.py`
- `compiler/eris_compiler/story_binary.py`
- `runtime/CMakeLists.txt`
- `runtime/src/core/config.cpp`
- `runtime/src/core/config.h`
- `runtime/src/data/bundle_index.cpp`
- `runtime/src/data/translation_store.cpp`
- `runtime/src/data/translation_store.h`
- `runtime/src/hooks/bundle_hook.cpp`
- `runtime/src/hooks/bundle_hook.h`
- `runtime/src/hooks/story_hook.cpp`
- `runtime/src/hooks/story_hook.h`
- `runtime/src/hooks/ui_hook.cpp`
- `runtime/src/il2cpp/il2cpp_api.cpp`
- `runtime/src/il2cpp/il2cpp_api.h`
- `runtime/src/il2cpp/metadata_resolver.cpp`
- `runtime/src/il2cpp/metadata_resolver.h`
- `runtime/src/unity/font_manager.cpp`

## Next Steps
- Hosted GitHub Actions will run Runtime CI, Pack CI, and Patcher CI on `feat/phase4a1-story-swap` (`2ce7a1dbe0e3f64ec110e8f451f757cefb553a4b`).
- Local CMake/C++ and NDK builds were not run per task scope.
