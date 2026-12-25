# Implementation Plan — Project Eris Phase 2 (Open Translation Pack Spec, Compiler & Pack CI)

- **Revision:** Rev 3 (2026-12-25 — Finalized pre-implementation plan incorporating empirical stress-tests of all git-tracked `ImaterialC/PriconneRe-TL` data and `liberis.so` runtime paths; resolves all Rev 2 §3.2 & §5 open points)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff` — Phase 1 `runtime/` + NDK CI merged & green)
- **Prior Revisions:** Rev 1 (`71aa563b221b77195ae1b1bd1d2665199acc92b5`) · Rev 2 (`9b7917e13aa07e8c61ce639928c8681341239131`)
- **Upstream Translation Corpus Audited (Read-Only):** `ImaterialC/PriconneRe-TL` (`1ecc83975252d519175763e91024e19f46c99586`, strictly `git ls-files` tracked tree)
- **Governance:** `docs/architecture/adr-001-core-decisions.md`, `docs/architecture/adoption-roadmap.md`, `docs/architecture/runtime-design.md`, `docs/research/apk-327-inventory.md`

---

## 1. Goal & Scope

Deliver **Phase 2 of Project Eris** cleanly across four tightly aligned deliverables:

1. **Open Multi-Language Pack Specification (`docs/specs/translation-pack-format.md` + `docs/specs/eris-pack.schema.json`):** Standardized, language-agnostic pack format (Schema v1) compatible with `liberis.so` and Phase 3's multi-repo Android Patcher (`dev.imaterial.cornelia.eris`).
2. **Surgical Runtime Contract Hardening (`runtime/src/data/text_settings.cpp`, `runtime/src/data/translation_store.cpp`, ~35 lines + CTest):** Closes two verified `liberis.so` gaps discovered during stress-testing—`**` multi-segment wildcards + wildcard/exact rule composition in `TextSettings`, and `ui_paths.json["*"]` global UI fallback in `TranslationStore::TranslateUIPath()`.
3. **Clean-Sheet Python Compiler (`compiler/` → `eris_compiler` / `eris-compile`):** Modular, offline-first Python 3.10+ compiler converting `ImaterialC/PriconneRe-TL` (or any XUnity.AutoTranslator fork in any language) into deterministic tiered packs with **zero credit-stripping**, strict Unity 6000 font auditing, ambiguity-safe texture collision handling, and bounded mobile RAM footprint.
4. **Automated GitHub Actions Pack CI (`.github/workflows/pack-ci.yml`):** Compiler unit tests, cross-layer Python↔C++ contract verification against `eris_core`, live `PriconneRe-TL` compilation, strict `validate-pack` gating, and modular private CI artifact upload.

---

## 2. Empirical Stress-Test Findings & Rev 2 Pushback (Finalized Decisions)

Stress-testing Rev 2 against `runtime/src/` and **every git-tracked file** in `ImaterialC/PriconneRe-TL` resolved all Rev 2 §3.2 & §5 open points and caught **three additional silent defects**:

### 2.1 Resizer/Font Patterns & `**` Wildcards — **Lock Option A + Fix `GetSetting()` Composition Bug**
- **Empirical Audit (`435` active rules across all 5 tracked `*.resizer.txt` / `*.font.txt` files; `0` non-comment slash-path rules in regular `.txt` files):**
  - RHS directives: `426` `ChangeFontSize(N)`, `7` `FONT:font_nunitoextrabold`, `2` `ChangeFontSizeByPercentage(F)`.
  - **Only 5 LHS lines** contain special characters:
    1. `_01.font.txt:4,5,8`: three `.*` rules (`ButtonUnit/.*/Label`, `SlideBottom/.*/Label`, `BottomRightAnchor/.*/Label`), where `SlideBottom/.*/Label` spans **2+ segments** (`ButtonHome/Normal/Label`) and `BottomRightAnchor/.*/Label` spans **1+ segments**.
    2. `_01.resizer.txt:212,216`: `.../State_Active/Label(font\=hummingstd-e)=ChangeFontSize(16)` — escaped `\=` inside XUnity's `(font=...)` filter (not a regex; handled cleanly by splitting on unescaped `=` first, then stripping `(font=...)`).
  - **Zero** other regex constructs (`?`, `[...]`, `(A|B)`, `+`, `^`, `$`) exist anywhere in `PriconneRe-TL`.
- **Newly Caught Runtime Bug (`runtime/src/data/text_settings.cpp:259-271`):** `TextSettings::GetSetting()` currently returns immediately on an exact match and **skips** wildcard rules—so an exact `font_size` rule on `SlideBottom/ButtonHome/Normal/Label` would silently drop the `font` override from `SlideBottom/**/Label`!
- **Locked Decision (Option A — Cleanest & Future-Proof):**
  - Add minimal `**` multi-segment wildcard matching (~20 lines) to `runtime/src/data/text_settings.cpp` and fix `GetSetting()` to overlay in strict specificity order: **`global` → `**` wildcards → `*` wildcards → exact match** (per-field merge, most specific wins).
  - Compiler maps `.*` → `**`, strips leading `/` and `(Clone)`/` (Clone)`/`(font=...)`, resolves font names through `font_builder`'s exact case-sensitive asset table (mapping `font_nunitoextrabold` → `font_nunitoextrabold.unity3d`), and **omits** unset `"overflow"` keys (never emitting `"overflow": ""`, which `ParseOverflowValue("")` misparses as `0` / `ShrinkContent`).

### 2.2 Newly Caught Dead-Data Bug (`ui_paths.json["*"]`) & `story.json` Mobile RAM Bomb
- **Newly Caught Runtime Gap (`runtime/src/data/translation_store.cpp:691-708`):** `TranslationStore::TranslateUIPath()` checks **only** `uiPaths_.find(hierarchyPath)` and **never** falls back to `uiPaths_["*"]`! Meanwhile, `UIHook` (`ui_hook.cpp:544-550`) relies on `TranslateUIPath` → `TranslateConstText` → `TranslateStoryFallback` (`story.json`). Without `"*"` support in `TranslateUIPath()`, global UI strings (including `Caution Splash screen.txt` credits!) placed under `ui_paths.json["*"]` are **100% dead** in `liberis.so`.
- **Empirical Mobile Footprint Measurement (Tracked `PriconneRe-TL/Text/`):**
  - `ui_other` (non-story, non-`OLD_MasterDB`): `21,940` unique keys = **3.09 MB** compact JSON.
  - `home_guild` (`Home Screen/` + `GuildHouse/`): `8,856` unique keys = **1.75 MB** compact JSON.
  - `story_event` (`Story/` + `Event/`): **`183,037` unique keys = `33.36 MB`** compact JSON (which `DaringTact-Tools` bloated to `300,000+` keys / ~60 MB by duplicating `raw`+`norm`+`trimmed`+`flat` variants—causing ~180–280 MB permanent Android RAM bloat in `LoadStoryDictJson()`!).
  - `OLD_MasterDB/`: `1,123` legacy keys (`0.15 MB`) — obsolete dump that risks clobbering current translations. Also `Text/` contains `3` `.bak2` files and `1` stray `.txt"` filename.
- **Locked Decision:**
  1. Add a 6-line `"*"` fallback to `TranslationStore::TranslateUIPath()` (same surgical Phase 2 runtime PR + CTest as `**` in `text_settings.cpp`).
  2. Emit deduplicated global UI strings (minus entries already covered by `const_text.json`, **always keeping** `Caution Splash screen.txt` credits!) into `ui_paths.json["*"]` (~2–3 MB). Exclude `OLD_MasterDB/` and all non-`.txt` files strictly.
  3. Keep `story.json` lean:
     - **Zero variant duplication** (1 canonical normalized key per entry; `liberis.so` already strips ruby/tags on load—saves ~45–50% RAM immediately).
     - **Subtract JP lines already compiled into lazy `stories/storytimeline_<id>.json`** when `dumped_stories/` is present.
     - Provide `--story-fallback-mode` (`uncovered` [default: `Home Screen/` + `GuildHouse/` + story lines not covered by lazy `stories/`] | `compact` [`Home Screen/` + `GuildHouse/` only, ~1.75 MB] | `full`). Note: keeping uncovered `Story/`/`Event/` lines by default is necessary because newer JP Arc 3 & Events 83–104 are translated only in `Text/` (not in `RedirectedResources/storydata_*.unity3d`), so `StoryHook` needs fallback coverage when `dumped_stories/` is unavailable.
  4. Emit large runtime dictionaries (`master.json`, `story.json`, `ui_paths.json`, `const_text.json`) in **compact UTF-8 JSON** (`separators=(',', ':')`, saving ~15–20% disk/parse overhead), while keeping human-inspected files (`eris-pack.json`, `text_settings.json`, `build-report.json`) pretty-printed.

### 2.3 Reliable `const_text.json` & `Other/text_id.txt` Sourcing in Pack CI (Zero Fragile Scraping)
- **Candid Audit of Rev 2:**
  - Verified that `consttext_consttext.unity3d` is **NOT** in the stock base APK (`Apk/...-327-...apk` contains only `data.unity3d`). It lives on Cygames CDN (`a/31f5725e1b0c5502de995fadff966b9ef3e5ffc0`).
  - Verified that `PriconneRe-TL/Other/text_id.txt` contains **only 6 lines** mapped by C# `eTextId` enum *names* (`CLEAR`, `TALENT_QUEST`, etc.), and `eTextId` int32 values are **not** standard CRC32 hashes of enum names (and `etext_ids.inl` only has bare integers, no enum names). Therefore `Other/text_id.txt` **cannot** populate `const_text.json` unless an optional `etext_id_names.json` (`ENUM_NAME -> int32`, dumpable once from IL2CPP in Phase 3) is supplied.
- **Locked Decision (3-Tier Non-Brittle Chain):**
  1. **Tier 1 — Offline / Seed Snapshot (Primary, 0 Flake):** `--dumps-dir <dir>` accepts pre-dumped `dumped_const_text.json`, `dumped_ui_paths.json`, optional `etext_id_names.json`, and optional `dumped_stories/` (producible via `eris-compile extract-const-text` on PC cache or `liberis.so`'s `dump_missing_strings`). Pack CI supports an optional `seed_dumps_artifact` / cached workflow seed so CI builds never break on upstream outages.
  2. **Tier 2 — Opt-In `master_jp.db` Fetch:** `--fetch-master-db [URL]` (default `https://github.com/Expugn/priconne-database/raw/master/master_jp.db`, GitHub-hosted and CI-cached).
  3. **Tier 3 — Opt-In CDN `consttext` Fetch (Non-Fatal Fallback):** `--fetch-const-text` with configurable `--truth-version <ver>` (or optional version-API URL, never hardcoded as a CI hard-assert). If CDN is unreachable and a cached `dumped_const_text.json` exists, warn and reuse cache; if neither exists, emit `{}` cleanly and record `const_text_source: "none"` in `build-report.json` (while `ui_paths.json["*"]` still translates static UI labels!).

### 2.4 Real `Texture/` Collision Policy — **Corrects Rev 2's Naive "Deterministic Winner"**
- **Empirical Audit of Tracked `PriconneRe-TL/Texture/` (`1,956` PNGs, `1,812` unique stems — NOT 338 collisions; that earlier count included 15,699 untracked local dumps!):**
  - **Drop `ForAMD/` (PC AMD-GPU workarounds):** Immediately eliminates `6` collisions (`AtlasBattle`, `AtlasEvent`, `AtlasPointCounter10094`, `AtlasRedeemUnit`, `AtlasTowerBossFloorArrive`, `event_banner_10221`) irrelevant on Android mobile GPUs.
  - **Identical-byte duplicates (`7` stems, e.g. `battle_skip_00001..00004`, `clan_battle_notice_text_last`, `third_login_bonus_text`):** Exact same SHA-256 bytes → deduplicate silently to 1 copy.
  - **Different-byte collisions (`33` stems):** Split sharply into two sub-cases:
    - **Same XUnity source-hash prefix (`[ORIG-TRANS]` matches, e.g. `event_banner_10204`, `event_banner_10208`, `fbs_logo`):** Different PNG re-encodes of the **same** Unity texture → pick deterministic winner (`Banner/` > `Event/<num>/` > `Event_Banner(HS)/` > `Other/`).
    - **Different XUnity source hashes sharing a generic Unity stem (`Btn_EvQuest` across 16 events, `Btn_EvStory` across 16, `event_logo_00000` across 16, `quest_boss_01` across 15, `obj_texture` across 14, `Btn_SubContents` across 9, `Btn_EvGacha` across 7, `story_thumb_000..007`, `event_icon_storynumber_*`, `step_image_1..4`):** Because `TextureManager` indexes strictly by `Texture2D.name` (no pixel-hash disambiguation in Phase 1), picking any single winner **visually corrupts 15 other events with the wrong event's art!**
- **Locked Decision:**
  - Default `--texture-collision-policy=skip-ambiguous`: silently deduplicate identical-byte & same-source-hash duplicates, **quarantine/skip** cross-event different-source-hash collisions (recording every skipped stem + candidate paths in `build-report.json` under `quarantined_ambiguous_textures`), and offer `--texture-collision-policy=latest` only as an explicit opt-in.
  - Exclude `ForAMD/`, `Other/Alpha/` (opt-in `--include-alpha-dir`), `.psd`, `.rar`, `.bak`, `.bak2`.
  - Route `Other/atlases/` (0 internal collisions; `213` unique files) → `textures/Atlas/` (converting `"mSprites"` → `"sprites"` + explicit `borderLeft`/`borderRight`/`borderTop`/`borderBottom`), and route `Texture/Atlas/*.png` (`5` files) to `textures/Atlas/` with `Other/atlases/` taking precedence on overlaps (`AtlasEventAis`, `AtlasMreCommon`).

---

## 3. Complete Runtime-to-Compiler Contract Invariants (Locked)

| Layer / File | Exact Contract Consumed by `liberis.so` | Compiler Guarantee |
| :--- | :--- | :--- |
| **`eris-pack.json`** | `name`, `language`, `version`, `author`, `upstream_repo`, `upstream_commit`, `min_runtime_version`, `generated_at` (+ extended v1 fields for Phase 3 Patcher) | Emitted at ZIP root (`translations/eris-pack.json`) AND standalone top-level CI/Release asset (~3 KB); validated against `eris-pack.schema.json`. |
| **`master.json` + `master_tables.json`** | `{table: {rowKey: {colIdx: text}}}` (`unit_data` col `2` excluded); optional `{v1_hash: {table_name, is_composite_pk}}` | Compact JSON; `master_tables.json` emitted only when delta tables beyond the 1,000 runtime baseline exist. |
| **`const_text.json`** | `{int32_id: text}` (6 kana collation IDs + 10 kana row headers excluded) | Compact JSON; placeholder parity + backreference rejection enforced. |
| **`ui_paths.json`** | `{path: {origJp: text}}` + **`"*"` global fallback** (added in Rev 3 runtime patch) | Strips `(Clone)` + leading `/`, filters dynamic progress bars, preserves `Caution Splash screen.txt` credits verbatim. |
| **`stories/` + `stories/index.json`** | `index.json`: `{story_id: rel_posix_path}`; timeline: `story_id`, `title`, `text_block_list[].{name, text, trans_name, trans_text, choice_data_list}` | Always emits `trans_name`/`trans_text` + `stories/index.json` (O(1) cold boot on Android FUSE); extracts `RedirectedResources/storydata_*.unity3d` + `Font/Manual/KururuX/storydata_*`. |
| **`story.json`** | `{origJp: text}` | Lean single-key compact JSON (`uncovered` mode default; zero 4× variant duplication; excludes `OLD_MasterDB/`). |
| **`text_settings.json`** | `global`, `story_dialogue`, `story_name`, exact / `*` / `**` paths | Recursively parses all `*.resizer.txt` & `*.font.txt`; maps `.*` → `**`; resolves font names to exact `.unity3d` filenames; **omits** unset `"overflow"`. |
| **`fonts/`** | `translations/fonts/*.unity3d` (`UnityFS` major == `6000`) | Pure-Python `UnityFS` header + UnityPy `Font` asset verification; includes `font_base.unity3d` & `font_nunitoextrabold.unity3d`, skips `font_nunitobold.unity3d` (2018 v6) and non-fonts with report warnings. |
| **`bundles/`** | `translations/bundles/*.unity3d` (`BundleHook`, `crc = 0`) | Passthrough `storydata_movie_*.unity3d` (`125`) + deduplicated `lipsyncothers_*.unity3d` (`lipsync_love/` > `lipsync_love_Partial/`). |
| **`textures/{Atlas,Texture2D}/`** | `Atlas/<Stem>.png` + `<Stem>.json` (`"sprites"` + explicit borders); `Texture2D/**/<Stem>.png` | Strips `[HASH]`, no duplicates, no `ForAMD/`, no `Other/Alpha/`, no `.psd`, no WebP transcoding, `skip-ambiguous` collision guard. |
| **Tier ZIP Root & Checksums** | Both `eris-pack-<lang>-core.zip` and `eris-pack-<lang>-textures.zip` extract directly into `<ErisDir>/translations/` (no wrapping `translations/` prefix) | Each tier ZIP embeds `pack-checksums.<tier>.json` (relative path → SHA-256) so Phase 3 Patcher verifies files and prunes stale files cleanly on upgrade. |

---

## 4. Proposed Changes (Streamlined Layout)

> **Planning Mode Note:** Zero files in `ImaterialC/Eris` have been modified during planning (`main` @ `951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff`).

### Component 1 — Surgical Runtime Contract Hardening (`runtime/`)
- `[MODIFY] runtime/src/data/text_settings.cpp`: Add `**` multi-segment wildcard matching (~20 lines) and fix `GetSetting()` specificity overlay order (`global` → `**` → `*` → exact).
- `[MODIFY] runtime/src/data/translation_store.cpp`: Add 6-line `"*"` wildcard fallback inside `TranslateUIPath()`.
- `[MODIFY] runtime/tests/test_translation_store.cpp`: Add host CTest cases for `**` wildcards, wildcard+exact composition, `ui_paths["*"]` fallback, and an optional fixture-directory loader test (`ERIS_CONTRACT_FIXTURE_DIR` env var) reused by Pack CI for Python↔C++ parity.

### Component 2 — Open Multi-Language Pack Spec (`docs/specs/`)
- `[NEW] docs/specs/translation-pack-format.md`: Canonical Schema v1 specification (on-device layout, `eris-pack.json`, per-file JSON schemas, UnityFS font vs data bundle boundary, multi-repo GitHub Release discovery & stale-file pruning protocol for Phase 3 Patcher).
- `[NEW] docs/specs/eris-pack.schema.json`: Draft 2020-12 JSON Schema for automated CI and third-party translator validation.

### Component 3 — Clean-Sheet Python Compiler (`compiler/`)
Streamlined single-source-of-truth package (eliminating redundant `baseline_master_tables.json` and over-fragmented builders):

```text
compiler/
├── pyproject.toml                   # Python >=3.10 (UnityPy, Pillow; dev: pytest, jsonschema), entry `eris-compile`
├── README.md                        # Concise CLI usage & multi-language pack authoring guide
├── data/
│   └── master_queries.json          # Single source of truth: 1,000 de-obfuscation queries + runtime baseline hashes
├── profiles/
│   └── priconne-retl-en.json        # Official ImaterialC/PriconneRe-TL English pack profile (credits, lang, defaults)
├── eris_compiler/
│   ├── __init__.py
│   ├── cli.py                       # `build`, `extract-master`, `extract-const-text`, `validate-pack`
│   ├── config.py                    # PackProfile & BuildOptions dataclasses (zero hardcoded paths)
│   ├── unityfs.py                   # Pure-Python 128-byte UnityFS header inspector (mirrors runtime/src/core/text_utils.cpp)
│   ├── guards.py                    # Placeholder parity, backref rejection, collation/kana row guards, dynamic UI filter
│   ├── xunity_parser.py             # Text/*.txt, r:/sr:, recursive *.resizer.txt & *.font.txt (ZERO credit-stripping; skips OLD_MasterDB/)
│   ├── story_binary.py              # Priconne binary story bytecode decoder -> trans_name/trans_text schema
│   ├── extractors.py                # Master DB (SQLite + opt-in fetch) & ConstText bundle (UnityPy + opt-in CDN fallback)
│   ├── builders/
│   │   ├── master.py                # master.json + delta master_tables.json
│   │   ├── stories.py               # RedirectedResources/storydata_* + dumped_stories -> stories/ + stories/index.json + lean story.json
│   │   ├── ui_and_const.py          # const_text.json (+ optional Other/text_id.txt if enum map supplied), ui_paths.json ("*"), text_settings.json
│   │   ├── assets.py                # Unity 6000 audited fonts/ + deduplicated storydata_movie_* & lipsyncothers_* -> bundles/
│   │   └── textures.py              # Normalized Atlas ("mSprites"->"sprites" + explicit borders), Texture2D (no ForAMD/Alpha/.psd, skip-ambiguous)
│   ├── packager.py                  # Deterministic eris-pack.json, pack-checksums.<tier>.json, build-report.json, tiered ZIPs
│   └── validator.py                 # Standalone pack gate (JSON, schema, UnityFS font audit, story index, no mSprites/backrefs, SHA-256)
└── tests/
    ├── test_unityfs_and_assets.py
    ├── test_xunity_ui_and_credits.py
    ├── test_story_and_textures.py
    └── test_packager_and_validate.py
```

### Component 4 — Automated Pack CI (`.github/workflows/pack-ci.yml`)
1. **`compiler-unit-and-contract` (PR/push touching `compiler/**`, `docs/specs/**`, `runtime/src/data/**`, or workflow):**
   - Python 3.12 + `pytest compiler/tests -v` + `jsonschema` validation against `docs/specs/eris-pack.schema.json`.
   - Builds `runtime/` host `test_translation_store` and runs it against a compiler-generated synthetic pack directory (`ERIS_CONTRACT_FIXTURE_DIR=...`) — proving **100% live Python↔C++ parse parity** on every commit!
2. **`build-en-pack` (`workflow_dispatch` + weekly `schedule`, private CI artifacts in `ImaterialC/Eris`):**
   - Shallow-clones `ImaterialC/PriconneRe-TL` (recording exact upstream SHA), caches `master_jp.db` + optional seed dumps, runs `eris-compile build --profile compiler/profiles/priconne-retl-en.json --fetch-master-db ...`, runs strict `eris-compile validate-pack`, and uploads `eris-pack.json`, `eris-pack-en-core.zip`, `eris-pack-en-textures.zip`, and `build-report.json`.

---

## 5. Lean Verification Plan

### Automated Verification
1. **Runtime host CTest (ASan/UBSan):** `ctest --test-dir build-host --output-on-failure` (proving `**` wildcards, rule composition, and `ui_paths["*"]` fallback).
2. **Compiler unit suite (4 focused files):** `pytest compiler/tests -v` covering every caught real-world quirk (`Caution Splash screen.txt` credit preservation, `OLD_MasterDB/` exclusion, `(font\=...)`, `.*` → `**`, omitted unset `overflow`, `trans_name`/`trans_text` + `stories/index.json`, `"mSprites"` → `"sprites"` + explicit borders, `ForAMD/` + ambiguous cross-event texture quarantine, Unity 6000 vs 2018 font audit, `Font/Manual/KururuX/storydata_*` routing, `lipsync_love` vs `lipsync_love_Partial` precedence, and ZIP root layout + checksum tamper detection).
3. **Cross-layer C++↔Python contract test:** `eris_core` host test loads a compiler-emitted synthetic pack end-to-end and asserts every subsystem resolves non-zero translations.
4. **Live `PriconneRe-TL` CI smoke build:** Inspect `build-report.json` from `build-en-pack` verifying: `2` Unity 6000 fonts included, `1` legacy font skipped, `0` credit lines stripped, `125` movie bundles staged, `0` `ForAMD` or `"mSprites"` leaks, and `validate-pack` exit 0.

### Manual Verification (Owner)
- Spot-check `build-report.json` (`quarantined_ambiguous_textures`, skipped fonts, and `story.json` size) on the first CI run before locking Phase 3 Patcher consumption of `eris-pack.json`.
