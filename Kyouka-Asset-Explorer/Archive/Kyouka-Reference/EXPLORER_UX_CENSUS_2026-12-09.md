# Manifest and Master DB Census — Explorer UX

**Census date:** 2026-12-09  
**Scope:** read-only census of `D:\Kyouka-Asset-Explorer-Beta\manifests\10071800`, the local `master.db`, relevant source/config files, and local `D:\CDN` cache.  
**Content boundary:** This report is English-only. It contains filenames, identifiers, counts, prefixes, and schema names only; no dialogue or story text was extracted or reproduced.

## Source coverage and limits

The Explorer repository was on `main`, HEAD `8caaf9b7048661a4add0dcc241d6c02402c3cf4f`, with a clean worktree. No open pull requests were listed. Exact-head GitHub checks showed `Validate (windows-latest)` and `Validate (ubuntu-latest)` failed; `Sync Uncompressed Files to Google Drive` succeeded. This census did not modify the Explorer repository.

The cached manifest directory contains 50 files under version `10071800`. `D:\CDN\a` contains 37,938 files; `D:\CDN\m` contains two files, both under `m\usm\` and both `arcade_` names; `D:\CDN\v` is absent. The local `master.db` is 52,756,480 bytes. No `master_cdb_derived.db` was found in the Explorer checkout or the inspected `D:\CDN` tree. Therefore, manifest counts below describe the complete local manifest snapshot, while local CDN file counts describe only the cached subset.

## 1. `movie2manifest` (`m/`) prefixes

The manifest has **3,899 rows** and **28 distinct filename-prefix groups**. A prefix is the leading filename text through the underscore before the first numeric portion; names without a numeric suffix are listed as their complete basename. Counts are manifest rows.

| Prefix | Count | Example filename |
|---|---:|---|
| `arcade_` | 13 | `arcade_1001.usm` |
| `character_` | 684 | `character_100131_000002.usm` |
| `cutin_` | 375 | `cutin_100101.usm` |
| `event_` | 174 | `event_1000101.usm` |
| `new_character_` | 869 | `new_character_3007101.usm` |
| `p_skill_normal_` | 46 | `p_skill_normal_1801001_1.usm` |
| `p_skill_shadow_` | 40 | `p_skill_shadow_1801001_1.usm` |
| `story_` | 1,056 | `story_000044201.usm` |
| `story_extra_` | 1 | `story_extra_00001.usm` |
| `title_customize_` | 6 | `title_customize_1001.usm` |
| `view_gacha_` | 65 | `view_gacha_100001.usm` |
| `view_gacha_animation.usm` | 1 | `view_gacha_animation.usm` |
| `view_gacha_animation_sp.usm` | 1 | `view_gacha_animation_sp.usm` |
| `view_gacha_pickup_` | 146 | `view_gacha_pickup_300072.usm` |
| `view_gacha_platinum_` | 2 | `view_gacha_platinum_200001.usm` |
| `view_gacha_prize_` | 166 | `view_gacha_prize_300071.usm` |
| `view_gacha_sp_comeback_` | 38 | `view_gacha_sp_comeback_500067_s.usm` |
| `view_gacha_special_` | 142 | `view_gacha_special_1100001.usm` |
| `view_gacha_special_prize_` | 8 | `view_gacha_special_prize_500183.usm` |
| `view_gacha_tutorial_` | 1 | `view_gacha_tutorial_100001.usm` |
| `view_quest.usm` | 1 | `view_quest.usm` |
| `view_quest_customize_` | 3 | `view_quest_customize_0001.usm` |
| `view_story.usm` | 1 | `view_story.usm` |
| `view_story_chapter_` | 51 | `view_story_chapter_2000.usm` |
| `view_story_customize_` | 4 | `view_story_customize_0001.usm` |
| `vote_` | 2 | `vote_00101.usm` |
| `vote_result_` | 2 | `vote_result_00101.usm` |
| `wac_` | 1 | `wac_202200.usm` |

There is no standalone `op_` or plain `gacha_` movie prefix in this snapshot; gacha-related movie rows use the `view_gacha...` groups above.

### Kyouka movie filename examples

These are exact rows found in `movie2manifest`; IDs are shown without assigning meaning beyond their observed filename pattern.

- `1036`: `m/character_103631_000001.usm`, `m/character_103631_000002.usm`, `m/character_103661_000002.usm`, `m/cutin_103601.usm`.
- `1097`: `m/character_109731_000001.usm`, `m/character_109731_000002.usm`, `m/character_109761_000002.usm`, `m/cutin_109701.usm`.
- `1227`: `m/character_122731_000001.usm`, `m/character_122731_000002.usm`, `m/cutin_122701.usm`.
- `1206`: no `character_` or `cutin_` movie row containing `1206` was found. Other asset families do include `1206`-based IDs.

For the observed `1036` rows, the ID ending `31` appears on `character_..._000001/000002` variants and the ID ending `61` appears on a `character_..._000002` row. This is a filename observation, not semantic decoding of video content.

## 2. Character asset families and observed formats

The relevant source manifests are `unit2_assetmanifest`, `icon2_assetmanifest`, `spine2_assetmanifest`, `storydata2_assetmanifest`, `soundmanifest`, and `movie2manifest`. The matching family totals across the manifest paths are: 1,905 basenames beginning `unit_icon_unit_`; 1,219 beginning `icon_unit_`; 478 `spine_full_`; 2,194 `spine_sdnormal_`; 19,441 basenames beginning `storydata_`; 2,994 `vo_cmn_` paths; 16,190 `vo_adv_` paths; 522 `vo_btl_` paths; and 375 `cutin_` movie paths. The broad `icon_unit_` and `storydata_` counts include multiple subfamilies, not only character portraits/stories.

| Family | Observed filename format and examples |
|---|---|
| Unit art | `a/unit_icon_unit_<6-digit-unit-id>.unity3d`; Kyouka examples `unit_icon_unit_103611.unity3d`, `unit_icon_unit_103631.unity3d`, `unit_icon_unit_103661.unity3d`. |
| Icon plate | `a/icon_unit_plate_<6-digit-unit-id>.unity3d`; examples `icon_unit_plate_103611.unity3d`, `icon_unit_plate_103631.unity3d`, `icon_unit_plate_103661.unity3d`. Many other `icon_` stems exist, so `icon_` alone is not one fixed ID family. |
| Spine | Observed families include `a/spine_full_<6-digit-id>.unity3d`, `a/spine_sdnormal_<6-digit-id>.unity3d`, and `a/spine_sdshadow_<6-digit-id>.unity3d`. Examples: `spine_full_103611.unity3d`, `spine_sdnormal_103631.unity3d`, `spine_sdnormal_103661.unity3d`. |
| Story data | General form `a/storydata_<7-digit-id>.unity3d`; exactly 9,541 such rows. Kyouka 1036 Bond Story examples span `storydata_1036001.unity3d` through `storydata_1036012.unity3d` (12 files). Other observed 7-digit Kyouka IDs include `storydata_1097001.unity3d` and `storydata_1227001.unity3d`. |
| Stills / CGs | The observed manifest form is `a/storydata_still_<9-digit-id>.unity3d` (2,904 total); e.g. `storydata_still_103600701.unity3d`. The six-digit `still_<id>` form is **not present** in the manifest paths or the local `D:\CDN\a` filenames inspected. Nine-digit Kyouka still IDs include `103600701`, `103600702`, `103600801`, `103601101`, `103601102`, and `103601103`. Corresponding observed Spine still paths use `storydata_spine_still_<9-digit-id>.unity3d`. |
| Common voice | `v/vo_cmn_<4- or 6-digit-id>.acb` and matching `.awb`; e.g. `vo_cmn_1036.acb`, `vo_cmn_103601.awb`, `vo_cmn_103631.acb`, `vo_cmn_103661.awb`. |
| ADV voice | `v/t/vo_adv_<7-digit-story-id>.acb` and `.awb`; e.g. `vo_adv_1036001.acb`, `vo_adv_1036001.awb`, `vo_adv_1097001.acb`, `vo_adv_1227001.acb`. |
| Battle voice | `v/vo_btl_<6-digit-id>.acb`; observed Kyouka examples include `vo_btl_103601.acb`, `vo_btl_103661.acb`, and `vo_btl_109761.acb`. |
| Cut-in movie | `m/cutin_<6-digit-id>.usm`; examples `cutin_103601.usm`, `cutin_109701.usm`, and `cutin_122701.usm`. |

The six-star suffix check is positive: for base `1036`, the observed six-digit variant IDs are `103611`, `103631`, and `103661`, and each of `unit_icon_unit_`, `icon_unit_plate_`, `spine_sdnormal_`, and `spine_sdshadow_` has a corresponding `103661` file. Thus the observed six-star form is `<base4>61` (for example, `1036` + `61` = `103661`); it is not `<base4>6` alone. For `1097`, the same family contains `109761`. This conclusion is limited to the filenames observed in this manifest snapshot.

For base `1206`, observed family rows include `unit_icon_unit_120611.unity3d`, `unit_icon_unit_120631.unity3d`, and `spine_full_120611.unity3d` / `spine_full_120612.unity3d`; no `120661` six-star row was found in the inspected unit/icon/spine families.

## 3. Event assets and Master DB schema

### CDN prefix and slug patterns

- No manifest path begins `a/hatsune` or `a/shiori` directly. Exact observed names are under `a/event_...`: `a/event_hatsuneeffect.unity3d` and `a/event_hatsunetoplabelcolordata.unity3d` (2 rows), plus `a/event_shiori_teaser_<5-digit-id>.unity3d` (83 rows; examples `event_shiori_teaser_20001.unity3d` and `event_shiori_teaser_20002.unity3d`).
- The full `a/event_` group contains 2,155 paths in `event2_assetmanifest`, organized as a mixture of three-letter leading tokens and descriptive slugs. Examples: `event_abd.unity3d`, `event_acn_banner_logo.unity3d`, `event_adv_...`, `event_shiori_teaser_20001.unity3d`. The leading-token scan found 90 distinct groups; the three-letter scan includes ordinary filename stems as well as likely codenames, so those tokens should not all be treated as verified event identities.
- `a/storydata_5<6 digits>.unity3d`: 4,476 rows. The leading four-digit groups range from `5001` to `5222`; 109 distinct four-digit groups occur. Examples: `storydata_5001000.unity3d`, `storydata_5001001.unity3d`, `storydata_5222000.unity3d`.
- A bare `a/still_5...` path is absent. The related present family is `a/storydata_still_5<8 digits>.unity3d`: 759 rows; examples `storydata_still_500000001.unity3d`, `storydata_still_500100401.unity3d`, `storydata_still_500100401.unity3d`.
- Movie paths are under `m/`, with the complete 28-prefix distribution in section 1. Story/event-like rows use `m/story_<id>.usm` (1,056 rows); event character-like movie rows also use the generic `m/event_<id>.usm` (174 rows). The cached `D:\CDN\m` subset currently has only two `arcade_` files, so it does not cover these manifest groups.

### DB availability, tables, and columns

Only `D:\Kyouka-Asset-Explorer-Beta\master.db` was found among the checked target DB names. No `master_cdb_derived.db` was present; derived DB schemas therefore cannot be asserted for this census. The following schemas and row totals were read from `master.db` in read-only mode. Columns are listed as `column_name (SQLite type)`; no row text values were selected for display.

| Table | Rows | Columns |
|---|---:|---|
| `hatsune_schedule` | 177 | `series_event_id (INTEGER)`, `sheet_id (TEXT)`, `start_time (TEXT)`, `backgroud_pos_y (INTEGER)`, `count_start_time (TEXT)`, `que_id (TEXT)`, `banner_unit_id (INTEGER)`, `event_id (INTEGER)`, `teaser_time (TEXT)`, `backgroud_size_y (INTEGER)`, `background (INTEGER)`, `backgroud_pos_x (INTEGER)`, `teaser_dialog_type (INTEGER)`, `backgroud_size_x (INTEGER)`, `original_event_id (INTEGER)`, `end_time (TEXT)`, `close_time (TEXT)`. |
| `shiori_event_list` | 83 | `condition_shiori_quest_id (INTEGER)`, `banner_y (INTEGER)`, `help_index (TEXT)`, `gojuon_order (INTEGER)`, `condition_story_id (INTEGER)`, `original_event_id (INTEGER)`, `event_id (INTEGER)`, `condition_chara_id (INTEGER)`, `condition_main_quest_id (INTEGER)`, `original_start_time (TEXT)`, `start_time (TEXT)`, `end_time (TEXT)`, `series_event_id (INTEGER)`. |
| `event_story_detail` | 712 | `reward_id_1 (INTEGER)`, `lock_all_text (INTEGER)`, `story_group_id (INTEGER)`, `unlock_quest_id (INTEGER)`, `love_level (INTEGER)`, `start_time (TEXT)`, `visible_type (INTEGER)`, `reward_type_2 (INTEGER)`, `reward_value_3 (INTEGER)`, `can_bookmark (INTEGER)`, `story_quest_id (INTEGER)`, `reward_value_1 (INTEGER)`, `reward_type_1 (INTEGER)`, `requirement_id (INTEGER)`, `pre_story_id (INTEGER)`, `end_time (TEXT)`, `reward_value_2 (INTEGER)`, `reward_id_3 (INTEGER)`, `sub_title (TEXT)`, `story_end (INTEGER)`, `pre_story_id_2 (INTEGER)`, `title (TEXT)`, `reward_type_3 (INTEGER)`, `story_id (INTEGER)`, `reward_id_2 (INTEGER)`. |
| `seven_story_data` | 355 | `reward_type_3 (INTEGER)`, `can_bookmark (INTEGER)`, `contents_type (INTEGER)`, `reward_type_2 (INTEGER)`, `reward_value_3 (INTEGER)`, `story_index (INTEGER)`, `reward_type_1 (INTEGER)`, `sub_title (TEXT)`, `event_id (INTEGER)`, `story_id (INTEGER)`, `reward_id_1 (INTEGER)`, `reward_id_3 (INTEGER)`, `reward_value_1 (INTEGER)`, `reward_id_2 (INTEGER)`, `lock_all_text (INTEGER)`, `reward_value_2 (INTEGER)`, `skip_type (INTEGER)`, `direction_type (INTEGER)`, `title (TEXT)`, `story_type (INTEGER)`. |
| `story_detail` | 3,051 | `start_time (TEXT)`, `read_process_flag (INTEGER)`, `unlock_quest_id (INTEGER)`, `reward_value_3 (INTEGER)`, `requirement_id (INTEGER)`, `story_group_id (INTEGER)`, `love_level (INTEGER)`, `end_time (TEXT)`, `reward_type_1 (INTEGER)`, `story_end (INTEGER)`, `force_unlock_time_2 (TEXT)`, `reward_type_2 (INTEGER)`, `title (TEXT)`, `pre_story_id_2 (INTEGER)`, `reward_value_2 (INTEGER)`, `can_bookmark (INTEGER)`, `story_quest_id (INTEGER)`, `reward_id_1 (INTEGER)`, `visible_type (INTEGER)`, `force_unlock_time (TEXT)`, `reward_value_1 (INTEGER)`, `story_id (INTEGER)`, `lock_all_text (INTEGER)`, `sub_title (TEXT)`, `reward_id_3 (INTEGER)`, `reward_id_2 (INTEGER)`, `reward_type_3 (INTEGER)`, `pre_story_id (INTEGER)`, `skip_type (INTEGER)`. |
| `still` | 2,905 | `my_page_flag (INTEGER)`, `unit_id_3 (INTEGER)`, `facial_id (INTEGER)`, `story_group_id (INTEGER)`, `unit_id_1 (INTEGER)`, `scroll_direction (INTEGER)`, `vertical_still_flg (INTEGER)`, `unit_id_6 (INTEGER)`, `position_y (INTEGER)`, `still_group_id (INTEGER)`, `unit_id_10 (INTEGER)`, `unit_id_4 (INTEGER)`, `unit_id_2 (INTEGER)`, `story_id (INTEGER)`, `unit_id_9 (INTEGER)`, `unit_id_8 (INTEGER)`, `unit_id_7 (INTEGER)`, `album_ignore (INTEGER)`, `unit_id_5 (INTEGER)`, `still_id (INTEGER)`. |

A scan of all SQLite `TEXT`/character columns in `master.db` for exact values equal to the observed three-letter tokens in `a/event_...` filenames returned zero matching columns. No DB column name was itself one of those tokens. Thus the three-letter filename tokens are evidenced in CDN manifest paths, not as standalone values in the inspected DB columns. This exact-token check does not claim that arbitrary substrings never occur inside unrelated DB text.

## 4. Alias collisions and caps

Current packaged aliases are in `config/aliases.json`; alias resolution constants are in `src/alias_catalog.py`, and the filter limit is in `src/preset_store.py`.

- `hatsune` is shared by a character alias and the `event` feature alias.
- `shiori` is shared by a character alias and the `side_story` feature alias.
- `ub` is listed as a `skill` feature alias and has no second exact ASCII alias owner in the packaged catalog; it is a unique feature synonym, not a catalog collision.
- `MAX_RESOLVED_UNIT_IDS = 12`.
- `MAX_FILTER_LENGTH = 512` characters.

The packaged JSON also contains localized character-name keys; they are intentionally omitted here to keep this report English-only.

## Method

The census parsed manifest first-column paths only, counted exact path/name matches, and used SQLite `mode=ro` with schema metadata (`sqlite_master`, `PRAGMA table_info`) and row counts. The event-token scan compared exact candidate token values against text columns and emitted only matched table/column identifiers, not values. No Explorer source, manifest, DB, or CDN file was written or altered.

