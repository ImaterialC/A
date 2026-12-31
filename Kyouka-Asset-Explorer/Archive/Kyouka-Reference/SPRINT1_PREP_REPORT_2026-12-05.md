# Sprint 1 Prep Report — Unknown Story Commands, `SubtitleData` Schema & 9-Prefix DB Cross-Check

- **Date:** 2026-12-05
- **Lead Developer:** Gemini Neon
- **Mode:** Strictly read-only local inspection (zero edits to `D:\Kyouka-Asset-Explorer-Beta` or existing `D:\Kyouka-Reference` files; temporary script deleted; all SHA-256 digests verified unchanged afterward)
- **Master DB Inspected (read-only `?mode=ro&immutable=1`):** `d:\Kyouka-Asset-Explorer-Beta\master.db` (`52,756,480` bytes, SHA-256 `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e`, identical to `PriconneMasterDatabase_10071800.db`)

---

## 1. `UNKNOWN_112` & `UNKNOWN_122` (`9100312.unity3d` & `9500017.unity3d`)

### `UNKNOWN_112` (`9100312.unity3d` — 3 occurrences total; 0 in `9500017.unity3d`)

- **Shape:** 2 arguments — `[<character_prefab_id>, <signed_integer_offset>]`
- **All 3 occurrences (with ±2 context):**
  - `#109` `UNKNOWN_112`: `["139612", "-385"]`
    - Context: `#107 CHARA_FULL ["139712", "R", "3"]`, `#108 CHARA_FULL ["139512", "C", "3"]`, **`#109 UNKNOWN_112 ["139612", "-385"]`**, `#110 UNKNOWN_112 ["139512", "-10"]`, `#111 UNKNOWN_112 ["139712", "400"]`
  - `#110` `UNKNOWN_112`: `["139512", "-10"]`
    - Context: `#108 CHARA_FULL ["139512", "C", "3"]`, `#109 UNKNOWN_112 ["139612", "-385"]`, **`#110 UNKNOWN_112 ["139512", "-10"]`**, `#111 UNKNOWN_112 ["139712", "400"]`, `#112 FADEIN_ALL ["30"]`
  - `#111` `UNKNOWN_112`: `["139712", "400"]`
    - Context: `#109 UNKNOWN_112 ["139612", "-385"]`, `#110 UNKNOWN_112 ["139512", "-10"]`, **`#111 UNKNOWN_112 ["139712", "400"]`**, `#112 FADEIN_ALL ["30"]`, `#113 WINDOW_VISIBLE ["true"]`

### `UNKNOWN_122` (`9100312.unity3d` — 23 occurrences; `9500017.unity3d` — 11 occurrences)

- **Shape:** Every occurrence across both files (`23/23` in `9100312`, `11/11` in `9500017`) has 2 arguments: `["false", "false"]`.
- **Sample occurrences (first 10 per file, ±2 context):**
  - **`9100312.unity3d` (indices 8, 24, 41, 56, 69, 87, 114, 130, 148, 166):**
    - `#8`: `#6 WINDOW_VISIBLE ["true"]` → `#7 BGM ["bgm_M477", "0", "0", "1", "0"]` → **`#8 UNKNOWN_122 ["false", "false"]`** → `#9 FOCUS ["192613"]` → `#10 BUSTUP ["192613", "0"]`
    - `#24`: `#22 PRINT ["ミロク", "\n何やら懐かしくすらありますね。"]` → `#23 TOUCH []` → **`#24 UNKNOWN_122 ["false", "false"]`** → `#25 FOCUS ["192613"]` → `#26 BUSTUP ["192613", "0"]`
    - `#41`: `#39 PRINT ["ミロク", "我が幻境竜后と共に。"]` → `#40 TOUCH []` → **`#41 UNKNOWN_122 ["false", "false"]`** → `#42 FOCUS ["137611"]` → `#43 BUSTUP ["137611", "1"]`
    - `#56`: `#54 FADEIN_ALL ["30"]` → `#55 WINDOW_VISIBLE ["true"]` → **`#56 UNKNOWN_122 ["false", "false"]`** → `#57 FOCUS ["139811"]` → `#58 BUSTUP ["139811", "0"]`
    - `#69`: `#67 PRINT ["シェフィ", "\nそいつは──"]` → `#68 TOUCH []` → **`#69 UNKNOWN_122 ["false", "false"]`** → `#70 FOCUS ["139512"]` → `#71 BUSTUP ["139512", "0"]`
    - `#87`: `#85 FADEIN ["192613", "30"]` → `#86 WINDOW_VISIBLE ["true"]` → **`#87 UNKNOWN_122 ["false", "false"]`** → `#88 FOCUS ["192613"]` → `#89 BUSTUP ["192613", "0"]`
    - `#114`: `#112 FADEIN_ALL ["30"]` → `#113 WINDOW_VISIBLE ["true"]` → **`#114 UNKNOWN_122 ["false", "false"]`** → `#115 FOCUS ["139612"]` → `#116 BUSTUP ["139612", "0"]`
    - `#130`: `#128 WINDOW_VISIBLE ["true"]` → `#129 FOCUS ["139612:139712:139512"]` → **`#130 UNKNOWN_122 ["false", "false"]`** → `#131 BUSTUP ["0", "0"]` → `#132 VO ["vo_adv_9100312_007"]`
    - `#148`: `#146 FADEIN ["192613", "30"]` → `#147 WINDOW_VISIBLE ["true"]` → **`#148 UNKNOWN_122 ["false", "false"]`** → `#149 FOCUS ["192613"]` → `#150 BUSTUP ["192613", "0"]`
    - `#166`: `#164 FADEIN_ALL ["30"]` → `#165 WINDOW_VISIBLE ["true"]` → **`#166 UNKNOWN_122 ["false", "false"]`** → `#167 FOCUS ["139712"]` → `#168 BUSTUP ["139712", "0"]`
  - **`9500017.unity3d` (indices 15, 32, 54, 71, 88, 105, 126, 137, 155, 176):**
    - `#15`: `#13 WINDOW_VISIBLE ["true"]` → `#14 BGM ["bgm_MC358D_Ver3", "0", "0", "1", "0.3"]` → **`#15 UNKNOWN_122 ["false", "false"]`** → `#16 FOCUS ["101241"]` → `#17 BUSTUP ["101241", "0"]`
    - `#32`: `#30 PRINT ["ハツネ", "そういうことだよねっ！？"]` → `#31 TOUCH []` → **`#32 UNKNOWN_122 ["false", "false"]`** → `#33 FOCUS ["101241"]` → `#34 BUSTUP ["101241", "0"]`
    - `#54`: `#52 PRINT ["ハツネ", "えへへ……♪"]` → `#53 TOUCH []` → **`#54 UNKNOWN_122 ["false", "false"]`** → `#55 FOCUS ["101241"]` → `#56 BUSTUP ["101241", "0"]`
    - `#71`: `#69 PRINT ["ハツネ", "想いを伝えようとしたんだ。"]` → `#70 TOUCH []` → **`#71 UNKNOWN_122 ["false", "false"]`** → `#72 FOCUS ["101241"]` → `#73 BUSTUP ["101241", "0"]`
    - `#88`: `#86 PRINT ["ハツネ", "今度はキミにまっすぐ届けたいから。"]` → `#87 TOUCH []` → **`#88 UNKNOWN_122 ["false", "false"]`** → `#89 FOCUS ["192613"]` / `["101241"]` (`#89` is `FOCUS ["101241"]`, `#90 BUSTUP ["101241", "0"]`)
    - `#105`: `#103 PRINT ["ハツネ", "手を繋いでくれた。"]` → `#104 TOUCH []` → **`#105 UNKNOWN_122 ["false", "false"]`** → `#106 FOCUS ["101241"]` → `#107 BUSTUP ["101241", "0"]`
    - `#126`: `#124 PRINT ["ハツネ", "{0}くんのことが──"]` → `#125 TOUCH []` → **`#126 UNKNOWN_122 ["false", "false"]`** → `#127 FOCUS ["101241"]` → `#128 BUSTUP ["101241", "0"]`
    - `#137`: `#135 PRINT ["ハツネ", "\n大好きだよっ！"]` → `#136 TOUCH []` → **`#137 UNKNOWN_122 ["false", "false"]`** → `#138 FOCUS ["101241"]` → `#139 BUSTUP ["101241", "0"]`
    - `#155`: `#153 PRINT ["ハツネ", "ありがとうなのだ☆"]` → `#154 TOUCH []` → **`#155 UNKNOWN_122 ["false", "false"]`** → `#156 FOCUS ["101241"]` → `#157 BUSTUP ["101241", "0"]`
    - `#176`: `#174 PRINT ["ハツネ", "何だって怖くないもん！"]` → `#175 TOUCH []` → **`#176 UNKNOWN_122 ["false", "false"]`** → `#177 FOCUS ["101241"]` → `#178 BUSTUP ["101241", "0"]`

- **Verdict:** Both `UNKNOWN_112` (character placement/horizontal offset alongside `CHARA_FULL`) and `UNKNOWN_122` (boolean flags before `FOCUS`/`BUSTUP` dialogue beats) are **purely control/layout commands** — zero occurrences in either file contain Japanese text or player-visible dialogue (`japanese_in_112_all = []`, `japanese_in_122_all = []`).

---

## 2. Exact `SubtitleData` Schema & `AssetInventory` Indexing (`movie_210800901.unity3d`)

- **Object:** `MonoBehaviour`, `path_id=-9040084210325914241`, `m_Name="movie_210800901"`, container `"assets/_elementsresources/resources/storydata/subtitle/movie_210800901.asset"`, `MonoScript = ("SubtitleData", "Elements", "Assembly-CSharp")`.
- **Top-level TypeTree keys & Python types:**
  - `m_GameObject`: `dict`
  - `m_Enabled`: `int`
  - `m_Script`: `dict`
  - `m_Name`: `str` (`"movie_210800901"`)
  - `recordList`: `list` (**31** total entries)
- **`recordList[0..2]` item schema (`startTime: float`, `endTime: float`, `text: str`):**
  - `[0]`: `startTime=2.700000047683716`, `endTime=4.800000190734863`, `text="動くな！　指名手配犯たち！"`
  - `[1]`: `startTime=5.199999809265137`, `endTime=6.800000190734863`, `text="大人しくしろ！"`
  - `[2]`: `startTime=7.400000095367432`, `endTime=11.0`, `text="んー、大人しくしてるんですけどねー"`
- **`AssetBundle.inspect_bundle_details()` + `AssetInventory` verification:**
  - **Yes — Kyouka indexes it cleanly today.**
  - `BundleContentSummary`: `story_assets=0`, `text_assets=1`, `spine_assets=0`, `image_assets=0`, `unparsed_script_objects=0`, `parsed_script_objects=1`.
  - `AssetInventory.index_bundle()` indexed all 3 objects (`AssetBundle`, `MonoBehaviour`, `MonoScript`); `has_current_text_scan()` returned `True`; `search_objects("movie_210800901")` returned the `MonoBehaviour` row with `script_name="SubtitleData"`, `script_namespace="Elements"`, `script_assembly="Assembly-CSharp"`, `japanese_text_count=28` (the 3 remaining entries in `recordList` are punctuation-only: `[4]="……"`, `[6]="！……"`, `[9]="！！"`), and `search_japanese_text("動くな")` returned `recordList[0].text`.

---

## 3. 10-Row DB Cross-Check (`master.db` vs Decoded Story / `metadata_asset_links.py`)

| ID | Prefix | DB Table & Row Found | DB `title` / `sub_title` | Decoded `TITLE` / `SITUATION` | Mapped in `src/metadata_asset_links.py`? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0000011` | `0` | **None** for prologue (`nyx_story_data.story_id=11` is unrelated, `adv_id=5038600`) | *(none)* | `" "` / `None` *(dialogue: 覇瞳皇帝)* | **No** (absent from `story_detail`; no prefix-0 handler) |
| `2103004` | `2` | `story_detail` (`story_id=2103004`, `story_group_id=2103`, `requirement_id=0`) | `第2部 第3章 第4話` / `ソルの塔での探し物` | `2部 第3章 第4話` / `ソルの塔での探し物` | **Partial** (`"story" in table` generic fallback -> `story_id` in `storydata2_assetmanifest` only; no prefix-2 enrichment) |
| `3006001` | `3` | `story_detail` (`story_id=3006001`, `story_group_id=3006`, `requirement_id=3`) | `ラビリンス 第1話` / `屋台では別の顔` | `ラビリンス 第1話` / `屋台では別の顔` | **Partial** (`"story" in table` generic fallback -> `story_id` in `storydata2_assetmanifest` only; guild `requirement_id=3` ignored) |
| `4007003` | `4` | `story_detail` (`story_id=4007003`, `story_group_id=4007`, `requirement_id=110`); also `space_top_data.story_id`, `still.story_id` | `第3話` / `巨影復活` | `巨影復活` / `巨影復活` | **Partial** (`story_detail` -> generic `story_id` only; `space_top_data`/`still` fall into untyped generic ID search) |
| `5004408` | `5` | `event_top_adv` (`story_id=5004408`, `event_id=10004/10020/20004`, `character_id=107801`) — absent from `story_detail` | *(none)* | `" "` / `エンジョイサマー！` | **No** (`"story"` not in `event_top_adv`; falls into untyped generic `story_id` search across all 3 manifest kinds) |
| `6052110` | `6` | `dear_story_detail` (`story_id=6052110`, `story_group_id=6052`, `chara_index=1`) | `モニカとの信頼度エピソード` / `提督への道も\n一歩から` | `提督への道も一歩から` / `提督への道も一歩から` | **Partial** (`"story" in table` generic fallback -> `story_id` in `storydata2_assetmanifest` only) |
| `7025000` | `7` | `tower_story_detail` (`story_id=7025000`, `story_group_id=7025`, `requirement_id=108`); also `tower_schedule.opening_story_id` | `ルナの塔 第25章 オープニング` / `竜と獣、集う` | `竜と獣、集う` / `竜と獣、集う` | **Partial** (`tower_story_detail` -> generic `story_id` in `storydata2_assetmanifest`; `tower_schedule` picks `tower_schedule_id=1047`) |
| `9100312` | `91` | `story_detail` (`story_id=9100312`, `story_group_id=9100`, `pre_story_id=2217009`) | `エンド・ヴィジョン　-幻竜争覇戦-` / `vs ミロク` | `" "` / `None` | **Partial** (`"story" in table` generic fallback -> `story_id` in `storydata2_assetmanifest` only) |
| `9500017` | `95` | `story_psa_param` (`story_id=9500017`, `chara_id=101201`) & `empress_sfc_special_adv` (`princess_select_story_id=9500017`) | *(none)* | `" "` / `None` | **Partial / No** (`story_psa_param` -> generic `story_id` only; `empress_sfc_special_adv` picks `id=12`, missing `9500017`) |
| `210800901` | `movie_` | `movie` (`movie_id=210800901`, `story_id=2108009`, `story_group_id=2108`); `story_detail` (`2108009`) | `movie`: *(none)*; `story_detail(2108009)`: `第2部 第8章 第9話` / `再来する者達` | *(N/A — `SubtitleData`, 31 `recordList` items / 28 JP)* | **No** (`movie` has no handler; generic fallback searches `210800901` across all 3 manifest kinds without `storydata2_assetmanifest` movie-subtitle scoping) |

---

## 4. Verification Confirmation

- Temporary inspection script deleted (`sprint1_prep_inspect.py` removed).
- Re-computed SHA-256 digests of `9100312.unity3d`, `9500017.unity3d`, `movie_210800901.unity3d`, and `master.db` after inspection: **all identical (`ALL_VERIFIED_UNCHANGED`)**.
- Both `Kyouka-Asset-Explorer-Beta` (`fix/external-story-fixtures-and-hygiene-1.0.88`, clean working tree) and `Kyouka-Reference` (`main`, zero tracked files modified) remain untouched beyond this report file.
