# Mimi PR 3 Events and Raids Verification

**Date:** 2026-12-24
**Source branch:** `feat/kyouka-v3-events-raids-p3`
**Source commit:** `0e2eb8ba10dac393cde8550d5138635904f0cc0e`
**Base:** `077e46b762623abe8d660102a7191e68d786c208` (`origin/main`)

## Scope and tests

Verified the Phase 3 schema contains 67 optional tables and 86 fields, with `schema_version = 3`. The cumulative schema has 256 tables and 361 configured fields; `EXPLICIT_FIELD_CONTEXTS` matches all 361. The four composite primary keys are `dear_chara`, `seven_common_mission_data`, `seven_contents_condition`, and `sre_boss_data`. The Phase 3 additions contain no Phase 4 minigame, drama, permanent exclusion, or quarantined table entries. `shiori_boss.wave_bgm_que_id_1` remains excluded.

Added `tests/test_pr3_events_and_raids.py` for schema/context parity and exclusions, composite keys, routing precedence, non-dialogue Events validation, and Global quality/header guards.

## Verification results

- Scoped Ruff on all six changed Python modules and the new test: passed, 0 errors.
- `py -3.12 -m pytest -q --tb=short --ignore=tests/archive`: **120 passed**.
- `git diff --check`: passed.
- Disposable live sync: **253** extractable tables processed, **3** relation-only tables, **186,875** entries extracted, **1,846** non-JP quarantined, **0** preserved optional tables, and **1,111** names materialized.
- Global import: **34,256** PK candidates, **30,937** imported PKs, **30,772** propagated siblings, **143** quality exclusions, **115** shared-key conflicts, and **54** technical skips (all JP_LEAK; 48 `hatsune_relay_data.sub_title`, 6 `music_content.detail`).
- Across 33 Phase 3 tables overlapping the Global DB, the import report had **9,940** imported field hits across 30 hit-bearing tables. Notable counts: `story_data.title` 154, `event_story_data.title` 25, `dear_story_data.title` 8, `hatsune_boss.quest_name` 528, `hatsune_quest.quest_name` 1,622, `hatsune_stationary_mission_data.description` 2,739, `shiori_quest.quest_name` 729, and `shiori_stationary_mission_data.description` 1,615.
- Staged export: **398** files, **16,853** entries, **0** codec skips, **0** duplicate identical/conflicting entries, and **0** duplicate files. No duplicate section headers were found. Key output counts: Events 2,145; StoryTitles 3,991; Raids 23; Units 8,797; Enemies 2,011; Profiles 445; GuildHouse_Shared 23; Z_Shared 43.
- Read-only input hashes were unchanged in the disposable run.

## Scope note

A follow-up pipeline run used to recover the per-table Global hit breakdown resolved the staged output path to the repository's ignored `out/xuat` directory, rather than the temporary directory. The earlier disposable run passed the same sync/export aggregate checks, but this follow-up did not meet the temp-only write constraint. The ignored output was left in place to preserve local files; its pre-run contents were not available for comparison. No tracked source files were written by that follow-up.

## Delivery

The feature branch was pushed to `ImaterialC/Leave-it-to-Mimi` at `0e2eb8ba10dac393cde8550d5138635904f0cc0e`. The branch was absent from the remote before this push and was created from the requested base. No merge was performed.
