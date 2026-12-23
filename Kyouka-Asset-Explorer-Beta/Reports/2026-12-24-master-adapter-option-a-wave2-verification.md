# Master DB Option A Wave 2 verification

**Verdict: PASS**

- Repository branch: `feat/master-adapter-option-a-wave2`
- Base: `f48422a5293bd538853d6dabf06f846db58ac812` (v1.0.134)
- Pushed commit: `f8b65a99207fbb0240614adb6f94eb15bee55702` (v1.0.135)
- No PR or merge was created.

## Real input verification

The pinned `D:\CDN\a\masterdata_master_0003.cdb` SHA-256 was unchanged before and after verification.

`cbdde085fc62128fa3e12192463e33b26be936ce9125a7c93d7149131d3ef019`

| Check | Result |
| --- | --- |
| Cold rebuild | 15.166 s, 380 tables, schema v3 |
| Warm reuse | 0.140 s, reused without rebuild |
| Optional diagnostics | `optional_missing_tables=[]`, `optional_table_issues={}` |
| Baseline rebuild | 352 tables, 15.976 s including subprocess overhead |
| Cold timing delta | -0.810 s, single local runs |
| Ordered row digest parity | 352/352 equal, including 51/51 legacy tables |
| Special projections | `srt_action` 41, `srt_reward` 1, `gacha_data` 1504, `enemy_parameter` 25576 |
| Typed anchors | Four string/value anchor checks passed |
| Monster descriptions | Name fallback matched; 73 enemy IDs available and export relationship matched |
| Cache invalidation | Old 352-table v3 contract rejected; updater rebuilt to 380 in 15.910 s, provenance and metadata updated and current |

## Checks

- Focused unittest modules: 160 tests passed, 2 skipped. Updated one stale 352-table assertion to 380.
- Ruff on changed Python files: 26 findings versus 28 on the base, zero added findings. Sorted two import blocks.
- `py -3.12 -m compileall -q src tests` and `git diff --check` passed.
- Zero raw Japanese characters across 14 touched files. Escaped existing test literals while preserving their runtime values.
- Full `py -3.12 -m unittest discover -s tests` with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__` passed, 1029 tests, 27 skipped.
- Version and documentation synchronized to 1.0.135 after real-data and core checks.
