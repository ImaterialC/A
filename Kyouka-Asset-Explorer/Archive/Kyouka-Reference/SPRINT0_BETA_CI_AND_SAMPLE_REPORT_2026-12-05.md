# Sprint 0 Report — Beta CI Stabilization & 18-File `Kyouka-Reference/sample/` Census

- **Date:** 2026-12-05
- **Lead Developer:** Gemini Neon
- **Beta Repo (`D:\Kyouka-Asset-Explorer-Beta`):** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **Reference Repo (`D:\Kyouka-Reference`):** `ImaterialC/Kyouka-Reference` at `23ea2c7e122612ae209e5f073fdcb0e1ae53ff9a` (read-only sample inspection; zero existing files modified)

---

## 1. Part 1 — Beta Stabilization Branch & Diff Summary

- **Base `main` HEAD:** `56101add3ab14160583039ea862a75ea01b7823c` (`1.0.87`)
- **Pushed Branch:** `fix/external-story-fixtures-and-hygiene-1.0.88`
- **Pushed Commit SHA:** `5054c76472696212e779b8193607171294743e6e` (pushed to `origin/fix/external-story-fixtures-and-hygiene-1.0.88`, **not merged**)
- **Application Version Bump:** `1.0.87` → `1.0.88` in `src/__init__.py`, `README.md`, and `LEDGER.md`; `tests/test_cdb_acquisition.py` now asserts `report["application_version"] == __version__`.

### `git diff --stat main..HEAD`

```text
 .gitignore                                         |  10 +++
 LEDGER.md                                          |   2 +-
 README.md                                          |   2 +-
 .../File Splitter and Joiner Installer.exe         | Bin 813088 -> 0 bytes
 src.zip                                            | Bin 713133 -> 0 bytes
 src/__init__.py                                    |   2 +-
 tests/test_cdb_acquisition.py                      |   3 +-
 tests/test_story_sample_acceptance.py              |  77 ++++++++++++++++++---
 8 files changed, 84 insertions(+), 12 deletions(-)
```

### Key Changes Included

1. **`tests/test_story_sample_acceptance.py`:**
   - Added `_resolve_story_sample_path(local_name: str, *, repository_root: Path | None = None) -> Path | None`.
   - When `KYOUKA_STORY_SAMPLE_DIR` is explicitly set (non-empty), resolves strictly inside that directory without silently falling back to sibling `Kyouka-Reference/sample/` or repo paths.
   - When `KYOUKA_STORY_SAMPLE_DIR` is unset/empty, searches in order:
     1. `repository_root.parent / "Kyouka-Reference" / "sample" / local_name`
     2. `repository_root / "sample" / "story" / local_name`
     3. `repository_root / local_name`
   - All 3 real-sample acceptance test methods call `self.skipTest(...)` when a required external sample is absent locally while keeping every existing assertion unchanged when samples are present.
   - Added `test_story_sample_resolver_returns_none_for_empty_override_or_missing_fallback`.
2. **`.gitignore`:** Preserved `.failed_tasks.json.lock` and appended post-purge fixture/proprietary guards (`/sample/GameAssembly.dll`, `/sample/global-metadata.dat`, `/sample/masterdata_master_0003.cdb`, `/sample/masterdata_master_0004.cdb.00000.fracture`, `/sample/masterdata_master_0004.cdb.00001.fracture`, `/sample/masterdata_master_0004.cdb.sig`, `/sample/masterdata_master_0004.cdb`, `/sample/story/*.unity3d`).
3. **Hygiene:** Removed `docs/research/File Splitter and Joiner Installer.exe` and `src.zip`.

---

## 2. Dual Local Validation Results

### Mode A — Public CI Simulation (`KYOUKA_STORY_SAMPLE_DIR` set to an empty temp directory)

- **Compile check:** `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` → Exit `0`
- **Full test suite:** `python -m unittest discover -s tests -v` → **`Ran 498 tests in 49.398s` — `OK (skipped=8)`** (0 failures, 0 errors)
- **Skip breakdown (8 total):**
  - 5 external Story fixture skips in `tests/test_story_sample_acceptance.py`:
    - `test_budget_uses_real_unitypy_peek_name_without_reading_story_payload` (1)
    - `test_story_1236001_payload_matches_pinned_master_db_row_values` (1)
    - `test_three_manifest_pinned_story_samples_parse_and_index_without_modification` (3 subtests: `1001012.unity3d`, `1209003.unity3d`, `1236001.unity3d`)
  - 3 pre-existing Windows environment skips:
    - `test_local_video_conversion_uses_multiple_worker_processes` (POSIX stub)
    - `test_cysp_input_symlink_cannot_escape_asset_directory` (Windows symlink privilege)
    - `test_rejects_symlink_escape_when_platform_allows_symlinks` (directory symlinks unavailable)
- **Resolver unit test:** `test_story_sample_resolver_returns_none_for_empty_override_or_missing_fallback` → `ok`

### Mode B — Real-Sample Acceptance (`KYOUKA_STORY_SAMPLE_DIR=D:\Kyouka-Reference\sample`)

- **Command:** `python -m unittest tests.test_story_sample_acceptance -v` → **`Ran 4 tests in 1.485s` — `OK`** (0 skipped, 0 failures, 0 errors)
- **Raw SHA-256 preservation verified (`raw_preserved=true`):**
  - `1001012.unity3d`: `c7b14c38892f811398e4a249661cff827322ff499db819c67a2c55adc031dd3a`
  - `1209003.unity3d`: `fe121177c8bda3f92df9fdec6e07d9c06a325b556c907ee257c65742805589ef`
  - `1236001.unity3d`: `25904609e52a037e1306dc36154223b9466950827c4f9cbaa1853b19fe1ae05c`

---

## 3. Part 2 — Complete 18-File Cryptographic Manifest (`D:\Kyouka-Reference\sample\`)

All 18 files were hashed read-only before and after `ParserLab` inspection; all 18 SHA-256 digests remained identical.

| Filename | Size (bytes) | MD5 | SHA-256 | Matches M4A? |
| :--- | ---: | :--- | :--- | :--- |
| `0000011.unity3d` | 3,148 | `5e15c9685c0e9bbc1b97759d352d6488` | `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494` | N/A |
| `1001012.unity3d` | 21,354 | `12feafa5793939ebd679dc9d85968964` | `c7b14c38892f811398e4a249661cff827322ff499db819c67a2c55adc031dd3a` | N/A |
| `1209003.unity3d` | 24,482 | `f6513c0822d16f6c9768f24bf8d64edb` | `fe121177c8bda3f92df9fdec6e07d9c06a325b556c907ee257c65742805589ef` | N/A |
| `1236001.unity3d` | 19,623 | `4eae5c720b427b775882fadfd55a3b59` | `25904609e52a037e1306dc36154223b9466950827c4f9cbaa1853b19fe1ae05c` | N/A |
| `2103004.unity3d` | 12,664 | `6e81183e2ae31bf1b6592c5a4eb3f57b` | `6d36d20acd950a16ef31ed980b78553c079ac8408873db3b1e78d3e2cf5f992a` | N/A |
| `3006001.unity3d` | 12,550 | `64438273bc07885ce94553baf9c6b3d4` | `5e7c0dd2b3184ca53ffde2505cc5ea265bb28a82975986eea6d7f2ed4d9c28a5` | N/A |
| `4007003.unity3d` | 9,529 | `11ab5eb6cb761a8e0af59c31b26c4db9` | `2dbaf7009c82e07826e6a98d55fa6bdae9ece3b06ed4c6655c618c5b1a093157` | N/A |
| `5004408.unity3d` | 2,666 | `e491765c6f581fbc0a84b2a6ddaa5604` | `7bd65c0984b5984ccfd43ca5ddc80b8c199683488dd6f175a33c73ea1ffd19bd` | N/A |
| `6052110.unity3d` | 4,177 | `f4a0b1a78de7b8693c021370dc772634` | `03aa480e9cc3dee83008b44aac918dcff241717429b04395cacb3164c8c95a8c` | N/A |
| `7025000.unity3d` | 7,001 | `3d3f850384101ceb3c6efd4a3d428c28` | `4dfb64054ae3599d903d79b3c1237e40c0306deee8a707cc47729443b7e15aa3` | N/A |
| `9100312.unity3d` | 6,892 | `6b04b5d05f84d6ac661194aec58ad561` | `0c3db69b204e22ee00f05076f5c59eb57a45fd49131f5fa8b7f830e92d450316` | N/A |
| `9500017.unity3d` | 5,039 | `e44e794c09f22e579827179ce0eb0fbc` | `095d91f1d623d83c31cadfcd34a3b6c46b69fa25188d5cf6132dc9dc7fc72aa1` | N/A |
| `masterdata_master_0003.cdb` | 30,506,739 | `94cbee8de322e37c14764107de642741` | `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` | **YES** (exact match to M4A `6d93bf...`) |
| `masterdata_master_0004.cdb.sig` | 256 | `d6846173542abd47ac4d50be88b6d9de` | `2830bebdcac6fcef426979c6b0a82d229fc4cb835cd7bca790420f9deb684e60` | **YES** (exact match to M4A `2830be...`) |
| `masterdata_master_0004.z01` | 52,428,800 | `e2d6d265aa1b9b579c6967420a560632` | `a3d55b73564a36596574fcf7c6b44b009f023bd8e641e347a44d64b9b996de06` | N/A (split archive part of `0004.cdb`) |
| `masterdata_master_0004.z02` | 52,428,800 | `e380cb9b60f936fd05ea60e0b0ac9d4b` | `11c60c20b45767cf967b724ad521a3264c170bf6571527e98a9b391235d9828f` | N/A (split archive part of `0004.cdb`) |
| `masterdata_master_0004.zip` | 7,987,390 | `8182cb34e799dcef03fb7bd2c1519e5a` | `d12987fa82d93beeed285b6553e82db0b7262d7c51843865572c349cf9e10bc7` | N/A (split archive part of `0004.cdb`) |
| `movie_210800901.unity3d` | 3,005 | `19592f26611f2a1bd6a3d25bcbcb3623` | `5a9c8dfb6540f84286dcbbb233dff592224b0c638f7c1ee2aba73b5876845b06` | N/A |

---

## 4. Complete 13-File Parser Lab Inspection (`UnityPy 1.25.0`)

All 13 `.unity3d` files finished `run_parser_lab()` with `outcome="complete"`, `object_read_failures=0`, `story_parse_failures=0`, and SHA-256 unchanged after inspection.

| File | Outcome | Objects | Object Type Counts | Story Object / `path_id` | Payload Bytes | Parser Status | Cmds / JP Cmds / Distinct IDs | Unknown Cmds | First `TITLE` / `SITUATION` |
| :--- | :--- | ---: | :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| `0000011.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_0000011` / `3646306902052471864` | 2,068 | `parsed` | 68 / 13 / 17 | 0 | `" "` / `None` |
| `1001012.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_1001012` / `-8566578965417721430` | 72,464 | `parsed` | 2,330 / 506 / 54 | 0 | `"ヒヨリ 第12話"` / `"ドキドキがくれるパワー"` |
| `1209003.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_1209003` / `7287338629068157305` | 78,034 | `parsed` | 2,395 / 686 / 39 | 0 | `"イリヤ（ニューイヤー） 第3話"` / `"笑う門には友来る"` |
| `1236001.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_1236001` / `8595844536093626020` | 56,198 | `parsed` | 1,793 / 455 / 53 | 0 | `"トモ（ハロウィン） 第1話"` / `"仮装少女の人助け"` |
| `2103004.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_2103004` / `-7246348100318808468` | 32,074 | `parsed` | 1,049 / 255 / 41 | 0 | `"2部 第3章 第4話"` / `"ソルの塔での探し物"` |
| `3006001.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_3006001` / `4033687913772201336` | 30,934 | `parsed` | 907 / 242 / 37 | 0 | `"ラビリンス 第1話"` / `"屋台では別の顔"` |
| `4007003.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_4007003` / `7530730146304377909` | 23,078 | `parsed` | 743 / 155 / 43 | 0 | `"巨影復活"` / `"巨影復活"` |
| `5004408.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_5004408` / `3174688787492336873` | 926 | `parsed` | 31 / 5 / 25 | 0 | `" "` / `"エンジョイサマー！"` |
| `6052110.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_6052110` / `5907376333322989520` | 4,776 | `parsed` | 120 / 42 / 26 | 0 | `"提督への道も一歩から"` / `"提督への道も一歩から"` |
| `7025000.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_7025000` / `3944105620688144428` | 11,496 | `parsed` | 340 / 93 / 32 | 0 | `"竜と獣、集う"` / `"竜と獣、集う"` |
| `9100312.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_9100312` / `1659108882335072644` | 12,480 | `parsed` | 400 / 84 / 33 | **26** (`112`:3, `122`:23) | `" "` / `None` |
| `9500017.unity3d` | `complete` | 4 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1, TextAsset:1` | `storydata_9500017` / `-1094413078738375152` | 7,182 | `parsed` | 233 / 67 / 30 | **11** (`122`:11) | `" "` / `None` |
| `movie_210800901.unity3d` | `complete` | 3 | `AssetBundle:1, MonoBehaviour:1, MonoScript:1` | *(none — no `TextAsset`)* | — | — | — | 0 | — |

### Unknown Command IDs Discovered

No parser crashes or truncation errors occurred (`story_parse_failures=0`), and `CommandId._missing_` preserved unknown 16-bit IDs cleanly in telemetry:
- **`9100312.unity3d`:** `112:UNKNOWN_112` (count: 3), `122:UNKNOWN_122` (count: 23)
- **`9500017.unity3d`:** `122:UNKNOWN_122` (count: 11)

### `movie_210800901.unity3d` Detailed Findings

- **Objects (3 total):**
  1. `AssetBundle` (`path_id=1`, `m_Name="storydata_movie_210800901.unity3d"`)
  2. `MonoBehaviour` (`path_id=-9040084210325914241`, `m_Name="movie_210800901"`, `MonoScript=("SubtitleData", "Elements", "Assembly-CSharp")`)
  3. `MonoScript` (`path_id=-6977711945558036822`, `m_Name="SubtitleData"`)
- **TextAsset presence:** None (`object_type_counts` has no `TextAsset`; `story_text_asset_count=0`).
- **MonoBehaviour TypeTree & Subtitle Payload:** Readable embedded TypeTree exists (`obj.read_typetree()` keys: `['m_GameObject', 'm_Enabled', 'm_Script', 'm_Name', 'recordList']`). Contains `recordList` with **28 Japanese text fields** extracted by `ParserLab` (e.g., `recordList[0].text = "動くな！　指名手配犯たち！"`, `recordList[1].text = "大人しくしろ！"`, `recordList[2].text = "んー、大人しくしてるんですけどねー"`).
- **Exact Parser Lab Stage Outcomes (`movie_210800901.unity3d`):**
  - `input_read`: `passed`
  - `manifest_integrity`: `skipped` (no manifest reference supplied)
  - `format_dispatch`: `passed`
  - `unitypy_load`: `passed`
  - `serialized_file_open`: `passed` (`serialized_file_count=1`)
  - `object_enumeration`: `passed` (`object_count=3`)
  - `object_payload_read`: `passed` (`unparsed_script_objects=0`)
  - `text_decode_extraction`: `passed` (`japanese_text_field_count=28`)
  - `story_command_decode`: `skipped` (`No TextAsset with a storydata_ name was found in this sample.`)
