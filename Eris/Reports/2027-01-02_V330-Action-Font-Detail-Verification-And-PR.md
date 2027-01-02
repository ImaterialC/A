# v330 Action, Font & Detail Verification and PR Report

- **PR:** https://github.com/ImaterialC/Eris/pull/38 (`fix/v330-action-font-detail` → `main`)
- **Head SHA:** `ab40b2bcb3d26bad6c5d12b3cb075a04c56d9494`
- **Base SHA:** `837f78975935cb4a872bc11b3a934ae4903b654a`
- **Unrelated file preserved:** `docs/README.md` (untouched, unstaged, uncommitted)

## Changes Committed (17 files)
- **12 source files** on `fix/v330-action-font-detail` (exact list from coding handoff)
- **5 extended existing test files** (no new test files or CMake targets):
  - `compiler/tests/test_xunity_ui_and_credits.py`: Miyako fixture extended with `build_master` assertions (col `19` / `"019"` excluded on `skill_action` and `labyrinth_skill_action_replace`; col `20`, `unit_enemy_data` col `12` `►` bullet, and regex lookup preserved)
  - `compiler/tests/test_packager_and_validate.py`: Parametrized validator test rejecting protected `skill_action`/`labyrinth_skill_action_replace` col `19`/`"019"` even with plain text and valid checksums, while `unit_enemy_data` and `const_text.json` `►` bullets pass
  - `runtime/tests/test_translation_store.cpp`: Verifies `LoadAll` drops col `19` on `skill_action` (core) and `labyrinth_skill_action_replace` (shard) while preserving col `20`, `enemy_comment_override`, and LF-split `skill_data`
  - `runtime/tests/test_skill_detail.cpp`: Verifies wrapped multi-line bullet segments preserve the measured face flag
  - `runtime/tests/test_monster_detail.cpp`: Verifies fallback bullet `>` preservation across wrapped lines

## Verification Results
- **C++ syntax check / host CTest:** Skipped locally (`clang++`, `cmake`, `ctest` not on `PATH` and no NDK found in standard env/paths). Ubuntu `Runtime CI` owns host CTest + ASan/UBSan + ARM64 NDK builds.
- **Compiler pytest:** `49 passed, 2 skipped in 6.99s` (`PYTHONPATH=D:\Eris\compiler python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short`)
  - Single mechanical fix applied before final run: passed missing `{}, set()` args to `build_master` in the new test assertion.
- **Real-corpus smoke build:** `D:\Eris-Artifacts\v330-action-font-smoke\ofl` (`imaterialc-priconne-en` v`2027.01.02+local`, `1m43s`)
  - `master=189177, const=0, ui=139025, stories=2620, story_dict=127671, fonts=2, bundles=347, tex2d=0`
- **`validate-pack --verify-font-objects`:** `PASS`
- **Core ZIP inspection:**
  - `shards=[]`
  - `skill_action rows=1 col19=0 col20=1 nea_123300102=False nea_123301103=False`
  - `labyrinth_skill_action_replace rows=0 col19=0`
  - `unit_enemy_data rows=2484 col12_bullets=1517`
  - `enemy_comment_override rows=253 col1_bullets=253`
  - `fonts_composite=['fonts/composite-v1/coverage.json', 'fonts/composite-v1/font_base.unity3d', 'fonts/composite-v1/font_nunitoextrabold.unity3d']`

## Notes / Next Steps
- Zero CI polling or merge performed.
- No MuMu #0 access in this turn; live Android 15 device QA awaits CI-built ARM64 `liberis.so`/APK.
