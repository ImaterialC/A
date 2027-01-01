# Eris v330 skill plates and paragraph lookup

[HANDOFF: READY FOR TESTING & CHORES]

Local branch `fix/v330-skill-plates-paragraphs` starts at [7e268457](https://github.com/ImaterialC/Eris/commit/7e2684576ca9889ceab4d0cb294455c782e44036). Source changes remain uncommitted. The pre-existing `docs/README.md` edit is unrelated.

## Changes

- `runtime/src/hooks/skill_detail_hook.{cpp,h}` and `ui_hook.cpp` register the active list's body labels by the plate's typed `detailText` field before the native setter. `TryLayout` checks multiple pooled plates by UTF-16 value and live panel. `Plan::Prepare` uses the path only for settings. `IsDetailRow` protects native, unmatched and recycled skill bodies while leaving title and monster behavior intact.
- `compiler/eris_compiler/xunity_parser.py` and `runtime/src/data/translation_store.cpp` retry hard-wrapped Japanese as a single literal after existing lookups miss. Keep blank paragraphs separate, validate placeholders against the original and preserve output line breaks. Added assertions to `compiler/tests/test_xunity_ui_and_credits.py` and `runtime/tests/test_translation_store.cpp`.
- `runtime/CMakeLists.txt` excludes GNU-style core and host test warning flags on MSVC.

## Static findings

The packed and installed JP v330 ARM64 libraries share build ID `ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`. In the installed split, the controller callback at `0x43dbadc` reads the tuple and calls plate `Initialize` at `0x43dbc2c → 0x43dbc9c`. Kind 1 uses `detailText` (+0x28), distinct from `titleText` (+0x20). At `0x43dbe38` it calls `CustomUILabel.SetText` with the tuple string and an empty argument array. This formats the string at `0x730b2c8` and compares by value before setting it. A formatted copy or reused equal string breaks the old post-bind pointer test.

The companion JP PC prefab maps `detailText` directly to `PartsUnitSkillDetailTextPlate/DetailLabel`. The scroll panel's authored clip is 566×380. Neither the live Android path nor the precise failed condition for each Nightly 900 timeout is recoverable from the aggregate log.

## Test Focus

1. On Android v330, open Slimy Darling♡, Snowstep++ and True Ruin: Spiresbane Blade. Check `live-plate` path and identity, `wrap-width` (538 for 566), `description-rows`, `effect-hit` and `applied`. Inspect full-width wrapping, all nine Snowstep++ lines as one input, no isolated immunity translation, scrolling, reopen, miss and disable/restore. Check `sample-missing`, `tuple-mismatch`, `text-mismatch`, `panel-null`, viewport/font and wrap diagnostics if needed.
2. Rebuild from real PriconneRe-TL and JP data. Inspect Nea 123301's `unit_data.comment` in `master.json` and Chara Details. Check scoped and wildcard lookup, exact multiline precedence, CRLF, escaped LF, color wrappers and placeholder mismatches.

## Remaining Chores

The sole direct MSVC C++17 `/Zs` invocation covering all four changed C++ units exited 2. I omitted the CMake-supplied `ERIS_RUNTIME_VERSION="0.1.0"` definition, producing C2065 at `pack_manifest.h:27` in each unit. No retry. Compilation, Android rendering, compiler output and tests remain unverified. Run the configured builds, focused suites, lint and documentation review.
