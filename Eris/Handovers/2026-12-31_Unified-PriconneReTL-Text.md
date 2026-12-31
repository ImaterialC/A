# Eris unified text compatibility · 2026-12-31

## Changes

Local branch `feat/unified-priconne-text` starts at `main@b79c0cdeb3799b28daaa8e68913b8b0e3398b13a`. The 16 source and test files are uncommitted. [Locked plan](https://github.com/ImaterialC/A/blob/77863c9cca4578204bb780bef9edb25ab338fe22/Eris/Plans/2026-12-31_Unified-PriconneReTL-Text-Compatibility-Plan.md).

- `xunity_parser.py`, builders `master.py`, `ui_and_const.py`, `stories.py`, `packager.py` and `validator.py` implement deterministic tier/path/line ordering, Tier 3 first for master cells, literal conflict reporting, exact quotes and padding, ConstText reuse and disjoint wildcard/story keys. Tier 5 contributes single-line labels up to 40 code points to UI. Longer lines remain eligible for ConstText and uncovered story fallback. Guards are unchanged.
- `dynamic.py` and `mod_ui_regex.{h,cpp}` add audit counts, BMP ranges, repeats capped at 64, up to eight optional variants and a mandatory literal filter. Splitter captures consult dictionaries and allow one nested regex pass under the same 32,768-step budget.
- `translation_store.cpp`, `ui_hook.cpp` and `story_hook.cpp` preserve scoped precedence, whitespace and outer NGUI colors, handle ruby/dot and retain VN access to keys moved into UI. Exact keys win over padding aliases. Added cases in `test_xunity_ui_and_credits.py`, `test_phase4c.py`, `test_translation_store.cpp` and `test_phase4c.cpp`.

### Pinned pack measurements

Both builds and validations **passed** against a clean detached `PriconneRe-TL@89d714caf6a9741b78b6ccb045e50db4bbcf3a47` with Python 3.12. UnityPy warned about fallback version `6000.0.0f1`. Logs, packs and build reports are in `D:/tmp/eris-text-89d714ca/{before,measured}` with sibling logs. From the Eris root, with `PYTHONPATH` pointing to its compiler directory, each build used the following inputs.

```sh
w=D:/tmp/eris-text-89d714ca
cache=D:/Eris-Artifacts/phase4c-full-qa/cache
out="$w/measured" # before on the base revision
eris-compile build --profile compiler/profiles/priconne-retl-en.json --retl-dir "$w/retl" --master-db "$cache/master_jp.db" --const-text-bundle "$cache/const_text/10071920/Android/consttext_consttext.unity3d" --skip-textures --passthrough-story-bundles --cache-dir "$w/cache" --out "$out"
eris-compile validate-pack "$out" --schema docs/specs/eris-pack.schema.json --verify-font-objects
```

| Metric | Base | Branch |
|---|---:|---:|
| UI wildcard entries | 74,213 | 138,685 |
| ConstText IDs | 5,510 | 5,539 |
| Story dictionary | 191,440 | 127,562 |
| Exact UI/story overlap | 7,113 | 0 |
| Distinct UI/story keys | 258,540 | 266,247 |
| Compiled declarations / dropped | 2,260 / 1,869 | 2,615 / 1,514 |
| Regex rows after expansion | 2,265 | 2,845 |
| ui_paths.json bytes | 12,142,243 | 18,083,548 |
| story.json bytes | 35,963,150 | 30,427,347 |
| ui_regex.json bytes | 1,418,149 | 1,632,721 |
| core.zip bytes | 43,141,300 | 43,105,295 |

Core SHA-256 before `25edf69bd8ac788e0f143d245ac45286b8163403119358baaf5db3c2bad387a3` and after `33c56ac01479310b0dd69d824e29c9fd1fd60af9f81948a77e62b8c967b01163`.

- Scanning all text files found 4,129 declarations in **887** files, exceeding the plan's 81. MasterDB and Character alone account for 365 and 359 files. The base compiler was counted separately on the same declarations. Of 3,030 unique eligible rules, technical drops fell from 770 to 415. The other 1,099 exclusions are duplicates (1,098) and Version (1). New technical drops include unsupported structures (282), class escapes (77), prefilters (33), variant limits (7), negated classes (5), backreferences (4), escapes, capture limits and quantified choices (2 each), and one unanchored wildcard. See `ui_regex_audit` for source examples.
- All nine requested buttons, `閉じる=Close`, `ペコリーヌ=Pecorine`, both target splitters and three credits are present. Upstream supplies `いいえ=Nope`. No protected IDs, kana headings or one-character wildcard/story keys remain. Of 1,994 old raw keys absent, 1,929 have padded equivalents, 64 are short and one Event/Event.txt translation drops `{{A}}`, failing UI parity.
- `literal_conflicts` records 13,118 occurrences across 12,626 keys. Of 187,789 master cells, 38,495 translations changed. ConstText retained all old IDs, changed 168 values and added 29. Review wording on conflicting rows, especially database vs UI and character variants.
- Combined key/value bytes rose from 46,149,655 to 46,554,989. At 80–112 overhead bytes per key, estimate **65–73 MiB** for the two maps, excluding padding/ruby aliases, allocator slack, parse peaks and other indices. Up to 2,785 additional bare keys may be indexed from padding. Actual Android RSS is unverified. Both packs contain 2,363 timelines and 2,367 Android story bundles. No aligned JP dump was supplied, so coverage was zero and uncovered long lines remain in story.json. Test pruning with aligned dumps.

## Test Focus

Check exact vs padded labels in both load orders, CRLF, gradient and precolored outputs, ruby/dot, dynamic widgets, Monster Detail isolation, and VN timeline priority. Exercise `「ペコリーヌ」のEX装備`, area prompts, plain r: captures, malformed ranges, optional groups, placeholder safety and budget exhaustion. The pack has 305 splitter rows. Android rendering remains unverified.

Schema stays at 1. Base loader source indicates it skips 577 brace-repeat rows including 354 with u: ranges, leaving 2,268 compatible rows. Verify with an actual old binary. Use the updated runtime and validator together because older VN fallback cannot see relocated wildcard keys and older validation can reject new patterns.

## Remaining Chores

The single standalone NDK clang++ syntax check exited 1 at `pack_manifest.h:27` because the invocation lacked CMake's `ERIS_RUNTIME_VERSION` definition. No retry. Final runtime edits are uncompiled. Run the configured Debug build, CTest (translation_store, phase4c, utf_and_text, monster_detail), compiler pytest, lint, source docs and device smoke/RSS checks. The implementation handoff excludes source commit, push and merge.
