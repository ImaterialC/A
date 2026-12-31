# Sprint 1 Report — Issue #96 Source-Mapping Expansion (1.0.90) + Reference Branch Cleanup

**Date:** 2026-12-05  
**Executor:** Antigravity  
**Lead Developer:** Gemini Neon  
**Beta Base:** `origin/main` at `777006e` (`Merge pull request #134 from ImaterialC/docs/reorganize-ai-context-research-archives-1.0.88`, `1.0.89`)

---

## 1. `Kyouka-Reference` Stale Branch Cleanup

In `D:\Kyouka-Reference`, `git pull origin main` fast-forwarded to `ceb660c` (`Merge PR #9: Reorganize Kyouka Reference`). All 8 target branches were verified with `git merge-base --is-ancestor origin/<branch> origin/main` before deletion and deleted from `origin`:

- `audit/coneshell-v3-qwen2-code-audit` — deleted
- `docs/kyouka-cdn-mining-mission` — deleted
- `plan/kyouka-v1.6` — deleted
- `plan/kyouka-v1.7` — deleted
- `plan/kyouka-v2-v1.4-execution-lock` — deleted
- `plan/kyouka-v2-v1.5-clean-execution` — deleted
- `plan/v1.3-hardened-execution` — deleted
- `research/coneshell-v3-hardened-reader` — deleted

Remaining remote branches after `git fetch --prune origin`:
- `origin/HEAD -> origin/main`
- `origin/main`
- `origin/review/coneshell-v3-phase-b-gpt6-r1` (retained)
- `origin/docs/reference-reorganization-20261205` (untouched)

---

## 2. `Kyouka-Asset-Explorer-Beta` Branch, Commit, and Diff Stat

- **Branch:** `feat/source-map-story-movie-handlers-1.0.90` (pushed to `origin`; NOT merged)
- **Pushed Commit SHA:** `34ce3524f17521c56c3b8a6ada4fdc2bf9628038`
- **Version Triad:** `1.0.89` -> `1.0.90` (`src/__init__.py`, `README.md`, `LEDGER.md`)

```text
 IMPLEMENTATION_STATUS.md              |   6 +-
 LEDGER.md                             |   2 +-
 README.md                             |   2 +-
 src/__init__.py                       |   2 +-
 src/metadata_asset_links.py           | 200 ++++++++++++++++++++++++++++++
 tests/test_metadata_asset_links.py    | 218 +++++++++++++++++++++++++++++++++
 tests/test_story_sample_acceptance.py | 222 ++++++++++++++++++++++++++++++++++
 7 files changed, 646 insertions(+), 6 deletions(-)
```

### Summary of Code & Test Changes
- `src/metadata_asset_links.py`:
  - Added `movie` handler emitting:
    - `storydata_movie_<movie_id>` (`movie_subtitle_filename`) strictly scoped to `storydata2_assetmanifest` (`asset_bundle`)
    - `<movie_id>` (`supporting_movie_filename`) strictly scoped to `movie2manifest` (`movie`, explicitly labelled supporting video, not text/subtitle source)
    - `storydata_<story_id>` (`story_id`) strictly scoped to `storydata2_assetmanifest` when `story_id` is positive
  - Added explicit-Story-column handlers (`_EXPLICIT_STORY_TABLE_COLUMNS`):
    - `event_top_adv` (`story_id`) -> `storydata_<story_id>` scoped to `storydata2_assetmanifest`
    - `empress_sfc_special_adv` (`princess_select_story_id`) -> `storydata_<princess_select_story_id>` scoped to `storydata2_assetmanifest` (never dropped in favor of generic `id`)
    - `tower_schedule` (`opening_story_id`) -> `storydata_<opening_story_id>` scoped to `storydata2_assetmanifest`
  - Added `_build_visual_and_story_plan` for `space_top_data` (`story_id`) and `still` (`story_id`), emitting `storydata_<story_id>` scoped strictly to `storydata2_assetmanifest` alongside visual/still lookups (`still_id`, `unit_id`, `unit_id_1`, `bg_id`, `prefab_id`).
  - Preserved all existing `unit_comments`, `room_unit_comments`, `skill_data.icon_type`, `unit_enemy_data`, and `story_detail` behavior.
- `tests/test_metadata_asset_links.py`: Added deterministic unit tests covering `movie` (with and without `story_id`, plus manifest isolation via `Dataminer.find_cdn_asset_queries`), the 5 non-`story`-named tables, and preservation of visual/still queries on `still` and `space_top_data`.
- `tests/test_story_sample_acceptance.py`: Added external-sample acceptance tests via `_resolve_story_sample_path()` for `movie_210800901.unity3d` (`ParserLab` `text_decode_extraction=passed`, `japanese_text_field_count=28`, `AssetInventory` indexing of `Elements.SubtitleData`) and the 9 additional Story prefix samples (`0000011`, `2103004`, `3006001`, `4007003`, `5004408`, `6052110`, `7025000`, `9100312`, `9500017`, verifying `story_parse_failures=0` and preserved `UNKNOWN_112` / `UNKNOWN_122` counts).
- `IMPLEMENTATION_STATUS.md`: Updated Story/subtitle and DB → CDN candidate discovery rows concisely.

---

## 3. Dual Local Validation Results

### Mode A (Public CI Simulation — empty `KYOUKA_STORY_SAMPLE_DIR`)
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit 0**
- `python -m unittest discover -s tests -v` -> **Ran 504 tests in 49.302s — OK (skipped=18)** (0 failures, 0 errors; external-fixture tests skipped cleanly)

### Mode B (Real Samples — `KYOUKA_STORY_SAMPLE_DIR=D:\Kyouka-Reference\sample`)
- `python -m unittest tests.test_story_sample_acceptance tests.test_metadata_asset_links -v` -> **Ran 42 tests in 1.868s — OK (0 skipped)** (0 failures, 0 errors)
- All 13 `.unity3d` sample SHA-256 digests verified unchanged after execution:
  - `0000011.unity3d`: `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`
  - `1001012.unity3d`: `c7b14c38892f811398e4a249661cff827322ff499db819c67a2c55adc031dd3a`
  - `1209003.unity3d`: `fe121177c8bda3f92df9fdec6e07d9c06a325b556c907ee257c65742805589ef`
  - `1236001.unity3d`: `25904609e52a037e1306dc36154223b9466950827c4f9cbaa1853b19fe1ae05c`
  - `2103004.unity3d`: `6d36d20acd950a16ef31ed980b78553c079ac8408873db3b1e78d3e2cf5f992a`
  - `3006001.unity3d`: `5e7c0dd2b3184ca53ffde2505cc5ea265bb28a82975986eea6d7f2ed4d9c28a5`
  - `4007003.unity3d`: `2dbaf7009c82e07826e6a98d55fa6bdae9ece3b06ed4c6655c618c5b1a093157`
  - `5004408.unity3d`: `7bd65c0984b5984ccfd43ca5ddc80b8c199683488dd6f175a33c73ea1ffd19bd`
  - `6052110.unity3d`: `03aa480e9cc3dee83008b44aac918dcff241717429b04395cacb3164c8c95a8c`
  - `7025000.unity3d`: `4dfb64054ae3599d903d79b3c1237e40c0306deee8a707cc47729443b7e15aa3`
  - `9100312.unity3d`: `0c3db69b204e22ee00f05076f5c59eb57a45fd49131f5fa8b7f830e92d450316`
  - `9500017.unity3d`: `095d91f1d623d83c31cadfcd34a3b6c46b69fa25188d5cf6132dc9dc7fc72aa1`
  - `movie_210800901.unity3d`: `5a9c8dfb6540f84286dcbbb233dff592224b0c638f7c1ee2aba73b5876845b06`
