# Unit Skill Details and UI regex capacity

[HANDOFF: READY FOR TESTING & CHORES]

Local Eris implementation on [main at 3df2bab](https://github.com/ImaterialC/Eris/commit/3df2bab5c5b772612a75a712a82b2f3b1f62cadd) following the [locked plan](https://github.com/ImaterialC/A/blob/580f9b80e5048a4db7f47229ddf79d6b8864a5d4/Eris/Plans/2026-12-31_Skill-Detail-Module-And-Regex-Capacity-Plan.md). Source remains uncommitted. Only this handoff is published.

## Changes

- `dynamic.py` counts mandatory bigrams once per emitted rule, then `index_rules` chooses the rarest with stable literal-order ties. `validator.py` checks the canonical rule and mandatory gram, including legacy packs and the single-Han exception. `xunity_parser.py` and the builder account for Units drops separately.
- `mod_ui_regex.{h,cpp}` and `ui_hook.cpp` support 4,096 UTF-8 bytes per pattern, input, replacement and result, 32 captures, 16,384 rules, 16 MiB JSON and 65,536 work units. Repeated grams collect each bucket once. Rule precedence stays in source order.
- `skill_detail_hook.cpp` captures the intact translated description before splitting. `Rebuild` groups effect bodies by title, strips U+3000, CR and LF, and tries wildcard UI lookup then regex. Misses retain original managed strings. `mod_skill_detail.cpp`, `detail_metrics.h` and the shared Monster wrapper use live advances, clip width minus 28 px, ClampContent, hanging indents and glyph checks before measuring. An uncovered arrow retries on the stock face. Unmeasurable or indivisible lines leave the native block intact.
- Config, registry, IL2CPP exports, Android startup and UI bindings integrate `mod_skill_detail`. `RuntimeConfigStore.kt` and `HomeScreen.kt` add the default-on switch and isolated reset/undo.

## Pinned compiler audit

Both runs used a clean archive of [PriconneRe-TL f365642](https://github.com/ImaterialC/PriconneRe-TL/commit/f36564230fef2145e1689c92523d5e38b7e3e75c) under `src/BepInEx/Translation/en`. Local edits were excluded. Ran `eris-compile build --profile compiler/profiles/priconne-retl-en.json --retl-dir <archive> --out <before-or-after>` with the local compiler. No DB dumps were supplied. Master and Const counts were zero. These were audit builds only.

| Measurement | Before | After |
|---|---:|---:|
| Units files / r / sr | 377 / 1,315 / 0 | 377 / 1,315 / 0 |
| Units compiled / emitted / dropped | 1,315 / 1,315 / 0 | 1,315 / 1,315 / 0 |
| Units max pattern bytes / replacement bytes / captures | 715 / 658 / 8 | 715 / 658 / 8 |
| Units largest bucket | アッ 404 | 5ア 15 |
| Units 敵単 / 自分 / 範囲 | 19 / 40 / 19 | 0 / 0 / 0 |
| All parsed / compiled / emitted / dropped | 4,134 / 2,620 / 2,850 / 1,514 | 4,134 / 2,620 / 2,850 / 1,514 |
| All largest bucket | アッ 516 | ジ自 and 復味 22 each |
| All 敵単 / 自分 / 範囲 | 20 / 61 / 29 | 0 / 0 / 0 |
| ui_regex.json bytes | 1,639,571 | 1,638,803 |

Compared parser records, `ui_regex_audit` and emitted patterns. The maxima came from Misora (Christmas) 136301 line 77, Nephi Nela (Kimenbushin) 138201 line 67 and Tamaki (Summer) 107901 line 85 respectively. Muimi, Sheffy, Nea and Iroha (Christmas) retained 5/5, 7/7, 5/5 and 3/3 rules. Snowstep++ at Sheffy line 92 has a 359-byte pattern with five captures. Actual formatted input length needs device evidence. No Units rule was rejected. Outside Units, two capture-limit drops became unsupported structures (282 to 284). Other drop counts were unchanged.

## Android evidence and limits

Static inspection of the installed JP v330 ARM64 APK's `libil2cpp.so` (SHA-256 `aac70da9ab369c9bdf621f93d82c2bcd39fd2fb9d43dfcd419c8a54999f246d9`) correlated call sites and invoker shapes with PC interop declarations. The dialog's `display` calls `stringToLineStringList(string)` for description and effect lines, then controller `Initialize(List<ValueTuple<ePlateType,string>>)`. Plate delivery uses `Initialize(ePlateType,string)`. Native title/body sizes are 32/24. PC field names are `detailTextList` and `sizeList`.

The implementation gates on the JP build ID, resolves names and signatures dynamically, and checks enum values, tuple field offsets, array stride, live sizes and clip metadata. It uses managed List.Add and controller Initialize, with a rollback attempt on failure. No RVA is used as a binding. **Live resolution and rendering are unverified.** Inspect bounded `[Skill]` debug traces for missing fields, hierarchy, label identity, viewport rejection, misses and rollback.

## Test Focus

- Added Python and C++ `test_phase4c`, C++ `test_skill_detail` and JVM `RuntimeConfigStoreTest` cases. Set `ERIS_F365642_EN` to the pinned Translation/en root for the opt-in corpus case. Check size and capture boundaries, index parity, strict word breaks, arrows, missing glyphs, independent switches and reset/undo.
- On MuMu #0 with a complete pack, inspect Slimy Darling♡, Snowstep++, True Ruin: Spiresbane Blade and a long UB. Check first open, scrolling through the final line, recycled labels, reopening, literal and regex hits, JP misses, disabled/invalid settings and Monster/Shadow regressions.

## Remaining Chores

The single direct MSVC `cl /Zs /utf-8 /std:c++17 /EHsc` check over ten runtime and two test translation units exited 2. My invocation omitted CMake's `ERIS_RUNTIME_VERSION` definition (C2065 in four hook units). MSVC also flagged the existing escaped JSON literal inside the splitter assertion (C2017/C3688). Moved that literal outside the macro without changing the assertion. No retry. Android entry was outside that check.

Testing & Chores owns the CMake build, pytest, Debug CTest, sanitizer CI, JVM tests, full pack validation, Android build and live QA, lint, docs and source delivery. None of these gates ran in this coding pass.
