# Detailed Implementation Plan (Execution Blueprint) — Project Eris Phase 2

- **Revision:** Rev 4 (2026-12-25 — Execution-ready, zero-ambiguity blueprint for coding agents; hardens Rev 3 `668eceac` with exact C++ diffs, exact Python module APIs, verified edge-case rules, and CI contract hooks)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff`)
- **Feature Branch:** `feat/phase2-compiler` (branched from `main` @ `951a2fd5`; **never push directly to `main`**; **never modify `Archive/` or `Apk/`**)
- **Read-Only References:** `Archive/DaringTact-Tools-main/`, `ImaterialC/PriconneRe-TL` (`1ecc83975252d519175763e91024e19f46c99586`)
- **Governance:** `docs/architecture/adr-001-core-decisions.md`, `docs/architecture/adoption-roadmap.md`, `docs/architecture/runtime-design.md`, `docs/research/apk-327-inventory.md`

---

## 1. Goal & Non-Negotiable Guardrails

Implement Phase 2 of Project Eris end-to-end across four components:
1. **Component 1 (`runtime/`):** Surgical ~35-line contract hardening (`**` multi-segment wildcards + specificity rule composition in `text_settings.{h,cpp}`, `ui_paths["*"]` fallback in `translation_store.cpp`, plus extended `test_translation_store.cpp` with `ERIS_CONTRACT_FIXTURE_DIR` cross-layer contract hook).
2. **Component 2 (`docs/specs/` + `docs/README.md`):** Open multi-language pack spec (`docs/specs/translation-pack-format.md`) and Draft 2020-12 JSON Schema (`docs/specs/eris-pack.schema.json`), indexed in `docs/README.md`.
3. **Component 3 (`compiler/`):** Clean-sheet Python 3.10+ package (`eris_compiler` / CLI `eris-compile`) with 4 lean `pytest` files and zero TODO stubs.
4. **Component 4 (`.github/workflows/pack-ci.yml`):** Automated Pack CI running compiler unit tests, cross-layer C++↔Python contract verification, live `PriconneRe-TL` pack build, strict `validate-pack`, and private CI artifact upload.

> [!CAUTION]
> **Anti-Hallucination & Safety Rules for the Coding Agent (Strictly Enforce Every Item):**
> - **Zero credit-stripping:** NEVER filter `"Priconne TL Team"`, `"Cornelia"`, `"Shinkirou"`, `"Nonstopmop"`, `"Re:TL"`, or `Caution Splash screen.txt`.
> - **Exact `liberis.so` JSON contracts:**
>   - `storytimeline_<id>.json` MUST use **`trans_name`** and **`trans_text`** (NOT `orig_name`/`orig_text`).
>   - `text_settings.json` MUST **omit** `"overflow"` whenever unset (NEVER emit `"overflow": ""`, which `strtol` parses as `0` = `ShrinkContent`).
>   - `textures/Atlas/*.json` MUST use root key **`"sprites"`** (converting `"mSprites"`) and explicit named border keys (`borderLeft`, `borderRight`, `borderTop`, `borderBottom`) — NEVER `"border": [...]`.
>   - `fonts/` MUST include ONLY `UnityFS` major version `6000` bundles verified to contain a Unity `Font` asset (`font_base.unity3d`, `font_nunitoextrabold.unity3d`), skipping `font_nunitobold.unity3d` (`2018.4.30f1` v6) and routing `Font/Manual/KururuX/storydata_*.unity3d` to story extraction (never `fonts/`).
> - **ZIP root layout:** Both `eris-pack-<lang>-core.zip` and `eris-pack-<lang>-textures.zip` extract **directly into `<ErisDir>/translations/`** (top-level entries `eris-pack.json`, `master.json`, `fonts/...`, `textures/...` — **NO** leading `translations/` wrapper directory).
> - **Verified `master_queries.json` parity:** `Archive/DaringTact-Tools-main/core/master_queries.json` has **1,000** entries matching `runtime/src/il2cpp/master_tables.inl` (`1,000` entries, **0** differences). Copy it verbatim to `compiler/data/master_queries.json` as the single source of truth.
> - **Zero hardcoded developer paths or third-party push targets** (no `/home/kitfox/...`, no `HachiFridge/DaringTact-tl`, no `assert >= 400`).

---

## 2. Proposed Changes (Exact Blueprint by Component)

### Component 1 — Surgical Runtime Contract Hardening (`runtime/`)

#### [MODIFY] `runtime/src/data/text_settings.h`
Add `PatternKind` to `TextSettings::Entry` so `GetSetting()` can merge rules in strict specificity order (`global` → `**` → `*` → exact):

```cpp
    enum class PatternKind : uint8_t {
        Exact = 0,
        SingleWildcard = 1,
        MultiWildcard = 2,
    };

    struct Entry {
        std::string pattern;
        PatternKind kind = PatternKind::Exact;
        TextSetting setting;
    };
```

#### [MODIFY] `runtime/src/data/text_settings.cpp`
1. **Replace `WildcardPathMatches` with exact non-recursive two-pointer `**` / `*` matcher (handles 0-or-more segments for `**` and exactly-1 segment for `*`):**
```cpp
bool WildcardPathMatches(std::string_view pattern, std::string_view path) {
    if (pattern == "*" || pattern == "**" || pattern == path) return true;
    const auto patSegs = SplitSegments(pattern);
    const auto pathSegs = SplitSegments(path);

    size_t pi = 0;
    size_t si = 0;
    size_t starPi = std::string_view::npos;
    size_t starSi = 0;

    while (si < pathSegs.size()) {
        if (pi < patSegs.size() && patSegs[pi] == "**") {
            starPi = pi++;
            starSi = si;
        } else if (pi < patSegs.size() && (patSegs[pi] == "*" || patSegs[pi] == pathSegs[si])) {
            ++pi;
            ++si;
        } else if (starPi != std::string_view::npos) {
            pi = starPi + 1;
            si = ++starSi;
        } else {
            return false;
        }
    }
    while (pi < patSegs.size() && patSegs[pi] == "**") {
        ++pi;
    }
    return pi == patSegs.size();
}
```
2. **Classify `Entry::kind` in `TextSettings::LoadFromJson`:**
```cpp
        if (keyStr == "global" || keyStr == "*") {
            global_ = std::move(setting);
            hasGlobal_ = true;
        } else {
            Entry e;
            const auto segs = SplitSegments(keyStr);
            bool hasMulti = false;
            bool hasSingle = false;
            for (const auto seg : segs) {
                if (seg == "**") hasMulti = true;
                else if (seg == "*") hasSingle = true;
            }
            if (hasMulti) e.kind = PatternKind::MultiWildcard;
            else if (hasSingle || keyStr.find('*') != std::string::npos) e.kind = PatternKind::SingleWildcard;
            else e.kind = PatternKind::Exact;
            e.pattern = std::move(keyStr);
            e.setting = std::move(setting);
            entries_.push_back(std::move(e));
        }
```
3. **Fix `TextSettings::GetSetting` specificity composition (`global` → `**` → `*` → exact):**
```cpp
bool TextSettings::GetSetting(std::string_view hierarchyPath, TextSetting& outSetting) const {
    bool found = false;
    if (hasGlobal_) {
        outSetting = global_;
        found = true;
    } else {
        outSetting = TextSetting{};
    }

    if (hierarchyPath.empty()) return found;

    for (const auto& entry : entries_) {
        if (entry.kind == PatternKind::MultiWildcard && WildcardPathMatches(entry.pattern, hierarchyPath)) {
            OverlaySetting(entry.setting, outSetting);
            found = true;
        }
    }
    for (const auto& entry : entries_) {
        if (entry.kind == PatternKind::SingleWildcard && WildcardPathMatches(entry.pattern, hierarchyPath)) {
            OverlaySetting(entry.setting, outSetting);
            found = true;
        }
    }
    for (const auto& entry : entries_) {
        if (entry.kind == PatternKind::Exact && entry.pattern == hierarchyPath) {
            OverlaySetting(entry.setting, outSetting);
            found = true;
        }
    }
    return found;
}
```

#### [MODIFY] `runtime/src/data/translation_store.cpp`
Add `"*"` global UI fallback to `TranslationStore::TranslateUIPath` (explicitly matching `origJp` only inside `"*"`, never matching empty default key `""`):
```cpp
bool TranslationStore::TranslateUIPath(const std::string& hierarchyPath,
                                       const std::string& origJp,
                                       std::string& outTranslated) const {
    if (hierarchyPath.empty() && origJp.empty()) return false;
    std::shared_lock<std::shared_mutex> lock(mutex_);

    if (!hierarchyPath.empty()) {
        auto pIt = uiPaths_.find(hierarchyPath);
        if (pIt != uiPaths_.end()) {
            if (!origJp.empty()) {
                auto jIt = pIt->second.find(origJp);
                if (jIt != pIt->second.end() && !jIt->second.empty()) {
                    outTranslated = jIt->second;
                    return true;
                }
            }
            auto dIt = pIt->second.find("");
            if (dIt != pIt->second.end() && !dIt->second.empty()) {
                outTranslated = dIt->second;
                return true;
            }
        }
    }

    // Global wildcard "*" UI fallback (strictly keyed by origJp; never default "").
    if (!origJp.empty()) {
        auto wIt = uiPaths_.find("*");
        if (wIt != uiPaths_.end()) {
            auto jIt = wIt->second.find(origJp);
            if (jIt != wIt->second.end() && !jIt->second.empty()) {
                outTranslated = jIt->second;
                return true;
            }
        }
    }
    return false;
}
```

#### [MODIFY] `runtime/tests/test_translation_store.cpp`
Keep existing tests intact and add:
1. **Unit assertions:**
   - `ui_paths.json` includes `"*": { "■ご注意■": "Priconne TL Team" }` and asserts:
     - `TranslateUIPath("Any/Unknown/Path", u8"■ご注意■", out)` → `true` (`"Priconne TL Team"`).
     - Exact path (`"UI Root/Menu/Title"`) wins over `"*"` when both define the same key.
     - Empty `origJp` (`""`) does NOT match `"*"`.
   - `text_settings.json` includes:
     - `"_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/**/Label": { "font": "font_nunitoextrabold.unity3d" }`
     - `"_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonHome/Normal/Label": { "font_size": 16 }`
     - Asserts `SlideBottom/ButtonHome/Normal/Label` gets **BOTH** `font == "font_nunitoextrabold.unity3d"` (from `**`) AND `fontSize == 16` (from exact) AND `hasOverflow == false` (when `overflow` is omitted)!
     - Asserts `SlideBottom/ButtonQuest/Selected/Label` (2 intermediate segments) and `SlideBottom/Label` (0 intermediate segments) both match `**`.
2. **Optional cross-layer contract check (`ERIS_CONTRACT_FIXTURE_DIR`):**
   - Check `const char* fixtureDir = std::getenv("ERIS_CONTRACT_FIXTURE_DIR");` (`#include <cstdlib>`).
   - When non-null and non-empty, instantiate `TranslationStore contractStore; contractStore.LoadAll(fixtureDir);` and assert:
     - `contractStore.GetPackManifest().loaded && contractStore.GetPackManifest().compatible`
     - `contractStore.MasterEntryCount() > 0`
     - `contractStore.ConstTextCount() > 0`
     - `contractStore.UIPathEntryCount() > 0` (and `TranslateUIPath("Any/Path", u8"■ご注意■", out)` succeeds via `"*"`!)
     - `contractStore.IndexedStoryCount() > 0` + `LoadStoryTimeline(1001001)` + `GetActiveStoryBlock(1001001, 0, trText, trName)` non-empty
     - `contractStore.HasTextSettings()` + `GetTextSetting("_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonHome/Normal/Label", setting)` has `setting.font == "font_nunitoextrabold.unity3d"` and `setting.hasFontSize && !setting.hasOverflow`
     - `contractStore.BundleKeyCount() > 0`

---

### Component 2 — Open Multi-Language Pack Specification (`docs/specs/` + `docs/README.md`)

#### [NEW] `docs/specs/translation-pack-format.md`
Document Schema v1 completely:
- **Section 1:** Design goals (multi-language, multi-repo, zero runtime regex, Unity 6000 font safety, credit preservation).
- **Section 2:** On-device directory tree under `<ErisDir>/translations/` (exact paths consumed by `liberis.so`).
- **Section 3:** `eris-pack.json` manifest specification (every top-level field, runtime-required vs patcher-extended fields, `tiers.{core,textures}` descriptor with `archive`, `size_bytes`, `sha256`, `required`, `file_count`, `checksums_file`, and SemVer `min_runtime_version` compatibility).
- **Section 4:** Per-file JSON & binary asset contracts:
  - `master.json` & optional delta `master_tables.json` (`unit_data` col `2` exclusion).
  - `const_text.json` (6 kana collation IDs + 10 kana row headers exclusion).
  - `ui_paths.json` (normalized hierarchy paths + `"*"` global UI fallback).
  - `stories/index.json` + `stories/<Group>/<Chapter>/storytimeline_<id>.json` (`story_id`, `title`, `text_block_list[].{name, text, trans_name, trans_text, choice_data_list}`).
  - `story.json` (compact single-key fallback dictionary).
  - `text_settings.json` (`global`, `story_dialogue`, `story_name`, exact / `*` / `**` specificity merge order, exact font filename resolution, strict rule to omit unset `"overflow"`).
  - `fonts/*.unity3d` (`UnityFS` major version == `6000`, `Font` asset check).
  - `bundles/` (`storydata_movie_*.unity3d`, `lipsyncothers_*.unity3d`, `BundleHook` `crc = 0`).
  - `textures/Atlas/` (`"sprites"` + explicit `borderLeft/Right/Top/Bottom`) & `textures/Texture2D/` (PNG/JPG only, clean Unity asset stem, no `[HASH]`).
- **Section 5:** Multi-repo GitHub Release discovery & upgrade protocol for Phase 3 Patcher (`dev.imaterial.cornelia.eris`): fetch `eris-pack.json` (~3 KB) → check `min_runtime_version` & compare tier SHA-256 → download only changed/selected tier ZIPs → extract directly into `<ErisDir>/translations/` → verify against `pack-checksums.<tier>.json` → prune files present in previous `pack-checksums.<tier>.json` that are absent in the new one.

#### [NEW] `docs/specs/eris-pack.schema.json`
Draft `2020-12` JSON Schema (`$schema: "https://json-schema.org/draft/2020-12/schema"`):
- `required`: `["schema_version", "id", "name", "language", "version", "author", "min_runtime_version", "generated_at", "counts", "tiers"]`.
- `schema_version`: `const: 1`.
- `language`: BCP-47 pattern `^[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*$`.
- `min_runtime_version`: SemVer pattern `^[0-9]+\.[0-9]+\.[0-9]+$`.
- `tiers.core`: required object (`archive`, `size_bytes` integer >= 0, `sha256` 64-hex string, `required` boolean, `file_count` integer >= 0, `checksums_file` string).
- `tiers.textures`: optional object with same tier schema.
- `counts`: object with non-negative integers (`master_tables`, `master_entries`, `const_text`, `ui_paths`, `ui_path_entries`, `story_dict`, `stories`, `text_settings`, `fonts`, `bundles`, `atlas_pngs`, `atlas_jsons`, `texture2d`).
- `credits`: array of non-empty strings.
- `target_game`: object (`package`, `unity_major`).

#### [MODIFY] `docs/README.md`
Add a **Specifications** section indexing `[Translation Pack Format Specification (specs/translation-pack-format.md)](specs/translation-pack-format.md)` and `[Pack Manifest JSON Schema (specs/eris-pack.schema.json)](specs/eris-pack.schema.json)`.

---

### Component 3 — Clean-Sheet Python Compiler (`compiler/`)

#### [NEW] `compiler/pyproject.toml`
- Build backend: `setuptools>=68`.
- `name = "eris-compiler"`, `version = "0.1.0"`, `requires-python = ">=3.10"`.
- `dependencies = ["UnityPy>=1.10.0", "Pillow>=10.0.0"]`.
- `[project.optional-dependencies] dev = ["pytest>=8.0", "jsonschema>=4.20"]`.
- `[project.scripts] eris-compile = "eris_compiler.cli:main"`.
- `[tool.setuptools.packages.find] where = ["."], include = ["eris_compiler*"]`.
- `[tool.pytest.ini_options] testpaths = ["tests"]`.

#### [NEW] `compiler/data/master_queries.json`
Verbatim copy of `Archive/DaringTact-Tools-main/core/master_queries.json` (1,000 tables, verified 1:1 with `runtime/src/il2cpp/master_tables.inl`).

#### [NEW] `compiler/profiles/priconne-retl-en.json`
```json
{
  "id": "imaterialc-priconne-en",
  "name": "PriconneRe-TL (English)",
  "language": "en",
  "language_name": "English",
  "author": "ImaterialC / PriconneRe-TL Team",
  "license": "MIT",
  "credits": [
    "ImaterialC/PriconneRe-TL translators, editors, and contributors"
  ],
  "upstream_repo": "https://github.com/ImaterialC/PriconneRe-TL",
  "translation_subpath": "src/BepInEx/Translation/en",
  "min_runtime_version": "0.1.0",
  "target_game": {
    "package": "jp.co.cygames.princessconnectredive",
    "unity_major": 6000
  },
  "default_font": "font_base.unity3d",
  "story_fallback_mode": "uncovered",
  "texture_collision_policy": "skip-ambiguous",
  "exclude_texture_dirs": ["ForAMD"],
  "exclude_texture_substrings": ["bg_tex_01_chara3"],
  "exclude_text_dirs": ["OLD_MasterDB"],
  "require_credits": true
}
```

#### Exact Module Specifications (`compiler/eris_compiler/`)

1. **`config.py`**:
   - `@dataclass class PackProfile` (loads from JSON profile with clean defaults so any language team can supply their own profile JSON).
   - `@dataclass class BuildOptions`: `retl_dir: Path`, `out_dir: Path`, `profile: PackProfile`, `dumps_dir: Optional[Path]`, `master_db_path: Optional[Path]`, `fetch_master_db: bool = False`, `master_db_url: str = "https://github.com/Expugn/priconne-database/raw/master/master_jp.db"`, `const_text_bundle: Optional[Path] = None`, `fetch_const_text: bool = False`, `truth_version: Optional[str] = None`, `truth_version_url: Optional[str] = None`, `extra_master_queries: Optional[Path] = None`, `story_fallback_mode: str = "uncovered"`, `texture_collision_policy: str = "skip-ambiguous"`, `include_alpha_dir: bool = False`, `passthrough_story_bundles: bool = False`, `skip_textures: bool = False`, `version_override: Optional[str] = None`, `cache_dir: Optional[Path] = None`.
   - `resolve_translation_root(retl_dir: Path, subpath: str) -> Path`: checks `retl_dir / subpath`, then `retl_dir / "BepInEx/Translation/en"`, then `retl_dir` (must contain `Text/`).

2. **`unityfs.py`**:
   - `@dataclass(frozen=True) class UnityFsHeader`: `valid: bool`, `format_version: int`, `player_version: str`, `unity_version: str`, `major_version: int`.
   - `parse_unityfs_header_bytes(data: bytes) -> UnityFsHeader`: exact byte-for-byte mirror of `runtime/src/core/text_utils.cpp::ParseUnityFsHeaderBytes`.
   - `inspect_unityfs_file(path: Path) -> UnityFsHeader`: reads first 256 bytes safely.
   - `is_font_bundle_compatible(hdr: UnityFsHeader, target_major: int = 6000) -> bool`: returns `hdr.valid and hdr.major_version == target_major`.

3. **`guards.py`**:
   - Constants: `COLLATION_TEXT_IDS = {1264528800, 1396196809, 1494424835, 1422318528, 1626577707, 1857597950}`, `KANA_ROW_HEADERS = {"あ行","か行","さ行","た行","な行","は行","ま行","や行","ら行","わ行"}`, `KANA_ROW_TEXT_IDS = {1589732171, 1273188934, 1130139678, 1460614543, 1476440918, 1132106240, 1377390082, 1911916170, 1822824453, 1387847270}`, `DYNAMIC_UI_PATH_SUBSTRINGS = ("ProgressBarTitle", "LabelPRogressPercent")`.
   - Functions:
     - `contains_japanese(text: str) -> bool` (Hiragana `3040-309F`, Katakana `30A0-30FF`, CJK `4E00-9FFF`, CJK punct `3000-303F`).
     - `has_unexpanded_backreferences(text: str) -> bool` (`\$[0-9{&+_]`).
     - `validate_placeholder_parity(src: str, dst: str) -> bool` (exact set equality on C# `{0}`, `{0:F2}` and sorted list equality on printf `%d`/`%s`/`%.2f`).
     - `is_short_or_kana_row(src: str) -> bool` (`len(s) <= 1` or `s in KANA_ROW_HEADERS`).
     - `is_dynamic_ui_entry(hpath: str, src: str) -> bool` (filters dynamic progress bars & `{0:F2}%` progress templates).
     - `strip_ruby_and_tags(text: str) -> str` (strips `[rub:...]`, `[/rub]`, `[dot]`, `[/dot]`, `[-]`, `[b]`..`[/c]`, `[RRGGBB]`).
     - `normalize_newlines(text: str) -> str` and `normalize_story_newlines(text: str) -> str`.
     - `normalize_playername(text: str) -> str` (`{playername}` → `{0}`).

4. **`xunity_parser.py`**:
   - **Zero credit-stripping.**
   - `split_unescaped_equals(line: str) -> Optional[tuple[str, str]]`: splits on first `=` not preceded by an odd number of backslashes (critically handles `Label(font\=hummingstd-e)=ChangeFontSize(16)`!).
   - `unescape_xunity(text: str) -> str`: unwraps optional matching outer `"..."`, unescapes `\=` → `=`, `\"` → `"`, `\n` → newline, `\r` → `\r`, `\t` → `\t`, AND converts XUnity `%3D` inside Unity rich-text tags (`<color%3D`, `<size%3D`, `<material%3D`, `<quad%3D` → `<color=`, etc.)!
   - `normalize_hierarchy_path(raw: str) -> str`:
     1. Strip whitespace & leading `/`, unescape `\=`.
     2. Split on `/`.
     3. For each segment: strip ` (Clone)` and `(Clone)`, strip `(font\s*=[^)]*)` case-insensitively, strip whitespace.
     4. Map `.*` → `**`; map all-digit segment (`seg.isdigit()`) → `*` (matching `runtime/src/core/text_utils.cpp::NormalizeHierarchyNodeName`).
     5. Join non-empty segments with `/`.
   - `ParsedCorpus` dataclass:
     - `master_map: dict[str, str]` (from `Character`, `Item`, `Ex Equip`, `Enemy`, `PrincessKnight`, `Adventure`, `Album`, plus dual categories `Mission`, `DawnLabyrinth`, `Caravan`, `Dimension`, `Abyss Battle` and dual UI files).
     - `ui_map: dict[str, str]` (all non-story, non-`OLD_MasterDB` files, **including `Caution Splash screen.txt` verbatim!**).
     - `credit_keys: set[str]` (exact JP keys parsed from `Caution Splash screen.txt` so `ui_and_const.py` never drops them even if deduplicating against `const_text.json`).
     - `home_guild_map: dict[str, str]` (`Home Screen/`, `GuildHouse/`).
     - `story_event_map: dict[str, str]` (`Story/`, `Event/`).
     - `global_map: dict[str, str]` & `stripped_map: dict[str, str]` (single canonical normalized key per entry for lookup; no 4× output duplication!).
     - `regex_rules: list[CompiledRegexRule]` (with `.NET` named-group conversion `(?<name>...)` → positional + 2-char mandatory-literal prefilter index for fast offline evaluation; skips `Version.txt` regex rules).
     - `ui_font_rules: dict[str, str]` (raw font stem/filename from all `*.font.txt` recursively).
     - `ui_resizer_rules: dict[str, dict[str, Any]]` (`font_size`, `font_size_scale` from all `*.resizer.txt` recursively).
     - `text_id_overrides: dict[str, str]` (parsed from `Other/text_id.txt` if present).
     - `skipped_files: list[str]` (records `OLD_MasterDB/`, `.bak`, `.bak2`, non-`.txt` like `.txt"`).
   - `RegexMatcher` class: fast offline regex evaluation using prefilter gram index + `r:`/`sr:` substitution + backreference & placeholder guards (never runs on Android!).

5. **`story_binary.py`**:
   - `parse_story_commands(raw_bytes: bytes) -> list[tuple[int, list[str]]]`: big-endian `int16` command ID, loop big-endian `int32` arg length until `0`, invert every 3rd byte (`b[k] = 255 - b[k]` for `k in range(0, len(b), 3)`), Base64-decode UTF-8 (fallback UTF-8 ignore).
   - `decode_story_blocks(raw_bytes: bytes, story_id: int) -> Optional[dict[str, Any]]`:
     - Handles `0`/`40` (`TITLE`/`TITLE_TELOP`), `6` (`PRINT` with continuation merging on same speaker), `11` (`CHOICE`), `7`/`10`/`104` (`TAG`/`TOUCH`/`TOUCH_TO_START`).
     - Emits **exact `liberis.so` schema**:
       `{"story_id": story_id, "title": title, "text_block_list": [{"name": "", "text": "", "trans_name": clean_name, "trans_text": clean_text, "choice_data_list": clean_choices}]}`.
     - Normalizes `{playername}` → `{0}` and newlines cleanly.
   - `extract_story_from_unity3d(bundle_path: Path, story_id: int) -> Optional[dict[str, Any]]`:
     - Uses `UnityPy.load(str(bundle_path))`, finds `TextAsset`, safely extracts raw `bytes` (handles both `bytes(obj_data.script)` and `obj_data.m_Script.encode("utf-8", "surrogateescape")` across UnityPy versions!), delegates to `decode_story_blocks()`.
   - `story_relative_path(story_id_str: str) -> str`: POSIX relative path `f"{s[:2]}/{s[:4]}/storytimeline_{s}.json"` (`len >= 5`), `f"{s[:2]}/storytimeline_{s}.json"` (`len >= 3`), or `f"storytimeline_{s}.json"`.

6. **`extractors.py`**:
   - `load_master_queries(extra_path: Optional[Path] = None) -> tuple[dict[str, Any], set[str]]`: loads bundled `compiler/data/master_queries.json` (the 1,000 baseline hashes), merges optional `extra_path`, returns `(queries, baseline_hashes)`.
   - `extract_master_db(db_path: Path, queries: dict[str, Any], out_json: Optional[Path] = None) -> dict[str, dict[str, dict[str, str]]]`: runs each query on SQLite, skips `col0 <= 0`, forms `row_key = f"{col0}_{r[1]}" if is_composite else str(col0)`, skips `unit_data` col `2`, keeps string cells where `contains_japanese(val)`.
   - `fetch_master_db(url: str, dest: Path) -> Path`: clean HTTP GET with User-Agent, timeout, atomic temp-file write.
   - `extract_const_text_bundle(bundle_path: Path, out_json: Optional[Path] = None) -> dict[str, str]`: sets `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.0f1"`, loads bundle, finds `MonoBehaviour` with `dataArray`, extracts `{str(rec.TextId): rec.TextString}` skipping `COLLATION_TEXT_IDS` and non-JP strings.
   - `fetch_const_text_cdn(dest_bundle: Path, truth_version: Optional[str], truth_version_url: Optional[str]) -> Optional[Path]`: strictly opt-in, non-fatal (returns `None` on network error with warning so CI falls back cleanly to cached dump or `{}`).

7. **`builders/master.py`**:
   - Matches `dumped_master` cells against `corpus.master_map` → `corpus.global_map` → `corpus.stripped_map` → `regex_matcher` with `validate_placeholder_parity` & `has_unexpanded_backreferences` guards.
   - Excludes `unit_data` col `2`.
   - Computes delta `master_tables.json` for any query entry whose `hash` is not in `baseline_hashes`; writes `master_tables.json` ONLY when delta is non-empty.
   - Writes `master.json` in compact UTF-8 JSON (`separators=(",", ":")`).

8. **`builders/stories.py`**:
   - Collects all `storydata_<digits>.unity3d` from `RedirectedResources/` AND any misplaced `storydata_<digits>.unity3d` discovered in `Font/Manual/**` (sorted deterministically, preferring non-`Legacy_Global` over `Legacy_Global`).
   - Pass 1 (if `dumped_stories/` exists): aligns pre-translated `RedirectedResources` timelines with JP `dumped_stories` blocks (populating `name`/`text` with JP and `trans_name`/`trans_text` with TL when block counts match!), or matches remaining `dumped_stories` block-by-block against `corpus` (emitting `trans_name`/`trans_text` ONLY on translated blocks, never asymmetric translated-name + untranslated-text!).
   - Pass 2: extracts all remaining `RedirectedResources` story bundles via `story_binary.extract_story_from_unity3d()`.
   - Writes each timeline under `out_dir/stories/<rel_path>` and writes **`out_dir/stories/index.json`** (`{str(int(sid)): rel_posix_path}`).
   - Builds **lean `out_dir/story.json`** (compact JSON, 1 canonical key per entry):
     - `compact`: `home_guild_map` only (~1.75 MB).
     - `uncovered` (default): `home_guild_map` + `story_event_map` entries whose normalized JP key was NOT already emitted in a lazy `stories/` timeline file.
     - `full`: `home_guild_map` + all deduplicated `story_event_map` entries.

9. **`builders/ui_and_const.py`**:
   - **ConstText (`const_text.json`):** Matches `dumped_const_text` (excluding `COLLATION_TEXT_IDS` and `KANA_ROW_TEXT_IDS`) against `corpus.ui_map` → `corpus.global_map` → `regex_matcher` with strict placeholder parity & backref guards. If an optional `etext_id_names.json` (`ENUM_NAME -> int32`) exists in `dumps_dir`, applies `corpus.text_id_overrides` (`Other/text_id.txt`). Writes compact `const_text.json` (empty `{}` if no dump/seed provided).
   - **UI Paths (`ui_paths.json`):**
     - Processes `dumped_ui_paths.json` (if present in `dumps_dir`), skipping `is_dynamic_ui_entry` and `is_short_or_kana_row`.
     - Populates **`"*"`** global UI bucket with `corpus.ui_map` entries not already in `matched_const_jp`, **ALWAYS retaining `corpus.credit_keys`** (`Caution Splash screen.txt` verbatim!), enforcing `validate_placeholder_parity` & `!has_unexpanded_backreferences`.
     - Writes compact `ui_paths.json`.
   - **Text Settings (`text_settings.json`):**
     - Emits `"global": {"font_size_scale": 1.0}` (plus `"font": resolved_default_font` if `profile.default_font` is present in `FontRegistry` — **NEVER emit `"overflow": ""`!**).
     - Emits `"story_dialogue": {"font_size": 22, "spacing_y": 6}` and `"story_name": {"font_size": 24}`.
     - Merges all `corpus.ui_resizer_rules` and `corpus.ui_font_rules` (resolving every font name via `FontRegistry`; omitting & warning in `build_report` if a rule references a skipped/missing font!).
     - Writes pretty-printed `text_settings.json`.

10. **`builders/assets.py`** (Fonts + Data Bundles):
    - `FontRegistry` class: maps `{filename.lower(), stem.lower(), unity_m_name.lower()} -> exact_filename`.
    - `build_fonts(en_root, out_dir, target_unity_major=6000)`:
      - Inspects top-level `Font/*.{unity3d,bundle,assetbundle}`: checks `unityfs.is_font_bundle_compatible(hdr, target_unity_major)` AND verifies via `UnityPy.load()` that at least one object has `obj.type.name == "Font"`. Copies valid bundles to `out_dir/fonts/<filename>`; logs skipped legacy/invalid bundles in `report["skipped_fonts"]`.
      - Scans `Font/` subdirectories ONLY to collect misplaced `storydata_*.unity3d` paths (returned to `stories.py` and logged in `report["rerouted_font_dir_stories"]`, NEVER copied to `fonts/`).
    - `build_bundles(en_root, out_dir, passthrough_story_bundles=False)`:
      - Walks `RedirectedResources/` deterministically:
        - `storydata_movie_*.unity3d` → validate `unityfs.valid` → copy to `out_dir/bundles/<filename>`.
        - `lipsyncothers_*.unity3d` → deduplicate by lowercase filename with priority `(not in Legacy_Global, "partial" not in rel_lower, rel_posix)` so full `lipsync_love/` always beats `lipsync_love_Partial/` → validate `unityfs.valid` → copy to `out_dir/bundles/<filename>`.
        - `storydata_<digits>.unity3d` → copy to `bundles/` ONLY if `passthrough_story_bundles=True`.

11. **`builders/textures.py`**:
    - `build_textures(en_root, out_dir, profile, include_alpha_dir=False)`:
      - **Atlases (`Other/atlases/`):**
        - Strip `\s*\[[0-9A-Fa-f\-]+\]` from stem. Skip `.psd`/`.rar`/`.bak`.
        - Copy `.png` → `textures/Atlas/<Stem>.png`.
        - Normalize `.json`: read `sprites = raw.get("sprites") or raw.get("mSprites") or []`; emit `{"atlas_name": stem, "sprites": [{"name": str(s["name"]), "x": int(s.get("x",0)), "y": int(s.get("y",0)), "width": int(s.get("width",0)), "height": int(s.get("height",0)), "borderLeft": int(s.get("borderLeft",0)), "borderRight": int(s.get("borderRight",0)), "borderTop": int(s.get("borderTop",0)), "borderBottom": int(s.get("borderBottom",0))} ...]}` → `textures/Atlas/<Stem>.json`.
      - **Texture2D (`Texture/`):**
        - Skip directories in `profile.exclude_texture_dirs` (`ForAMD`), skip filenames matching `profile.exclude_texture_substrings` (`bg_tex_01_chara3`), allow ONLY `.png`/`.jpg`/`.jpeg`.
        - Route `Texture/Atlas/*.png` to `textures/Atlas/<Stem>.png` only if not already emitted from `Other/atlases/` (never duplicate!).
        - Group remaining candidates by `clean_stem`:
          - Compute `(sha256, xunity_source_hash)` where `xunity_source_hash` is the first hex token inside `[ORIG-TRANS]` or `[ORIG]`.
          - Single candidate → copy to `textures/Texture2D/<rel_subdir>/<clean_stem><ext>`.
          - Multiple candidates with 1 unique SHA-256 OR 1 unique non-empty `xunity_source_hash` → pick deterministic winner (`Banner` > `Event/<num>` > `Battle` > `Clan` > `Other` > `Text Pop` > sorted path), copy 1 file, log in `report["deduplicated_textures"]`.
          - Multiple candidates with differing SHA-256 AND differing/missing source hashes → if `collision_policy == "skip-ambiguous"` (default), skip all and log in `report["quarantined_ambiguous_textures"]`; if `"latest"`, pick highest numeric Event folder / sorted path.
      - **`Other/Alpha/`:** Skipped by default; included only when `include_alpha_dir=True`.

12. **`packager.py` & `validator.py`**:
    - `packager.py`:
      - Stages core files (`master.json`, optional `master_tables.json`, `const_text.json`, `ui_paths.json`, `story.json`, `stories/**`, `text_settings.json`, `fonts/**`, `bundles/**`) and optional texture files (`textures/**`).
      - Computes `pack-checksums.core.json` and `pack-checksums.textures.json` (sorted POSIX relative path → 64-hex SHA-256).
      - Writes deterministic ZIPs (`eris-pack-<lang>-core.zip`, optional `eris-pack-<lang>-textures.zip`) with fixed timestamp `(2026, 1, 1, 0, 0, 0)`, sorted entries, **no wrapping `translations/` prefix**.
      - Computes final tier `size_bytes` and `sha256`, writes `eris-pack.json` both at `<out_dir>/eris-pack.json` AND inside `eris-pack-<lang>-core.zip` (as root `eris-pack.json`, updating `core.zip` cleanly after `eris-pack.json` is finalized — note: `eris-pack.json` inside `core.zip` omits self-referential `tiers.core.sha256` cycle by computing `pack-checksums.core.json` over payload files, then writing `core.zip` with `eris-pack.json` containing `schema_version`, metadata, `counts`, and `checksums_file`, while the standalone outer `<out_dir>/eris-pack.json` includes the exact finalized `tiers.core.{archive,size_bytes,sha256}` and `tiers.textures.{archive,size_bytes,sha256}`! **CRITICAL ANTI-CYCLE DETAIL:** Document this cleanly in `docs/specs/translation-pack-format.md` so no agent ever gets trapped trying to put a ZIP's own SHA-256 inside itself!).
      - Writes pretty-printed `<out_dir>/build-report.json`.
    - `validator.py` (`validate_pack(pack_dir: Path, schema_path: Optional[Path], require_credits: bool) -> list[str]`):
      - Returns list of error strings (empty == PASS; CLI exits `1` on any error).
      - Checks all 10 hard-fail invariants (JSON Schema, tier ZIP SHA-256 & sizes, zero `translations/` or `..` ZIP entries, `pack-checksums` verification, Unity 6000 font headers, `stories/index.json` targets + `trans_text`/`trans_name`, `"sprites"` atlas schema with zero `"mSprites"` or `"border"` arrays, `text_settings.json` zero `"overflow": ""` + valid font refs, zero unexpanded `$1..$9` backrefs, zero `ForAMD`/`.psd` leaks, and non-zero preserved credit keys when `require_credits=True`).

13. **`cli.py`**:
    - Subcommands via `argparse`:
      - `eris-compile build --profile <json> --retl-dir <dir> --out <dir> [--dumps-dir <dir>] [--master-db <file>] [--fetch-master-db] [--master-db-url <url>] [--const-text-bundle <file>] [--fetch-const-text] [--truth-version <ver>] [--story-fallback-mode uncovered|compact|full] [--texture-collision-policy skip-ambiguous|latest] [--include-alpha-dir] [--passthrough-story-bundles] [--skip-textures] [--version <ver>] [--emit-unpacked <dir>]`
        - Note: `--emit-unpacked <dir>` writes the extracted `<dir>/translations/` tree directly alongside the ZIPs — super convenient for local testing AND Pack CI's C++↔Python contract test!
      - `eris-compile extract-master --db <file> --out <json> [--extra-queries <json>]`
      - `eris-compile extract-const-text --bundle <file> --out <json>`
      - `eris-compile validate-pack <pack_dir> [--schema <json>] [--no-require-credits]`

#### Lean Compiler Test Suite (`compiler/tests/`, strictly 4 files)
1. `test_unityfs_and_assets.py`: synthetic UnityFS v8 (`6000.0.62f1`) vs v6 (`2018.4.30f1`) vs truncated bytes; `Font/Manual/KururuX/storydata_1419001.unity3d` excluded from `fonts/`; `lipsync_love` preferred over `lipsync_love_Partial`.
2. `test_xunity_ui_and_credits.py`: `Caution Splash screen.txt` preserved verbatim (zero credit-stripping); `OLD_MasterDB/` & `.bak2` skipped; `(font\=hummingstd-e)` escaped equals parsed cleanly; `_01.font.txt` `.*` → `**` + exact `.unity3d` font resolution; unset `overflow` omitted; placeholder parity & `$1` backref rejection; `<color%3D#FF0000>` unescaped to `<color=#FF0000>`.
3. `test_story_and_textures.py`: binary story bytecode round-trip (`TITLE`/`PRINT` continuation/`CHOICE`/`TOUCH`) → `trans_name`/`trans_text` + `stories/index.json`; `Other/atlases/*.json` `"mSprites"` → `"sprites"` + explicit borders; `ForAMD/` + `.psd` skipped; identical-byte & same-source-hash dedup vs different-source-hash `skip-ambiguous` quarantine.
4. `test_packager_and_validate.py`: end-to-end synthetic corpus → `eris-compile build` → tiered ZIP root layout check → `validate-pack` passes → tampering a byte in `core.zip` or injecting `"mSprites"` / `"overflow": ""` causes `validate-pack` to fail cleanly.

---

### Component 4 — Automated Pack CI (`.github/workflows/pack-ci.yml`)

```yaml
name: Pack CI (Eris Compiler & Pack Spec)

on:
  push:
    paths:
      - "compiler/**"
      - "docs/specs/**"
      - "runtime/src/data/**"
      - "runtime/tests/test_translation_store.cpp"
      - ".github/workflows/pack-ci.yml"
  pull_request:
    paths:
      - "compiler/**"
      - "docs/specs/**"
      - "runtime/src/data/**"
      - "runtime/tests/test_translation_store.cpp"
      - ".github/workflows/pack-ci.yml"
  schedule:
    - cron: "0 4 * * 1"
  workflow_dispatch:
    inputs:
      retl_ref:
        description: "ImaterialC/PriconneRe-TL git ref to compile"
        required: false
        default: "master"
      skip_textures:
        description: "Skip textures tier for fast core-only smoke build"
        required: false
        type: boolean
        default: false

permissions:
  contents: read

jobs:
  compiler-unit-and-contract:
    name: Compiler Tests & C++ Contract Parity
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install compiler (dev)
        run: pip install -e "./compiler[dev]"
      - name: Run compiler pytest suite
        run: pytest compiler/tests -v
      - name: Generate synthetic contract fixture pack
        run: python3 -m eris_compiler.contract_fixture --out /tmp/eris-contract-pack --schema docs/specs/eris-pack.schema.json
      - name: Build & run eris_core C++ contract test against compiler output
        run: |
          cmake -S runtime -B build-contract -DCMAKE_BUILD_TYPE=Debug -DERIS_BUILD_TESTS=ON
          cmake --build build-contract --target test_translation_store --parallel
          ERIS_CONTRACT_FIXTURE_DIR=/tmp/eris-contract-pack/unpacked ./build-contract/test_translation_store

  build-en-pack:
    name: Build & Validate PriconneRe-TL (EN) Pack
    needs: compiler-unit-and-contract
    if: github.event_name == 'workflow_dispatch' || github.event_name == 'schedule'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install compiler (dev)
        run: pip install -e "./compiler[dev]"
      - name: Shallow-clone ImaterialC/PriconneRe-TL
        run: |
          git clone --depth 1 --branch "${{ inputs.retl_ref || 'master' }}" \
            https://github.com/ImaterialC/PriconneRe-TL.git /tmp/PriconneRe-TL
      - name: Cache master_jp.db
        uses: actions/cache@v4
        with:
          path: /tmp/eris-cache
          key: eris-master-db-${{ runner.os }}-${{ github.run_id }}
          restore-keys: eris-master-db-${{ runner.os }}-
      - name: Compile EN translation pack
        run: |
          EXTRA_FLAGS=""
          if [ "${{ inputs.skip_textures }}" = "true" ]; then
            EXTRA_FLAGS="--skip-textures"
          fi
          eris-compile build \
            --profile compiler/profiles/priconne-retl-en.json \
            --retl-dir /tmp/PriconneRe-TL \
            --fetch-master-db \
            --cache-dir /tmp/eris-cache \
            --out dist/pack \
            $EXTRA_FLAGS
      - name: Validate compiled pack strictly
        run: eris-compile validate-pack dist/pack --schema docs/specs/eris-pack.schema.json
      - name: Upload private pack CI artifacts
        uses: actions/upload-artifact@v4
        with:
          name: eris-pack-en
          path: |
            dist/pack/eris-pack.json
            dist/pack/eris-pack-en-*.zip
            dist/pack/build-report.json
          if-no-files-found: error
```

> **Note on `contract_fixture.py`:** Including a tiny (~70-line) `eris_compiler/contract_fixture.py` helper creates a deterministic synthetic mini-repo (with `Caution Splash screen.txt`, `_01.font.txt`, `_01.resizer.txt`, `Other/atlases/`, `Font/` UnityFS mock, `master` SQLite mini-DB, `const_text` dump, `story` binary/dump, and `RedirectedResources` movie stub), runs the real `eris-compile build` + `validate-pack`, and outputs `/tmp/eris-contract-pack/unpacked` for C++ `test_translation_store` — **testing the entire compiler pipeline end-to-end against real `eris_core` C++ `yyjson` loaders on every PR!**

---

## 3. Execution Order & Stop-After-Coding Verification Plan

### Step-by-Step Execution Order (Branch `feat/phase2-compiler`)
1. Create branch: `git checkout -b feat/phase2-compiler` from `main` (`951a2fd5cc0397b722ef9c4ea86cad0c9c23e6ff`).
2. Implement Component 1 (`runtime/src/data/text_settings.{h,cpp}`, `runtime/src/data/translation_store.cpp`, `runtime/tests/test_translation_store.cpp`).
3. Implement Component 2 (`docs/specs/translation-pack-format.md`, `docs/specs/eris-pack.schema.json`, update `docs/README.md`).
4. Implement Component 3 (`compiler/pyproject.toml`, `compiler/README.md`, `compiler/data/master_queries.json`, `compiler/profiles/priconne-retl-en.json`, `compiler/eris_compiler/*`, `compiler/tests/*` — 4 test files).
5. Implement Component 4 (`.github/workflows/pack-ci.yml`).
6. Run **at most one** quick local Python syntax/compile sanity check (`python -m py_compile` on `compiler/eris_compiler/**/*.py` and `compiler/tests/*.py`, plus `json.load` syntax check on JSON/schema/profile files). Do NOT run mass lint/format or retry loops locally; let GitHub Actions run full `Runtime CI` + `Pack CI` via PR.
7. Commit cleanly on `feat/phase2-compiler`, push to `origin/feat/phase2-compiler`, publish concise handoff report to `ImaterialC/A` (`Eris/Reports/2026-12-25_Phase2-Compiler-Implementation.md`) with exact head SHA, changed files, and Remaining Verification, and return its commit-pinned link.

### Automated Verification (Executed via GitHub Actions on PR)
- **`Runtime CI (liberis.so)`:** Host ASan/UBSan CTest (`test_utf_and_text`, `test_config_and_manifest`, `test_translation_store` including `**` + composition + `ui_paths["*"]`) + Android NDK r27 (`arm64-v8a`, `x86_64`) + `verify_elf_16kb.py`.
- **`Pack CI` (`compiler-unit-and-contract`):** `pytest compiler/tests -v` + `eris_compiler.contract_fixture` → `eris_core` C++ `test_translation_store` with `ERIS_CONTRACT_FIXTURE_DIR`.
- **`Pack CI` (`build-en-pack` via `workflow_dispatch`):** Full live compilation + strict `eris-compile validate-pack` against `ImaterialC/PriconneRe-TL`.
