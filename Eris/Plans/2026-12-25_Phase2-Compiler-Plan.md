# Implementation Plan — Project Eris Phase 2 (Open Translation Pack Spec, Compiler & Pack CI)

- **Status:** Proposed Plan (Awaiting Owner Review)
- **Date:** 2026-12-25
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff` — Phase 1 `runtime/` + NDK CI merged & green)
- **Upstream Translation Source:** `ImaterialC/PriconneRe-TL` (inspected @ `1ecc83975252d519175763e91024e19f46c99586`)
- **Governance Alignment:** `docs/architecture/adr-001-core-decisions.md`, `docs/architecture/adoption-roadmap.md`, `docs/architecture/runtime-design.md`, `docs/research/apk-327-inventory.md`

---

## 1. Goal Description

Design and build **Phase 2 of Project Eris**, delivering three decoupled, owner-controlled pillars:

1. **Open Multi-Language Translation Pack Specification (`docs/specs/translation-pack-format.md` + `eris-pack.json` schema):** A language-agnostic, multi-repo pack standard that matches `liberis.so`'s exact on-device JSON/asset contracts and gives Phase 3's Android Patcher (`dev.imaterial.cornelia.eris`) a deterministic update, SHA-256 verification, and modular-download protocol for *any* GitHub repository in *any* language (Latin, Cyrillic, Thai, Korean, Simplified/Traditional Chinese, etc.).
2. **Clean-Sheet Python Compiler (`compiler/`):** A modular, offline-first Python 3.10+ package (`eris_compiler`) that compiles `ImaterialC/PriconneRe-TL` (and any similarly structured XUnity.AutoTranslator repo) into a compact, zero-regex Eris translation pack—with **zero credit-stripping**, strict Unity 6000 font safety auditing, native AssetBundle passthrough for cutscene movies & lipsyncs, and deterministic build reports.
3. **Automated GitHub Actions Pack CI (`.github/workflows/pack-ci.yml`):** Automated compiler unit tests (`pytest`), pack compilation, schema/integrity verification, and modular ZIP + `eris-pack.json` artifact/release publishing.

---

## 2. Verified Runtime Contract & Critical Catches (Audit vs `liberis.so`)

Auditing `ImaterialC/Eris` (`runtime/src/data/*`, `runtime/src/unity/*`, `runtime/src/hooks/*`) alongside `Archive/DaringTact-Tools-main/` and live `ImaterialC/PriconneRe-TL` assets exposed **six concrete contract mismatches** that would silently break localization or double pack bloat if inherited from `DaringTact-Tools`:

> [!CAUTION]
> **Six Silent Breakages Caught During Planning (Must Be Fixed in `compiler/`):**
> 1. **Story Timeline Schema Mismatch (`translation_store.cpp:367-420`, `585-601`):** `liberis.so` reads `name`/`text` as original JP and **`trans_name`/`trans_text`** as the translation; `GetActiveStoryBlock()` returns `false` if both `trans_text` and `trans_name` are empty. `DaringTact-Tools` emitted English in `name`/`text` and JP in `orig_name`/`orig_text`, which would translate **0% of story timelines** in `liberis.so`.
> 2. **Global `overflow: ""` Trap (`text_settings.cpp:17-27`):** `DaringTact-Tools` emitted `"global": {"overflow": ""}` expecting a no-op, but `ParseOverflowValue("")` falls through to `std::strtol("", nullptr, 10) == 0` (`ShrinkContent`) with `hasOverflow = true`. Eris Compiler MUST **omit** unset `"overflow"` keys so native NGUI widget modes stay intact.
> 3. **Atlas JSON Key & Border Mismatch (`texture_manager.cpp:200-235`):** `PriconneRe-TL/Other/atlases/*.json` uses Unity's `"mSprites"` root key, whereas `TextureManager::ParseAtlasOverrides()` strictly reads `"sprites"`. Copying `Other/atlases/*.json` verbatim (as `DaringTact-Tools` did) loads **0 UV overrides**. Furthermore, `texture_extractor.py` emitted `"border": [L, B, R, T]` while `texture_manager.cpp` parses `"border": [L, T, R, B]`—so the compiler MUST normalize `Other/atlases/*.json` into `"sprites"` using explicit named fields (`borderLeft`, `borderRight`, `borderTop`, `borderBottom`) to eliminate any array-order ambiguity.
> 4. **Ignored Typography Files (`Text/_01.font.txt` & Nested `*.resizer.txt`):** `DaringTact-Tools` ignored `_01.font.txt` (which assigns `font_nunitoextrabold` to footer/home paths using `.*` regex segments) and skipped nested resizers (`Character/_01Intro.resizer.txt`, `Event/_01MedalLabel.resizer.txt`). Eris Compiler will parse all `*.resizer.txt` and `*.font.txt` recursively and convert `.*` segments to Eris's `*` wildcard syntax.
> 5. **Misplaced Bundles & Legacy Font Hazard (`Font/`):** `PriconneRe-TL/Font/` contains 2 Unity 6000 fonts (`font_base.unity3d`, `font_nunitoextrabold.unity3d` — `UnityFS` v8, `6000.0.62f1`), 1 legacy Unity 2018 font (`font_nunitobold.unity3d` — `UnityFS` v6, `2018.4.30f1`, crash risk on Unity 6000), AND 4 story bundles under `Font/Manual/KururuX/storydata_141900{1..4}.unity3d`. Compiler MUST validate `UnityFS` headers + verify font asset type, excluding legacy major-version fonts and never copying `storydata_*` into `fonts/`.
> 6. **2x Texture Bloat & Untracked/Source Pollution:** `DaringTact-Tools` copied every texture *twice* (stripped name + `[HASH]` copy), even though `TextureManager` indexes strictly by clean Unity asset stem. Tracked `PriconneRe-TL` textures are `332.5 MB` (`1,963` files) + `Other/atlases/` `55.8 MB` (`215` files), and include `.psd`/`.rar`/`.bak` files plus ~338 clean-stem collisions.

---

## 3. Candid Audit & Criticism of `Archive/DaringTact-Tools-main/`

| Area | Verified Defect in `Archive/DaringTact-Tools-main/` | Phase 2 Clean-Sheet Redesign |
| :--- | :--- | :--- |
| **Ownership & Credits** | `retl_matcher.py:82-87, 1669-1676, 1715-1716` actively strips `"Priconne TL Team"`, `"Cornelia"`, `"Shinkirou"`, `"Nonstopmop"`, `"Re:TL"`, `🌸`, and `Version.txt`, replacing `Caution Splash screen.txt` with generic `CAUTION_TEXTS`. | **Zero credit-stripping.** Preserve all upstream `PriconneRe-TL` credits/attributions intact in compiled outputs and structured `eris-pack.json` metadata. |
| **Architecture** | Single 3,813-line God-script (`retl_matcher.py`) mixing parsing, binary unpacking, CDN scraping, git push, and ad-hoc hacks (`GuildHouse` `$1 -> "Big Brother"`, `"Please! Hoo-chaaan!"` assert). | Clean modular Python package (`compiler/eris_compiler/`) with typed dataclasses, pure functions, and unit tests. |
| **Hardcoded Remotes & Paths** | Defaults `--push-tl-repo` to `git@github.com:HachiFridge/DaringTact-tl.git`, writes `DaringTact-Tools` branding, hardcodes `/home/kitfox/DaringTact/...` and Windows DMM paths. | Zero hardcoded user paths or third-party push targets. All inputs/outputs are explicit CLI arguments or repo-local pack config (`pack.toml` / JSON). |
| **Offline / CI Fragility** | Unconditionally scrapes `redive.estertion.win` + Cygames CDN (`akamaized.net`) and **`assert len(all_movie_files) >= 400`**, breaking offline runs and partial tests. | **Offline-first by default.** External fetches (`--fetch-master-db`, optional `--fetch-const-text`) are explicit opt-in flags with checksum/cache support and zero hardcoded count assertions. |
| **Movie & Lipsync Alignment** | Emits `movies/movie_<id>.json` (which `liberis.so` never reads!) and completely ignores `lipsyncothers_*.unity3d`. | Aligns 1:1 with `runtime-design.md`: packages `storydata_movie_*.unity3d` and deduplicated `lipsyncothers_*.unity3d` directly into `translations/bundles/` for `BundleHook` (`crc = 0`). |
| **Distribution Model** | Commits hundreds of MB of PNGs directly into Git history (`DaringTact-tl`), bloating clones and forcing monolithic updates. | Publishes **tiered GitHub Release ZIPs** (`core` + optional `textures`) indexed by one lightweight top-level `eris-pack.json` (~3 KB). |

**Proven Concepts Worth Carrying Over (Cleanly Re-Implemented):**
- De-obfuscation table queries (`v1_<sha256>` → logical table name, column order, `is_composite_pk`) stored as clean data (`compiler/data/master_queries.json`) + delta generation for `translations/master_tables.json`.
- Priconne binary story bytecode parser (`TITLE=0`, `PRINT=6`, `CHOICE=11`, `TOUCH=10/104`, inverted-every-3rd-byte Base64 args) to compile `RedirectedResources/storydata_*.unity3d` offline even without PC `dumped_stories/`.
- Strict translation safety guards (kept language-agnostic): C#/printf placeholder parity (`{0}`, `{0:F2}%`, `%d`, `%s`), unexpanded regex backreference rejection (`$1..$9`, `${1}`, `$&`), 6 kana collation IDs + 10 kana row header guards, and dynamic progress-bar UI path filtering.
- Offline XUnity `r:`/`sr:` pre-evaluation against JP dumps so Android devices run with **zero runtime regex cost**.

---

## 4. Key Trade-Offs & Design Recommendations

### 4.1 Pack Distribution Layout: Tiered Release ZIPs vs Monolithic Git Repo
- **Observed `PriconneRe-TL` Tracked Footprint (`git ls-files`):**
  - `Text/` = 39.1 MB (compiles to ~6–10 MB JSON) · `Font/` = 0.36 MB (2 compatible fonts = 0.13 MB) · `RedirectedResources/` = 19.1 MB (movie + lipsync bundles ≈ 2–3 MB; 2,368 story timelines ≈ 8–12 MB JSON).
  - `Texture/` = 332.5 MB + `Other/atlases/` = 55.8 MB = **~388 MB of PNGs**.
- **Recommendation — Tiered Release ZIPs + Standalone `eris-pack.json`:**
  - Upload a top-level `eris-pack.json` (~3 KB) alongside modular ZIP archives in GitHub Releases:
    1. **`eris-pack-<lang>-core.zip` (~12–22 MB):** `eris-pack.json`, `master.json`, `master_tables.json` (if non-empty), `const_text.json`, `ui_paths.json`, `story.json`, `stories/` + `stories/index.json`, `text_settings.json`, verified Unity 6000 `fonts/`, and data `bundles/` (`storydata_movie_*`, `lipsyncothers_*`), plus `pack-checksums.json`.
    2. **`eris-pack-<lang>-textures.zip` (~330–380 MB, optional tier):** `textures/Atlas/` (normalized JSONs + clean PNGs) and `textures/Texture2D/` (clean PNGs/JPGs, zero `[HASH]` duplicates, zero `.psd`).
  - **Why this wins on Android:** Phase 3 Patcher checks updates with one 3 KB fetch, installs/updates text/story/font fixes in seconds (~15 MB), and lets users opt in to the ~350 MB texture pack (updating textures only when `tiers.textures.sha256` actually changes!).
  - **Incremental vs Full Releases:** Full-per-tier ZIPs with independent tier SHA-256 hashes give 90% of incremental-update bandwidth savings (text updates skip textures completely!) with **zero delta-chain corruption risk** on mobile filesystems.

### 4.2 `stories/index.json` vs Recursive Filename Scan
- **Recommendation — Always emit `stories/index.json`:**
  - `TranslationStore::IndexStoriesDirectory()` checks `stories/index.json` first and only falls back to `recursive_directory_iterator` if missing.
  - On Android 13–17 FUSE (`/sdcard/Android/media/...`), walking 2,500+ nested files under `stories/<Group>/<Chapter>/` costs seconds of cold-boot I/O; reading one `stories/index.json` (~120 KB) takes `<5 ms`.

### 4.3 `RedirectedResources/` `.unity3d` Bundles: Extract vs Passthrough
- **Recommendation — Hybrid (Safest & Highest Feature Parity):**
  - **`storydata_<id>.unity3d` (2,368+ files):** **Extract to native `translations/stories/<Group>/<Chapter>/storytimeline_<id>.json`** (with `trans_name`/`trans_text` schema + optional JP `name`/`text` alignment from `dumped_stories/`). Avoids asking Unity 6000 to deserialize 2,368 Unity `2018.4.36f1` bundles and gives full `StoryHook` backlog, font styling, `{0}` player-name, and CJK provenance support. (Provide opt-in `--passthrough-story-bundles` flag only for testing.)
  - **`storydata_movie_*.unity3d` (125 files) & `lipsyncothers_*.unity3d` (270 files):** **Pass through directly into `translations/bundles/`** for `BundleHook` swap (`crc = 0`). `liberis.so` intentionally relies on native AssetBundle swap for cutscene subtitles and lipsyncs rather than a custom JSON overlay renderer.
  - **Deterministic Deduplication:** `lipsync_love/` and `lipsync_love_Partial/` share 48 colliding filenames; compiler enforces deterministic precedence (`full` > `partial`, non-legacy > `Legacy_Global`, `Font/Manual/KururuX/storydata_*` routed to story extraction only).

### 4.4 `Texture/` & `Other/Alpha/` Handling
- **Recommendation:**
  - Package `Other/atlases/` into `textures/Atlas/` (converting `"mSprites"` → `"sprites"` with explicit border keys) and `Texture/` into `textures/Texture2D/` (stripping `[HASH]` suffixes, skipping `.psd`/`.rar`/`.bak`).
  - **Exclude `Other/Alpha/` by default** (59 MB of PC XUnity alpha-mask helper PNGs not loaded directly by `TextureManager`), behind an opt-in `--include-alpha-dir` flag if ever needed.
  - Resolve the ~338 clean-stem collisions deterministically (`Other/atlases/` wins for Atlas assets; for `Texture2D`, explicit precedence + warning summary in `build-report.json`; never overwrite randomly via `os.walk` order).
  - Do **not** transcode PNG → WebP (Unity's `ImageConversion.LoadImage` only natively decodes PNG and JPG).

---

## 5. Open Questions (Owner Confirmation Requested Before Implementation)

> [!IMPORTANT]
> Please confirm or adjust these 5 points (recommended defaults are listed first):
>
> 1. **Official English Pack Release Repo & Tiering:** Approve tiered GitHub Release ZIPs (`core` ~15 MB + optional `textures` ~350 MB + standalone `eris-pack.json`)? And where should Pack CI publish official English releases: **(A) Dedicated public repo (e.g. `ImaterialC/Eris-Packs`)**, **(B) Releases on `ImaterialC/PriconneRe-TL`**, or **(C) Private CI artifacts inside `ImaterialC/Eris` only for now**?
> 2. **`RedirectedResources/` Split Strategy:** Confirm **extracting** `storydata_<id>.unity3d` → `translations/stories/*.json` while **passing through** `storydata_movie_*.unity3d` and `lipsyncothers_*.unity3d` → `translations/bundles/`?
> 3. **JP Dump Inputs in Pack CI:** Confirm keeping `compiler/` offline-first by default, with Pack CI opting in to `--fetch-master-db` (configurable URL, default `Expugn/priconne-database` `master_jp.db`) and optional `--dumps-dir` / cached dump artifact for `const_text` & `ui_paths`? (Or do you prefer maintaining a versioned JP dumps archive?)
> 4. **`Other/Alpha/` Exclusion:** Confirm excluding `Other/Alpha/` (59 MB PC alpha-mask helpers) by default from `textures/Texture2D/`?
> 5. **Credits & `Version.txt` Handling:** Confirm preserving `Caution Splash screen.txt` verbatim (zero credit-stripping) and surfacing upstream team/translator credits in `eris-pack.json`, while omitting XUnity regex-only `Version.txt` from runtime dictionaries unless matched against a concrete dumped version string?

---

## 6. Proposed Changes (Planned for Implementation After Approval)

> **Planning Mode Note:** No files in `ImaterialC/Eris` have been modified during planning. The layout below will be implemented upon plan approval.

### Component 1 — Open Multi-Language Pack Specification (`docs/specs/`)

#### [NEW] `docs/specs/translation-pack-format.md`
Canonical English specification (Format Version `1`) covering:
- **On-Device Directory Contract (`<ErisDir>/translations/`):** Exact layout consumed by `liberis.so` (`eris-pack.json`, `master.json`, `master_tables.json`, `const_text.json`, `ui_paths.json`, `story.json`, `stories/index.json`, `stories/<Group>/<Chapter>/storytimeline_<id>.json`, `text_settings.json`, `fonts/*.unity3d`, `bundles/`, `movies/`, `audio/`, `textures/Atlas/`, `textures/Texture2D/`).
- **Canonical `eris-pack.json` Schema (Multi-Language & Multi-Repo Ready):**
  ```json
  {
    "schema_version": 1,
    "id": "imaterialc-priconne-en",
    "name": "PriconneRe-TL (English)",
    "language": "en",
    "language_name": "English",
    "version": "2026.12.25+1ecc839",
    "author": "ImaterialC / PriconneRe-TL Team",
    "license": "MIT",
    "credits": [
      "ImaterialC/PriconneRe-TL translators & contributors"
    ],
    "upstream_repo": "https://github.com/ImaterialC/PriconneRe-TL",
    "upstream_commit": "1ecc83975252d519175763e91024e19f46c99586",
    "min_runtime_version": "0.1.0",
    "target_game": {
      "package": "jp.co.cygames.princessconnectredive",
      "unity_major": 6000
    },
    "generated_at": "2026-12-25T12:00:00Z",
    "counts": {
      "master_tables": 0,
      "master_entries": 0,
      "const_text": 0,
      "ui_paths": 0,
      "story_dict": 0,
      "stories": 0,
      "text_settings": 0,
      "fonts": 2,
      "bundles": 0,
      "atlas_pngs": 0,
      "atlas_jsons": 0,
      "texture2d": 0
    },
    "tiers": {
      "core": {
        "archive": "eris-pack-en-core.zip",
        "size_bytes": 0,
        "sha256": "...",
        "required": true
      },
      "textures": {
        "archive": "eris-pack-en-textures.zip",
        "size_bytes": 0,
        "sha256": "...",
        "required": false
      }
    }
  }
  ```
- **JSON Schema Contracts for Every File:** Documents exact fields, escaping rules (`\n`, `{0}` player-name normalization), collation exclusions, `trans_name`/`trans_text` story schema, `"sprites"` atlas schema with explicit border keys, `text_settings.json` wildcard semantics (and the `overflow` omission rule), and `UnityFS` font vs data bundle compatibility boundaries.
- **Multi-Repo Discovery Protocol (for Phase 3 Patcher):** How any third-party translation branch (e.g. `zh-CN`, `ko`, `id`, `es`, `ru`) publishes a GitHub Release containing `eris-pack.json` + tier ZIPs so users simply paste `https://github.com/<owner>/<repo>` into `dev.imaterial.cornelia.eris`.

#### [NEW] `docs/specs/eris-pack.schema.json`
Machine-readable JSON Schema (Draft 2020-12) for validating `eris-pack.json` in CI and third-party translator repos.

---

### Component 2 — Clean-Sheet Python Compiler (`compiler/`)

```text
compiler/
├── pyproject.toml                   # Python >=3.10, dependencies (UnityPy, Pillow; dev: pytest, jsonschema), console script `eris-compile`
├── README.md                        # Concise CLI usage & translator guide (multi-language pack creation)
├── data/
│   ├── master_queries.json          # 1,000 de-obfuscation queries (v1_<sha256>, column order, is_composite_pk)
│   └── baseline_master_tables.json  # 1,000 hashes baked into liberis.so (used to compute minimal master_tables.json overlay)
├── profiles/
│   └── priconne-retl-en.json        # Default profile metadata for ImaterialC/PriconneRe-TL (other languages add their own profile!)
├── eris_compiler/
│   ├── __init__.py
│   ├── cli.py                       # Clean subcommands: `build`, `extract-master`, `extract-const-text`, `extract-stories`, `validate-pack`
│   ├── config.py                    # PackProfile & BuildOptions dataclasses (zero hardcoded user paths)
│   ├── unityfs.py                   # Pure-Python 128-byte UnityFS header parser (mirrors runtime/src/core/text_utils.cpp 1:1)
│   ├── guards.py                    # Placeholder parity, backreference rejection, collation/kana row guards, dynamic UI path filter
│   ├── xunity_parser.py             # XUnity Text/*.txt, r:/sr: regexes, recursive *.resizer.txt & *.font.txt (ZERO credit-stripping)
│   ├── story_binary.py              # Priconne binary story command decoder (TITLE/PRINT/CHOICE/TOUCH) -> Eris trans_name/trans_text schema
│   ├── extractors/
│   │   ├── master_db.py             # SQLite master_jp.db -> dumped_master.json + delta master_tables.json
│   │   ├── const_text.py            # consttext_consttext.unity3d -> dumped_const_text.json
│   │   └── cache_stories.py         # Optional local PC cache story extractor (offline utility)
│   ├── builders/
│   │   ├── master_builder.py        # Matches dumped_master.json -> master.json + master_tables.json
│   │   ├── const_text_builder.py    # Matches dumped_const_text.json -> const_text.json
│   │   ├── story_builder.py         # Compiles RedirectedResources/storydata_* + dumped_stories -> stories/ + stories/index.json + story.json
│   │   ├── ui_builder.py            # Compiles ui_paths.json + text_settings.json (omitting unset overflow!)
│   │   ├── font_builder.py          # Audits Font/*.unity3d headers vs Unity 6000; excludes legacy v6/2018 & non-Font bundles
│   │   ├── bundle_builder.py        # Deduplicates & stages storydata_movie_* & lipsyncothers_* -> bundles/
│   │   └── texture_builder.py       # Normalizes Other/atlases/*.json ("mSprites"->"sprites"), strips [HASH], deduplicates, skips .psd/.bak
│   ├── packager.py                  # Writes deterministic eris-pack.json, pack-checksums.json, build-report.json, and tiered ZIPs
│   └── validator.py                 # Standalone pack verifier (JSON syntax, schema checks, UnityFS font audit, story index integrity, SHA-256)
└── tests/
    ├── test_unityfs_and_fonts.py    # UnityFS v8/6000 pass, v6/2018 skip, misplaced storydata_* under Font/Manual rejected
    ├── test_xunity_and_credits.py   # Verifies Caution Splash screen credits preserved, *.font.txt & nested *.resizer.txt parsed, regex backrefs blocked
    ├── test_story_and_atlas.py      # Verifies trans_name/trans_text schema, stories/index.json, "mSprites"->"sprites" conversion, explicit border keys
    └── test_packager_and_validate.py# End-to-end synthetic corpus -> build -> tiered ZIPs -> validator pass
```

**Data Flow Pipeline:**

```mermaid
flowchart LR
    subgraph Inputs["Inputs (Offline-First)"]
        RETL["Translation Repo<br/>(PriconneRe-TL or any lang)"]
        MDB["master_jp.db<br/>(local or CI opt-in fetch)"]
        DUMPS["Optional JP Dumps<br/>(const_text, ui_paths, stories)"]
        PROF["Pack Profile JSON<br/>(lang, author, credits)"]
    end

    subgraph Compiler["eris_compiler (Python 3.10+)"]
        PARSE["XUnity Parser<br/>(Zero Credit-Stripping)"]
        GUARDS["Safety Guards<br/>(Placeholders, Backrefs, Collation)"]
        BUILD["Builders<br/>(Master, ConstText, Stories, UI,<br/>Fonts UnityFS Audit, Bundles, Textures)"]
        PKG["Tiered Packager & Validator"]
    end

    subgraph Outputs["Release Artifacts"]
        MANIFEST["eris-pack.json (~3 KB)"]
        CORE["eris-pack-<lang>-core.zip<br/>(JSONs, stories/index.json, Unity6 fonts, bundles)"]
        TEX["eris-pack-<lang>-textures.zip<br/>(Normalized Atlas + clean Texture2D)"]
        REP["build-report.json<br/>(Counts, skipped fonts, collisions, missing)"]
    end

    RETL --> PARSE --> GUARDS --> BUILD
    MDB --> BUILD
    DUMPS --> BUILD
    PROF --> PKG
    BUILD --> PKG
    PKG --> MANIFEST
    PKG --> CORE
    PKG --> TEX
    PKG --> REP
```

---

### Component 3 — Automated GitHub Actions Pack CI (`.github/workflows/`)

#### [NEW] `.github/workflows/pack-ci.yml`
Two clean jobs matching the style and rigor of `.github/workflows/runtime-ci.yml`:
1. **`compiler-unit-tests` (runs on `push` / `pull_request` touching `compiler/**`, `docs/specs/**`, or workflow):**
   - Python 3.12 on `ubuntu-latest`, installs `compiler/[dev]`, runs `pytest`, validates sample `eris-pack.json` against `docs/specs/eris-pack.schema.json`.
2. **`build-en-pack` (runs on `workflow_dispatch`, weekly/daily `schedule`, or manual ref trigger):**
   - Shallow-clones `ImaterialC/PriconneRe-TL` (pinning and recording exact upstream commit SHA).
   - Runs `eris-compile build --profile compiler/profiles/priconne-retl-en.json --retl-dir ... --fetch-master-db --out dist/pack`.
   - Runs `eris-compile validate-pack dist/pack` (strict gate: verifies `eris-pack.json`, `stories/index.json` references, Unity 6000 font headers, zero legacy 2018 fonts, `"sprites"` atlas schema, zero unexpanded `$1` backrefs, and non-zero credit entries preserved).
   - Uploads `eris-pack.json`, `eris-pack-en-core.zip`, `eris-pack-en-textures.zip`, and `build-report.json` as CI artifacts (and optionally publishes to the owner-approved release target repository once confirmed in Open Question #1).

---

## 7. Verification Plan

### Automated Tests (CI & Local)
1. **Compiler Unit Suite:** `pytest compiler/tests -v`
   - Covers `UnityFS` header parsing (Unity `6000.0.62f1` v8 vs `2018.4.30f1` v6 vs malformed bytes).
   - Covers zero credit-stripping (`Caution Splash screen.txt` entries preserved verbatim).
   - Covers `storytimeline_<id>.json` (`trans_name`/`trans_text` + `stories/index.json`) and `Other/atlases/*.json` (`"mSprites"` → `"sprites"` with explicit border fields).
   - Covers `text_settings.json` (`_01.font.txt`, nested `*.resizer.txt`, `.*` → `*`, omitted unset `"overflow"`).
   - Covers placeholder parity, backreference rejection, collation ID guards, and `lipsync_*` collision deduplication.
   - Covers end-to-end synthetic build + `eris-compile validate-pack`.
2. **Cross-Layer C++ ↔ Python Contract Verification:**
   - Feed compiler-generated JSON fixtures (`eris-pack.json`, `master.json`, `master_tables.json`, `const_text.json`, `ui_paths.json`, `stories/index.json`, `storytimeline_*.json`, `text_settings.json`) into `liberis.so`'s existing host CTest loaders (`runtime/tests/`) or a dedicated contract check to prove 100% parse parity between Python emitter and C++17 `yyjson` consumer!
3. **Pack CI Smoke Run:** Trigger `pack-ci.yml` against live `ImaterialC/PriconneRe-TL` and inspect `build-report.json` (verifying `font_base.unity3d` + `font_nunitoextrabold.unity3d` included, `font_nunitobold.unity3d` skipped with warning, `Font/Manual/KururuX/storydata_*` routed out of `fonts/`, 125 movie bundles + deduplicated lipsync bundles staged in `bundles/`, and zero credit lines dropped).

### Manual Verification (Owner)
- Review `build-report.json` collision/skipped-asset summaries on the first full `PriconneRe-TL` pack build.
- Spot-check extracted `storytimeline_*.json` and normalized `textures/Atlas/*.json` samples before Phase 3 Patcher consumes `eris-pack.json`.
