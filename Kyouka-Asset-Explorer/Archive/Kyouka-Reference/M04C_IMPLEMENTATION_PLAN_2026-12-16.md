# Implementation Plan — M-04C (`v1.0.120+`): Close Official-CDN Unity AssetBundle JP Text Blind Spots

> **Status:** Draft Plan Artifact from Smart Agent (baseline `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `168744fa64662957ddf479f7fba6e29a30a57409`, `v1.0.119`), uploaded for independent cross-AI tempering (`@self-critique` + `@meeting-invite`) alongside Lead's initial pre-tempering audit notes at the bottom.

## Goal Description

Following `M-04A` (`v1.0.118`) and `M-04B` (`v1.0.119`, `168744fa`), Kyouka can extract 100% of machine-readable Japanese text from official `masterdata_master_0003.cdb` with zero reliance on third-party `master.db` mirrors. However, direct source inspection and read-only fixture probes on `main` (`168744fa`, UnityPy `1.25.0`, 12 Story fixtures + `movie_210800901.unity3d` + Sprint 2 `consttext_consttext.unity3d` evidence) expose **four remaining blind spots** in the Unity AssetBundle text extraction pipeline:

1. **Lossy Story command extraction (`src/story_deserializer.py`):**
   - `deserialize_story()` drops `TITLE_TELOP` (40), `LOG` (42), `NAME_EDIT` (53), `PLACE` (100 — confirmed JP-bearing in the local Story fixtures), and any `UNKNOWN_*` command (`UNKNOWN_112`, `UNKNOWN_122`, future opcodes).
   - Multiple `PRINT` speakers between `BUSTUP` boundaries are silently collapsed into the first speaker's name via `cmd.setdefault("name", args[0])`.
   - Repeated `TITLE`/`SITUATION`/`OUTLINE`/`VO`/`GOTO` commands in the same block silently overwrite earlier values.
   - `clean_text()` mutates raw `{0}`, `\n`, and `\"` sequences; no dedicated lossless raw-command text extractor or decode-warning provenance exists.
2. **Silent truncation from conflated preview vs. corpus bounds (`src/unity_text.py`, `src/asset_bundle.py`, `src/asset_inventory.py`, `src/parser_lab.py`):**
   - `extract_japanese_text_fields()` hardcodes preview limits (`DEFAULT_MAX_DEPTH=12`, `DEFAULT_MAX_NODES=20_000`, `DEFAULT_MAX_FIELDS=200`, `DEFAULT_MAX_TEXT_LENGTH=20_000`) and returns `tuple[UnityTextField, ...]` with **no truncation flag**.
   - Live probe on `1209003.unity3d` confirmed `inspect_bundle_details()` silently truncated **686** JP Story commands down to **200** fields (`71%` lost) while marking `content_parse_status = "parsed"`. On `consttext_consttext.unity3d` (`10,092` entries), **~98%** of entries are silently dropped!
   - `AssetInventory._record_texts()` additionally slices `raw_texts[:500]` and silently drops strings `> 20,000` chars.
   - `ParserLab` uses the same 200-field cap during Story/MonoBehaviour/TextAsset extraction and reports `"passed"` even when fields are truncated.
3. **Missing `consttext` structured extraction, TextAsset payload sniffing, and corpus translation export (`src/monobehaviour_extractors.py`, `src/bundle_content_index.py`, `src/unity_text_export.py`, `src/cli.py`):**
   - `a/consttext_consttext.unity3d` is actually an `Elements.ConstTextScriptableObject` `MonoBehaviour` (`m_Name="ConstText"`, `dataArray` of `10,092` `{TextId, TextString}` rows with an embedded TypeTree), **not** a `TextAsset` — yet `extract_monobehaviour_structures()` only handles `UIAtlas` and `SubtitleData`, so the existing `UI & System Text (consttext)` preset extracts **0 files**.
   - `classify_text_asset_name()` relies solely on filename/bundle-name substrings (`"storydata"`), with no bounded payload sniffing to distinguish `json`, `utf8_text`, `story_binary`, `spine_cysp`, `binary_opaque`, or `empty`.
   - No standalone CLI corpus exporter exists for local Unity AssetBundles (`--export-unity-text`) with formula-hardened CSV/TSV/JSON and zero-JP honest-coverage reporting (`unity_jp_coverage.json`), unlike M-04B's `--export-cdb-text`.
4. **No opt-in TypeTree / DummyDll support for stripped UI prefab `MonoBehaviour`s (`UILabel` / `CustomUILabel` / `TextMeshPro` / `UnityEngine.UI.Text`):**
   - UnityPy `1.25.0`'s `ObjectReader.generate_monobehaviour_node()` already delegates missing MonoBehaviour TypeTrees to `env.typetree_generator.get_nodes_up(assembly, fullname)`, and `src/unity_text.py::has_game_specific_typetree()` already checks `env.typetree_generator`, but Kyouka has no provider to attach user-supplied TypeTree JSON files/folders or DummyDll directories.

**Locked boundaries preserved throughout M-04C:**
- Strictly **read-only** datamining & inspection. Original `.unity3d`/`.asset` bytes and user-supplied TypeTree/DummyDll paths are never modified.
- **Zero copyrighted or third-party binaries/schemas/JP dialogue** committed to `src/` or new `tests/` (new tests use Unicode escapes; `unity_jp_coverage.json` is zero-JP sanitized).
- No CAT, Story editing (`Misora-Editor`), asset repacking, Apply/Replace, or game deployment (`PriconneRe-TL`).

---

## Architecture Overview

```mermaid
flowchart TD
    IN["Local .unity3d / .asset<br/>(read-only)"] --> LOAD["UnityPy.load()"]
    TT["Opt-in User TypeTree JSON / DummyDll<br/>(--typetree-path / RuntimeSettings.typetree_path)"] -. "attach_typetree_provider()" .-> LOAD

    LOAD --> TA["TextAsset"]
    LOAD --> MB["MonoBehaviour / ScriptableObject"]

    TA --> SNIFF["sniff_text_asset_payload()<br/>(json | utf8_text | story_binary | spine_cysp | binary_opaque | empty)"]
    SNIFF -- "story_binary / storydata*" --> STORY["story_deserializer.py<br/>extract_story_command_texts()<br/>(lossless raw commands, all opcodes)"]
    SNIFF -- "json / utf8_text" --> TEXT["unity_text.py<br/>extract_text_asset_fields_detailed()<br/>(CORPUS_EXTRACTION_BOUNDS)"]
    SNIFF -- "binary_opaque / spine_cysp" --> GAP1["Explicitly classified & counted<br/>in coverage report"]

    MB --> HAS{"has_game_specific_typetree()<br/>(embedded or opt-in provider)"}
    HAS -- "No" --> GAP2["Unparsed MonoBehaviour recorded<br/>by assembly + namespace.class<br/>(status = partial)"]
    HAS -- "Yes" --> MBREAD["read_typetree()"]
    MBREAD --> CT["Elements.ConstTextScriptableObject<br/>(.consttext.json + corpus rows)"]
    MBREAD --> SUB["Elements.SubtitleData<br/>(.subtitle.json + corpus rows)"]
    MBREAD --> UI["UI Prefab Text Components<br/>(UILabel / CustomUILabel / TMP_Text /<br/>UnityEngine.UI.Text -> .uitext.json + corpus rows)"]
    MBREAD --> GEN["Generic MonoBehaviour<br/>extract_japanese_text_fields_detailed()<br/>(CORPUS_EXTRACTION_BOUNDS)"]

    STORY & TEXT & CT & SUB & UI & GEN --> EXP["unity_text_export.py (--export-unity-text)<br/>Staged atomic CSV/TSV/JSON + zero-JP unity_jp_coverage.json"]
    STORY & TEXT & CT & SUB & UI & GEN --> INV["AssetInventory (schema v7, scan v3)<br/>Explicit text_truncated + payload_kind"]
    STORY & TEXT & CT & SUB & UI & GEN --> LAB["ParserLab (--validate-sample)<br/>Honest complete / partial / failed"]
```

---

## Phasing & Compatibility Proposals

- **Recommended Phasing — 2 Focused PRs (`v1.0.120` + `v1.0.121`):**
  - **PR 1 (`v1.0.120` — M-04C.1: Core Lossless Extraction, Bounds, Payload Sniffing & Structured Export):** Pillars 1, 2, and 3 (`story_deserializer.py`, `unity_text.py`, `bundle_content_index.py`, `asset_bundle.py`, `asset_inventory.py`, `monobehaviour_extractors.py` `ConstText`, `unity_text_export.py`, `parser_lab.py`, `cli.py`).
  - **PR 2 (`v1.0.121` — M-04C.2: Opt-in TypeTree / DummyDll Provider & UI Prefab Text Extraction):** Pillar 4 (`typetree_provider.py`, UI prefab extractor for `UILabel`/`CustomUILabel`/`TextMeshPro*`/`UnityEngine.UI.Text` with `GameObject` hierarchy paths, `--typetree-path`, `RuntimeSettings.typetree_path`, optional Settings tab path row, multiprocessing worker wiring).
- **Schema & Cache Version Bumps (Non-Destructive):**
  - `AssetInventory`: `INVENTORY_SCHEMA_VERSION` `6 -> 7` (non-destructive `ALTER TABLE` adding `text_truncated`, `text_truncation_reason`, `payload_kind` to `unity_objects`) and `UNITY_TEXT_SCAN_VERSION` `2 -> 3`.
  - `BundleContentIndex`: `INDEX_FORMAT_VERSION` `4 -> 5` (plus optional `typetree_fingerprint` in entry metadata).

---

## Proposed Changes

### Component 1 — Lossless Raw Story Command Extraction (`v1.0.120`)

#### [MODIFY] `src/story_deserializer.py`
- Add structured frozen dataclasses:
  - `StoryCommandRecord(command_index: int, command_id: int, command_name: str, is_unknown: bool, arguments: tuple[str, ...], japanese_arg_indices: tuple[int, ...], decode_warnings: tuple[str, ...])`
  - `StoryTextExtractionResult(commands: tuple[StoryCommandRecord, ...], total_commands: int, japanese_command_count: int, text_fields: tuple[UnityTextField, ...], unknown_command_counts: dict[str, int], decode_warning_count: int, truncated: bool, truncation_reasons: tuple[str, ...])`
- Add `deserialize_command_detailed(data) -> tuple[CommandId, list[str], tuple[str, ...]]`:
  - Preserves exact high-byte complement (`255 - b if b > 127 else b`) and Base64 -> UTF-8 decode.
  - Detects and records non-fatal `decode_warnings` (e.g., Base64 validation failure falling back to raw UTF-8, or UTF-8 replacement character `\ufffd` introduced during decode).
  - Keep `deserialize_command(data)` as a backward-compatible wrapper returning `(cmd_id, args)`.
- Add `extract_story_command_texts(bytes_: bytes, *, include_non_japanese: bool = False, max_commands: int | None = None, max_fields: int | None = None, max_text_length: int | None = None) -> StoryTextExtractionResult`:
  - Iterates every decoded command from `deserialize_story_raw()` in exact stream order.
  - Never calls `clean_text()` (preserves raw `{0}`, `\n`, `\"`).
  - Emits deterministic `UnityTextField(field_path=f"story.commands[{idx}].arguments[{arg_idx}]", source_text=arg)` across **all** opcodes: `PRINT`, `CHOICE`, `TITLE`, `SITUATION`, `OUTLINE`, `TITLE_TELOP`, `PLACE`, `LOG`, `NAME_EDIT`, and any `UNKNOWN_<id>`.
  - Enforces optional bounds explicitly, setting `truncated=True` and populating `truncation_reasons` (`"max_commands"`, `"max_fields"`, `"max_text_length"`).
- Add `serialize_story_commands_lossless(bytes_: bytes) -> dict[str, Any]` (`schema_version=1`, `format="story_commands_raw_v1"`, full command stream + `unknown_command_counts` + `decode_warning_count`).
- Harden legacy `deserialize_story(bytes_) -> dict` *(see Lead Audit Note #2 below regarding preserving strict scalar compatibility)*.

### Component 2 — Preview vs. Corpus Bounds & Honest Truncation Reporting (`v1.0.120`)

#### [MODIFY] `src/unity_text.py`
- Introduce `TextExtractionBounds` and `TextExtractionResult` frozen dataclasses:
  - `PREVIEW_EXTRACTION_BOUNDS`: `max_depth=12`, `max_nodes=20_000`, `max_fields=200`, `max_text_length=20_000`.
  - `CORPUS_EXTRACTION_BOUNDS`: `max_depth=32`, `max_nodes=500_000`, `max_fields=100_000`, `max_text_length=1_048_576`.
- Implement `extract_japanese_text_fields_detailed(...) -> TextExtractionResult` and `extract_text_asset_fields_detailed(...) -> TextExtractionResult` with exact truncation cause tracking (`"max_depth"`, `"max_nodes"`, `"max_fields"`, `"max_text_length"`) and zero false-positive truncation when count == limit.
- Keep `extract_japanese_text_fields(...)` and `extract_text_asset_fields(...)` backward-compatible returning `tuple[UnityTextField, ...]`.
- In `has_game_specific_typetree(...)`: allow `generator.get_nodes_up(script_assembly, full_name)` to be consulted even when `script_assembly` is empty if `script_name` is non-empty.

#### [MODIFY] `src/asset_inventory.py`
- Bump `INVENTORY_SCHEMA_VERSION = 7` and `UNITY_TEXT_SCAN_VERSION = 3`.
- Add optional metadata fields (`text_truncated: bool = False`, `text_truncation_reason: str = ""`, `payload_kind: str = ""`) to `UnityObjectRecord` and non-destructive `ALTER TABLE unity_objects ADD COLUMN` migration in `_initialize()`.
- Remove silent `raw_texts[:500]` slice and `len(text) > 20000` drop in `_record_texts()`; align with `CORPUS_EXTRACTION_BOUNDS` (`100_000` fields per object, `1_048_576` chars per field).
- Expose `text_truncated`, `text_truncation_reason`, and `payload_kind` in query methods.

#### [MODIFY] `src/asset_bundle.py`
- Add `extraction_bounds: TextExtractionBounds = CORPUS_EXTRACTION_BOUNDS` (and `typetree_path` in PR 2) to `inspect_bundle_details(...)`.
- For Story `TextAsset`s: use `extract_story_command_texts(...)`, keep `content_parser = "story_deserializer_raw_v1"` for downstream test compatibility, set `content_parse_status = "partial"` + `text_truncated` on truncation or decode warnings.
- For non-Story `TextAsset`s: sniff via `sniff_text_asset_payload()`, pass `payload=raw_payload` to `classify_text_asset_name()`, run `extract_text_asset_fields_detailed()`, set `"opaque_binary"` on `BINARY_OPAQUE` and `"partial"` on truncation.
- For `MonoBehaviour` / `ScriptableObject`: run `extract_japanese_text_fields_detailed(...)` and set `"partial"` on truncation.
- Keep existing bundle-level hard ceilings (`100_000` objects, `100_000` JP fields, `64 MiB` JP bytes) raising `BundleInspectionLimitError`.

#### [MODIFY] `src/parser_lab.py`
- Add `text_extraction_truncated`, `text_truncation_reasons`, `text_asset_payload_kinds`, `story_decode_warnings`, `unparsed_monobehaviour_classes` (capped at 100 distinct `assembly::namespace.class` keys), and (PR 2) `typetree_provider`.
- Use `CORPUS_EXTRACTION_BOUNDS` and `extract_story_command_texts()` in `_inspect_unity_bundle()`, marking stages `"partial"` on truncation or decode warnings.

### Component 3 — Payload Classification/Sniffing, Structured `consttext` Extractor, and Unified Unity Corpus Translation Export (`v1.0.120`)

#### [MODIFY] `src/bundle_content_index.py`
- Bump `INDEX_FORMAT_VERSION = 5`.
- Add `TextAssetPayloadKind(str, Enum)`: `EMPTY`, `SPINE_CYSP`, `JSON`, `UTF8_TEXT`, `STORY_BINARY`, `BINARY_OPAQUE`.
- Add bounded `sniff_text_asset_payload(payload, *, max_sniff_bytes=4096) -> TextAssetPayloadKind`.
- Extend `classify_text_asset_name(name, bundle_name=None, *, payload=None) -> str`.

#### [MODIFY] `src/monobehaviour_extractors.py`
- Add `Elements.ConstTextScriptableObject` structured extractor (`<m_Name>.consttext.json`, Schema v1, `MAX_CONSTTEXT_RECORDS = 100_000`, `MAX_CONSTTEXT_TEXT_LENGTH = 65_536`, explicit `truncated=True` + raw-cleanup veto on bound hit).
- Update `consttext` preset description in `src/cli.py`.

#### [NEW] `src/unity_text_export.py`
- Strictly read-only, bounded corpus exporter (`export_unity_bundle_texts`, `format_unity_export_summary`) for a local `.unity3d`/`.asset` file or directory tree (max `10,000` files, deterministic order, symlink-escape guarded).
- Extracts under `CORPUS_EXTRACTION_BOUNDS` across Story (`unity_story`), ConstText (`unity_consttext`), Movie Subtitles (`unity_subtitle`), non-Story TextAssets (`unity_text_asset`), and readable MonoBehaviours / UI Prefabs (`unity_monobehaviour` / `unity_ui_prefab`).
- Staged atomic writes for `unity_jp_text.{csv,tsv,json}` (formula-hardened) + zero-JP sanitized `unity_jp_coverage.json` (`outcome: complete|partial|failed`, `exit_code: 0|2|1`, honest gap counters, bounded 500k unique-string digest tracking).

#### [MODIFY] `src/cli.py`
- Add `--export-unity-text PATH`, `--unity-overwrite`, `--include-non-japanese` (reusing `--export-dir`, `--export-format {csv,tsv,json,all}`, `--report-json`), plus `--typetree-path PATH` in PR 2.

### Component 4 — Opt-In User-Supplied TypeTree / DummyDll Provider & UI Prefab Text Extraction (`v1.0.121`)

#### [NEW] `src/typetree_provider.py`
- Zero bundled binaries or schemas; strictly read-only on user-supplied paths.
- `JsonTypeTreeProvider` (assembly-nested, flat class, object-wrapped, list-of-definition formats; `.dll` normalization; `64 MiB`/file, `128 MiB` total, `<= 2,000` files, `<= 50,000` nodes/class; symlink-escape guard).
- `DummyDllTypeTreeProvider` (non-recursive `*.dll`, `<= 500` files, `<= 256 MiB` total, lazy `TypeTreeGeneratorAPI` probe with truthful `unavailable_dependency` warning when absent).
- Process-local bounded cache (`maxsize=4`) + `attach_typetree_provider()` + `typetree_path_fingerprint()`.

#### [MODIFY] `src/monobehaviour_extractors.py`, `src/config.py`, `src/asset_bundle.py`, `src/dataminer.py`, `src/gui.py`
- UI prefab text component recognition (`UILabel`, `CustomUILabel`, `UIInput`, `TextMeshPro`, `TextMeshProUGUI`, `TMP_Text`, `TMP_InputField`, `UnityEngine.UI.Text`/`InputField`/`Dropdown`) with cycle-safe `GameObject`/`Transform` hierarchy path resolution (depth cap `64`) emitting `<bundle_stem>.uitext.json`.
- `RuntimeSettings.typetree_path: str = ""`, worker tuple threading with `typetree_fingerprint` cache scoping, and a compact opt-in `TypeTree / DummyDll:` row in Settings (`G-01..G-12`).

---

## Lead Pre-Tempering Audit Notes (6 Initial Deltas to Verify & Expand)

1. **Clean PR 1 (`v1.0.120`) vs PR 2 (`v1.0.121`) boundary:** Remove all dead `--typetree-path` / `typetree_path` / `typetree_provider` stubs from PR 1 so PR 1 is 100% self-contained; land all TypeTree/DummyDll wiring strictly in PR 2 (`v1.0.121`).
2. **Legacy `deserialize_story()` backward compatibility:** Do not polymorphically mutate scalar fields (`TITLE`/`SITUATION`/`OUTLINE`/`VO`/`GOTO`) into `list[str]` in legacy `deserialize_story()` (risks breaking downstream `Misora-Editor` and legacy `<story>.json` consumers). Keep legacy output contract strictly stable and put all lossless multi-speaker/repeated/all-opcode/raw-argument/EOF-warning extraction in the new lossless raw-command APIs.
3. **G-07 isolation, injective `entry_id`, streaming memory, and symmetric rollback in `src/unity_text_export.py`:** Strictly skip/reject `.cdb`, `.cdb.sig`, `.sig`, `.db`, `.sqlite` before `UnityPy.load()` during directory walks (explicitly reporting skipped non-Unity files in `unity_jp_coverage.json`); use `%`/`:`-escaped + `#occN` `entry_id` keyed by `(bundle_rel_path, serialized_file_key, path_id, field_path)`; stream per-bundle rows to staged files instead of holding 10,000 bundles in RAM; use symmetric overwrite rollback + symlink/dir guards + `--report-json` collision check + recursive zero-JP sanitization.
4. **Close silent truncation in `SubtitleData` and audit `inspect_bundle_details()` callers:** `SubtitleData` currently silently slices at `MAX_SUBTITLE_RECORDS = 10_000` / `MAX_SUBTITLE_TEXT_LENGTH = 20_000` — treat it with the same honest `truncated=True` / `partial` reporting as `ConstText`. Also audit all `inspect_bundle_details()` callers (GUI preview vs corpus + `BundleInspectionLimitError` 100k-field / 64 MiB hard ceilings) so raising default bounds does not degrade GUI responsiveness or turn partial bundles into fatal errors.
5. **Verify sniffer edge cases and actual `UnityPy 1.25.0` `typetree_generator` API:** Handle UTF-8 BOM before JSON `{`/`[` detection, Story arguments longer than `max_sniff_bytes` (4096), and non-UTF-8 encodings (e.g., UTF-16 BOM) honestly in `sniff_text_asset_payload()`. For PR 2, verify `UnityPy 1.25.0`'s exact `get_nodes_up(assembly, fullname)` return type (`TypeTreeNode` vs `list[TypeTreeNode]`) and assembly naming conventions.
6. **Quota-first execution split:** Smart Agent executes core coding + fast synthetic unit tests on modified/new modules in a clean new tab (given the Plan tab already hit 268.8K / 512K tokens), while Chores Agent runs version bumps, doc sync, full test sweeps (closing all `sqlite3.connect()` handles explicitly on Windows), live fixture acceptance, commit, and push.
