# Implementation Plan — Project Eris Phase 2 (Open Translation Pack Spec, Compiler & Pack CI)

- **Revision:** Rev 2 (2026-12-25 — Lead-authored baseline IP incorporating verified `runtime/` contracts, `PriconneRe-TL` `_01.font.txt`/`Other/` findings, and locked Q1–Q5 defaults; open for Senior AI critique, expansion, and pushback before implementation)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff` — Phase 1 `runtime/` + NDK CI merged & green)
- **Prior Draft:** Rev 1 @ `ImaterialC/A` `71aa563b221b77195ae1b1bd1d2665199acc92b5`
- **Upstream Translation Source:** `ImaterialC/PriconneRe-TL` (`1ecc83975252d519175763e91024e19f46c99586`, `_01.font.txt` inspected at `b4bf9935`)
- **Governance:** `docs/architecture/adr-001-core-decisions.md`, `docs/architecture/adoption-roadmap.md`, `docs/architecture/runtime-design.md`, `docs/research/apk-327-inventory.md`

---

## 1. Goal & Scope

Deliver **Phase 2 of Project Eris** across three decoupled, owner-controlled components:

1. **Open Multi-Language Pack Specification (`docs/specs/translation-pack-format.md` + `docs/specs/eris-pack.schema.json`):** A deterministic, language-agnostic pack format aligned 1:1 with `liberis.so` so *any* fan-translation repository in *any* language (Latin, Cyrillic, Korean, Thai, Simplified/Traditional Chinese, etc.) can publish Eris-compatible packs consumed by Phase 3's Android Patcher (`dev.imaterial.cornelia.eris`).
2. **Clean-Sheet Python Compiler (`compiler/` → `eris_compiler` / `eris-compile`):** An offline-first Python 3.10+ compiler converting `ImaterialC/PriconneRe-TL` (and similarly structured XUnity.AutoTranslator repos) into tiered, zero-regex native Eris packs with **zero credit-stripping**, strict Unity 6000 font auditing, hybrid `RedirectedResources/` handling, and deterministic build reporting.
3. **Automated GitHub Actions Pack CI (`.github/workflows/pack-ci.yml`):** Automated compiler unit tests, cross-layer Python↔C++ contract verification, live `PriconneRe-TL` pack compilation, strict `validate-pack` gating, and modular artifact publishing.

---

## 2. Locked Design Decisions (Baseline Defaults)

| Decision | Baseline Choice (Open to Pushback Only on Technical Flaws) |
| :--- | :--- |
| **Q1 — Pack Distribution & CI Target** | **Tiered ZIPs + Standalone `eris-pack.json` (~3 KB):** `eris-pack-<lang>-core.zip` (JSONs, `stories/index.json`, Unity 6000 fonts, data bundles) + optional `eris-pack-<lang>-textures.zip` (normalized Atlas + clean Texture2D). Publish to **private CI artifacts in `ImaterialC/Eris`** for now, keeping the publish target cleanly configurable for future public GitHub Releases (`ImaterialC/Eris-Packs` or `ImaterialC/PriconneRe-TL`). |
| **Q2 — `RedirectedResources/` Strategy** | **Hybrid:** Extract `storydata_<id>.unity3d` → `translations/stories/<Group>/<Chapter>/storytimeline_<id>.json` (full `StoryHook` backlog, font styling, `{0}`, CJK provenance, zero Unity 2018 deserialization risk); passthrough `storydata_movie_*.unity3d` & deduplicated `lipsyncothers_*.unity3d` → `translations/bundles/` for native `BundleHook` swap (`crc = 0`). |
| **Q3 — Offline-First & JP Dumps** | `compiler/` is **offline-first by default** (explicit `--master-db` / `--dumps-dir`). External fetches (`--fetch-master-db`, `--fetch-const-text`) are strictly opt-in flags used by CI or manual runs. |
| **Q4 — `Other/Alpha/` (59 MB)** | **Excluded by default** from `textures/Texture2D/` (PC XUnity alpha-mask helpers not consumed by `TextureManager`), with optional `--include-alpha-dir` escape hatch. |
| **Q5 — Ownership, Credits & `Version.txt`** | **Zero credit-stripping:** Preserve `Caution Splash screen.txt` and all `PriconneRe-TL` credits verbatim; expose structured credits in `eris-pack.json`. Skip unmatched regex-only `Version.txt` entries. |

---

## 3. Verified Runtime-to-Compiler Contract Invariants (Must Not Regress)

Directly verified against `ImaterialC/Eris@951a2fd5` (`runtime/src/data/*`, `runtime/src/unity/*`, `runtime/src/hooks/*`) and `ImaterialC/PriconneRe-TL`:

### 3.1 Verified `Archive/DaringTact-Tools-main/` Defects Eliminated
1. **Story Timeline Schema (`translation_store.cpp`):** `liberis.so` reads `name`/`text` as original JP and **`trans_name`/`trans_text`** as translated output (`GetActiveStoryBlock()` returns `false` if both `trans_*` fields are empty). Compiler MUST emit `trans_name`/`trans_text` (+ optional JP `name`/`text` + `choice_data_list`).
2. **Empty `"overflow": ""` Trap (`text_settings.cpp`):** `ParseOverflowValue("")` falls through to `strtol("") == 0` (`ShrinkContent`) with `hasOverflow = true`. Compiler MUST **omit** unset `"overflow"` keys.
3. **Atlas JSON Root & Border Keys (`texture_manager.cpp`):** `PriconneRe-TL/Other/atlases/*.json` uses `"mSprites"`, while `TextureManager` reads **`"sprites"`**. Compiler MUST rewrite `"mSprites"` → `"sprites"` and emit explicit named border fields (`borderLeft`, `borderRight`, `borderTop`, `borderBottom`) to eliminate `[L,B,R,T]` vs `[L,T,R,B]` ambiguity.
4. **Font Safety & Misplaced Bundles (`Font/`):** `PriconneRe-TL/Font/` contains 2 compatible Unity 6000 fonts (`font_base.unity3d`, `font_nunitoextrabold.unity3d` — `UnityFS` v8, `6000.0.62f1`), 1 legacy Unity 2018 font (`font_nunitobold.unity3d` — `UnityFS` v6, `2018.4.30f1`, crash risk), and 4 story bundles (`Font/Manual/KururuX/storydata_141900{1..4}.unity3d`). Compiler MUST validate `UnityFS` headers + verify Unity `Font` asset type, exclude legacy major-version fonts, and route `storydata_*` strictly to story extraction (never `fonts/`).
5. **2× Texture Bloat & Source Pollution:** Strip `[HASH]` suffixes, never emit duplicate copies, skip `.psd`/`.rar`/`.bak`, never transcode PNG → WebP (`ImageConversion.LoadImage` supports PNG/JPG only), and resolve clean-stem collisions deterministically (`Other/atlases/` wins for Atlas; explicit deterministic precedence + `build-report.json` summary for `Texture2D`).
6. **Zero Hardcoded Paths / Third-Party Push Targets / Hardcoded Count Asserts:** Drop `git@github.com:HachiFridge/DaringTact-tl.git`, `/home/kitfox/...`, and `assert len(all_movie_files) >= 400`.

### 3.2 Four Newly Hardened Contract Gaps (Rev 2 Resolutions)

1. **`_01.font.txt` & `*.resizer.txt` Path Normalization + Multi-Segment `.*` Wildcards (VERIFIED in `PriconneRe-TL@b4bf9935`):**
   - Verified raw lines in `src/BepInEx/Translation/en/Text/_01.font.txt`:
     - `/_Game(Clone)/UI Root/ViewsArea/PartsFooter(Clone)/SlideBottom/ButtonUnit/.*/Label=font_nunitoextrabold`
     - `/_Game(Clone)/UI Root/ViewsArea/PartsFooter(Clone)/SlideBottom/.*/Label=font_nunitoextrabold` (note: `ButtonHome/Normal` spans **2 segments** between `SlideBottom` and `Label`!)
   - **Mismatch with `runtime/src/data/text_settings.cpp`:** `ComputeHierarchyPath()` strips `(Clone)` and emits **no leading `/`**, and `WildcardPathMatches()` enforces exact segment count (`patSegs.size() == pathSegs.size()`) with whole-segment `*` only. Converting multi-segment `.*` to `*` would silently fail to match `SlideBottom/ButtonQuest/Normal/Label`.
   - **Proposed Resolution (Evaluate in Review):**
     - Compiler ALWAYS strips leading `/` and `(Clone)` / ` (Clone)` suffixes from hierarchy keys and converts single-segment regexes cleanly.
     - For multi-segment `.*` (like `SlideBottom/.*/Label`), **Option A (Recommended):** Add minimal `**` multi-segment wildcard support (~15 lines) to `runtime/src/data/text_settings.cpp` + 1 host CTest case so compiler maps `.*` → `**` cleanly without fragile path guessing. **Option B:** Keep `runtime/` untouched in Phase 2, expand known `PartsFooter`/`ViewHome` 1–2 segment depths in compiler, and report any unrepresentable regex rules in `build-report.json`.
2. **`FontManager::GetFont()` Exact Case-Sensitive Font Identifier (VERIFIED in `runtime/src/unity/font_manager.cpp`):**
   - `_01.font.txt` writes `=font_nunitoextrabold` (stem without `.unity3d`). `FontManager::GetFont()` indexes strictly by Unity `Font` `m_Name` and exact `.unity3d` filename (`font_nunitoextrabold.unity3d`), case-sensitively.
   - **Resolution:** During `font_builder`, build an audited symbol table mapping `{stem_lower, filename_lower, unity_font_m_name_lower}` → canonical exact filename (e.g., `font_nunitoextrabold.unity3d`). `ui_builder` resolves every `"font"` value in `text_settings.json` through this table; any reference to a skipped legacy font (e.g., `font_nunitobold`) or missing font is warned and omitted/fallback-mapped in `build-report.json` rather than silently failing at runtime.
3. **`const_text.json` & `ui_paths.json` Coverage in Pack CI (Including `Other/text_id.txt`):**
   - `ConstText` drives the majority of UI menu labels. A CI build that only runs `--fetch-master-db` would emit an empty `const_text.json` (`0` entries).
   - **Resolution:**
     - Support `--const-text-bundle` / `--dumps-dir` for offline extraction and opt-in `--fetch-const-text` in Pack CI (inspecting how `consttext_consttext.unity3d` or a pre-dumped `dumped_const_text.json` can be fetched reliably without fragile scraping; document exact `UNVERIFIED` CDN/source fallback clearly).
     - Also inspect `src/BepInEx/Translation/en/Other/text_id.txt` (verified enum-name overrides such as `CLEAR=Clear`, `TALENT_QUEST=Talent Quest`) so they apply cleanly when a ConstText enum-to-ID map is present.
4. **Tier ZIP Root Layout & `stories/index.json` Relative-Path Contract:**
   - **ZIP Extraction Root:** Both `eris-pack-<lang>-core.zip` and `eris-pack-<lang>-textures.zip` MUST extract **directly into `<ErisDir>/translations/`** (top-level archive entries: `eris-pack.json`, `master.json`, `const_text.json`, `ui_paths.json`, `story.json`, `stories/index.json`, `stories/<Group>/<Chapter>/storytimeline_<id>.json`, `text_settings.json`, `fonts/<name>.unity3d`, `bundles/<name>.unity3d`, `textures/Atlas/...`, `textures/Texture2D/...` — **no** wrapping `translations/` prefix).
   - **`stories/index.json` Contract:** JSON object mapping stringified positive integer `story_id` → POSIX path **relative to `translations/stories/`** (e.g., `"100101001": "Main/storytimeline_100101001.json"`), matching `TranslationStore::LoadStoryIndexJson()` (`storiesDir + "/" + relPath`).

---

## 4. Proposed Architecture & Deliverables

### 4.1 Open Pack Specification (`docs/specs/`)
- `[NEW] docs/specs/translation-pack-format.md`: Canonical English spec (Schema v1) covering on-device layout, `eris-pack.json` manifest (language code, display name, credits, `upstream_repo`, `upstream_commit`, `min_runtime_version`, `target_game`, `counts`, `tiers.{core,textures}` with `archive`/`size_bytes`/`sha256`/`required`), per-file JSON contracts, `UnityFS` font vs data bundle boundaries, and the multi-repo GitHub Release discovery protocol for Phase 3's Patcher.
- `[NEW] docs/specs/eris-pack.schema.json`: Draft 2020-12 JSON Schema for automated CI & third-party pack validation.

### 4.2 Clean-Sheet Python Compiler (`compiler/`)
```text
compiler/
├── pyproject.toml                   # Python >=3.10 (UnityPy, Pillow; dev: pytest, jsonschema), entry `eris-compile`
├── README.md                        # CLI usage & multi-language translator pack guide
├── data/
│   ├── master_queries.json          # 1,000 de-obfuscation queries (v1_<sha256>, column order, is_composite_pk)
│   └── baseline_master_tables.json  # 1,000 hashes baked into liberis.so (computes minimal master_tables.json delta)
├── profiles/
│   └── priconne-retl-en.json        # Official ImaterialC/PriconneRe-TL English profile (other languages add profiles)
├── eris_compiler/
│   ├── __init__.py
│   ├── cli.py                       # `build`, `extract-master`, `extract-const-text`, `extract-stories`, `validate-pack`
│   ├── config.py                    # PackProfile & BuildOptions dataclasses
│   ├── unityfs.py                   # Pure-Python 128-byte UnityFS header parser (mirrors runtime/src/core/text_utils.cpp)
│   ├── guards.py                    # Placeholder parity, backref rejection, collation/kana row guards, dynamic UI filter
│   ├── xunity_parser.py             # Text/*.txt, r:/sr:, recursive *.resizer.txt & *.font.txt, Other/text_id.txt (ZERO credit-stripping)
│   ├── story_binary.py              # Priconne binary story bytecode decoder -> trans_name/trans_text schema
│   ├── extractors/                  # master_db.py, const_text.py, cache_stories.py
│   ├── builders/                    # master, const_text, story, ui, font, bundle, texture builders
│   ├── packager.py                  # Deterministic eris-pack.json, pack-checksums.json, build-report.json, tiered ZIPs
│   └── validator.py                 # Standalone strict verifier (JSON, schema, UnityFS font audit, story index, SHA-256)
└── tests/                           # Lean unit suite (3–4 focused files + cross-layer C++ contract verification)
```

### 4.3 Automated Pack CI (`.github/workflows/pack-ci.yml`)
1. **`compiler-unit-tests` (PR/push on `compiler/**`, `docs/specs/**`, workflow):** Python 3.12, `pytest`, JSON Schema check, plus a lightweight cross-layer check feeding compiler-generated fixture JSONs into `runtime/`'s host C++ `eris_core` parser (catching any Python↔C++ drift automatically).
2. **`build-en-pack` (`workflow_dispatch` + optional scheduled run):** Shallow-clones `ImaterialC/PriconneRe-TL`, runs `eris-compile build` with opt-in DB/ConstText fetch, runs strict `eris-compile validate-pack`, and uploads `eris-pack.json`, `eris-pack-en-core.zip`, `eris-pack-en-textures.zip`, and `build-report.json` as private CI artifacts.

---

## 5. Open Design Points Specifically Inviting Senior AI Critique & Pushback

Before Phase 2 execution begins, we explicitly invite critical evaluation, alternatives, and pushback on these points:
1. **Multi-segment `.*` in `_01.font.txt` / `*.resizer.txt`:** Should we add a small `**` matcher to `runtime/src/data/text_settings.cpp` (Option A) or handle expansion strictly inside `compiler/` (Option B)? Are there other regex patterns in `PriconneRe-TL`'s `_01.resizer.txt` / `_02.resizer.txt` / nested resizers that break either approach?
2. **`const_text` Sourcing Reliability in Pack CI:** What is the cleanest, lowest-fragility way to obtain `dumped_const_text.json` / `consttext_consttext.unity3d` in CI without inheriting DaringTact's brittle `redive.estertion.win` scraping? (For example: inspecting `Archive/DaringTact-Tools-main` vs CDN manifest vs checking whether an optional repo/release seed dump is cleaner.)
3. **Mobile Footprint & Scope Pruning:** Check whether `story.json` fallback dictionary size, `Texture/` ~338 clean-stem collisions, or `UnityPy` dependency weight in CI have any hidden edge cases or simpler designs.
4. **Lean Verification Scope:** Confirm the minimal test set (compiler unit tests + real `PriconneRe-TL` smoke build + C++↔Python contract parity) that proves real-program correctness without test bloat.
