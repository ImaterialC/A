# Eris v330 skill plates and paragraphs verification

**Delivery blocked.** Production paragraph lookup crosses whitespace-only separators. The Windows host build also stops in an existing graphics hook.

- Eris branch `fix/v330-skill-plates-paragraphs` verified at `7e2684576ca9889ceab4d0cb294455c782e44036`. The eight feature files passed scoped `git diff --check`. The index was empty at both checks. The unrelated `docs/README.md` stayed unstaged and retained Git blob hash `d5f5c1c11d4f786190fb95bb26269bad6c40c39c`.
- PR URL and PR head SHA are unavailable. All Eris changes remain local and uncommitted.
- [Astra handoff](https://github.com/ImaterialC/A/blob/2093f168e0163b2599a2ac213fa475c4a8e0ae12/Eris/Reports/2027-01-01_v330-Skill-Plates-and-Paragraphs-Handoff.md)

## Smart Agent escalation

`ParsedCorpus.lookup()` in `compiler/eris_compiler/xunity_parser.py:435–443` treats a whitespace-only line as part of a hard wrap. It checks only for consecutive LF characters before removing line breaks. Run this with `python -B -X utf8` from `D:\Eris\compiler`.

~~~python
from eris_compiler.xunity_parser import ParsedCorpus

corpus = ParsedCorpus()
corpus.global_map["一段 二段"] = "First and second paragraphs."
print(repr(corpus.lookup("一段\n \n二段")))
~~~

Observed `'First and second paragraphs.'`. Expected `None` because the input has two paragraphs and no exact authored match. `TranslationStore::TranslateUIPath()` uses the same adjacent-LF guard at `runtime/src/data/translation_store.cpp:899`. Review both paths and retain exact-match precedence. Native runtime behavior for this reproducer remains unverified.

## Local verification

| Gate | Result | Evidence |
| --- | --- | --- |
| Compiler pytest | PASS | `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short` returned 46 passed and 1 skipped. |
| MSVC Debug x64 configure | PASS | Visual Studio 17 2022, MSVC 19.44.35230.0, `-DERIS_BUILD_TESTS=ON`. |
| MSVC Debug x64 build | FAIL | Initial build emitted C4819 under code page 932, C2015 at `mod_monster_detail.h:24`, and C2001 at `font_manager.cpp:364`. One retry with `-DCMAKE_CXX_FLAGS=/utf-8` compiled the modified runtime units with the CMake version definition. D8021 did not recur. C4530 warnings remained. The build exited 1 at the unchanged `runtime/src/hooks/graphics_hook.cpp:40` with `C2065: 'CLOCK_MONOTONIC': undeclared identifier` and `C3861: 'clock_gettime': identifier not found`. |
| CTest | UNVERIFIED | Build stopped before the test executables completed. |
| Nea 123301 read-only smoke | PASS | The compiler extracted `unit_data[123301][20]` from `D:/Eris-Artifacts/phase4c-full-qa/cache/master_jp.db`. `ParsedCorpus.lookup()` with the local PriconneRe-TL master map returned the exact authored English literal (232 characters) for all three Japanese lines. The DB and upstream checkout were read-only. |

## Hosted CI and live QA

| Workflow | PR-head result | Run / artifacts |
| --- | --- | --- |
| Pack CI | UNVERIFIED | No PR-head run |
| Runtime CI (ASan/UBSan, ARM64 and x86_64 NDK) | UNVERIFIED | No PR-head run or ARM64 `liberis.so` |
| Patcher CI | UNVERIFIED | No PR-head run or APK |

Live Android v330 MuMu #0 QA remains pending for Slimy Darling♡, Snowstep++, True Ruin: Spiresbane Blade, and Nea’s Chara Details bio.
