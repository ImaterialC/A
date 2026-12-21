# Kyouka LipSyncOthers Dialogue Discovery & Extraction — Plan Rev 2 (Tempered)

**Date:** 21 December 2026  
**Status:** Ready for Implementation (supersedes [Rev 1](2026-12-21-lipsyncothers-dialogue-export.md); tempered with confirmed decisions and verified test/contract guardrails)  
**Codebase baseline:** `origin/main` at `9c82cffcb3c39dbbfc0400885097427b091a2636` (`v1.0.131`; 4/4 CI checks passing, 0 open PRs; target `v1.0.132`)  
**Workspace rule:** Execute on a clean git worktree branched from `origin/main` (`9c82cffcb3c39dbbfc0400885097427b091a2636`, running `git fetch origin main` first if local `origin/main` lags). Leave the existing `D:\Kyouka-Asset-Explorer-Beta` checkout (`codex/m-09-4-simple-leaf-tabs` at `e71abdf4`) untouched.  
**Evidence inputs:**
- [Daring Tact 1413 dialogue provenance](../Reports/2026-12-21-daring-tact-1413-lipsync-source.md)
- [LipSyncOthers Stage 1 sample census](../Reports/2026-12-21-lipsyncothers-stage1-sample-census.md)

---

## Goal Description

Enable users to discover, preview, selectively acquire, and extract `Elements.LipSyncOthersData` dialogue in Kyouka Asset Explorer using Kyouka's existing structured MonoBehaviour and streaming Unity text corpus conventions — preserving original raw `.unity3d` bundles byte-for-byte, keeping `lines` verbatim (no synthetic trailing `\n`), and preserving sibling metadata (`voice_id`, `time`, `is_enable`, `face`) for alignment and downstream translation.

This Rev 2 plan re-evaluates and simplifies [Rev 1](2026-12-21-lipsyncothers-dialogue-export.md) against the completed **Stage 1 sample census** (25 cached bundles across `love`, `gacha`, `home`, and 7 other prefixes out of 2,519 rows in `lipsyncothers2_assetmanifest`) and the live `v1.0.131` architecture.

---

## Confirmed Design Decisions (Locked)

1. **Per-bundle output format (Option A):** Emit **one** atomic `<m_Name>.lipsync.json` (Schema v1) through the existing `_PendingMonoBehaviourOutput` + `_write_json_atomic` + `DerivativeLayoutSession` loop (matching `.subtitle.json`, `.consttext.json`, `.atlas.json`, and `.uitext.json`). Pair this with structured `unity_lipsyncothers` corpus export in `--export-unity-text` (`src/unity_text_export.py`) for bulk CSV/TSV/JSON with clean `source_text` and sibling metadata in `context`. No paired `.lipsync.txt`, no UTF-8 byte-offset index, no raw-bundle hashing during conversion, and no 2-file rollback machinery.
2. **Conversion toggle gating:** Gate `Elements.LipSyncOthersData` under existing `settings.enable_convert and settings.convert_text` with `_LIPSYNCOTHERS_PROFILES = _CONSTTEXT_PROFILES` (`ALL`, `TEXT_AND_STORY`, `TEXT_ONLY`), identical to `ConstTextScriptableObject` and `UIText`. No 7th conversion checkbox, no `config.py`/`preset_store.py`/`preset_capabilities.py` schema changes, and no new `--lipsyncothers` CLI flags.
3. **Discovery scope:**
   - Add one built-in preset **`Bond Dialogue (lipsync_love_)`** (`^lipsyncothers_lipsync_love_\d+\.unity3d$`, ~356 targets / ~1.5 MiB) to `src/cli.py` `PRESETS` (preset count `14 -> 15`).
   - Document `gacha` (`^lipsyncothers_lipsync_gacha_\d+\.unity3d$`, ~356 targets) in the preset description and `src/ui/quick_guide_dialog.py`.
   - Add the `lipsyncothers` prefix group to `_ASSET_PREFIX_GROUPS` in `src/cdn_explorer_tree.py`.
4. **Raw cleanup (`RawCleanup`) & retry queue parity:**
   - Match `ConstText`, `SubtitleData`, `UIAtlas`, and `UIText`: call `note_output(target_path)` on clean complete conversion and call `veto_cleanup()` on stripped TypeTree, invalid shape, malformed rows, truncation, or write errors. (Raw files are always preserved by default; one-shot cleanup only runs on explicit per-run opt-in.)
   - Keep `src/dataminer.py` and `_failed_record_identity()` unchanged (no LipSync-only discriminator hack in `failed_tasks.json`).

---

## Summary of Simplifications vs. Rev 1

| Area | Rev 1 Design | Rev 2 (Locked) |
| :--- | :--- | :--- |
| **Per-bundle output** | Paired `.lipsync.txt` + byte-offset `.lipsync.json` + TXT/raw SHA-256 + 2-phase rollback writer | Single atomic `<m_Name>.lipsync.json` (Schema v1) via `_write_json_atomic` |
| **Corpus export** | Left `src/unity_text_export.py` untouched | Reuses pure `extract_lipsyncothers_records()` in `export_unity_bundle_texts()` (`source_table="unity_lipsyncothers"`, `category_key="lipsyncothers"`) |
| **Settings / UI / CLI** | New 7th `convert_lipsyncothers` checkbox everywhere + `--lipsyncothers`/`--no-lipsyncothers` CLI flags | Reuses `enable_convert and convert_text` (`_LIPSYNCOTHERS_PROFILES = _CONSTTEXT_PROFILES`) + updated tooltips/Quick Guide |
| **Failure queue & cleanup** | Custom LipSync converter discriminator in `failed_tasks.json`; unconditional `veto_cleanup()` on success | Standard `failed_tasks.json` untouched; `veto_cleanup()` on degraded/malformed/truncated/stripped paths only |
| **Record types** | Assumed `is_enable: bool` | Preserves observed Stage 1 types: `voice_id: str`, `lines: str`, `time: str`, `is_enable: int` (accepting `int`/`bool`), `face: list[dict]` (`Time: float`, `Skin: str`) |
| **Discovery** | `love` preset only; Explorer ungrouped | `Bond Dialogue (lipsync_love_)` preset + Quick Guide `gacha` note + `lipsyncothers` group in `src/cdn_explorer_tree.py` |

---

## Verified Implementation Guardrails

> [!IMPORTANT]
> Every guardrail below was verified directly against `origin/main` (`9c82cff`, `v1.0.131`) source and tests:

1. **Exact `unity_text_export.py` entry point (`src/unity_text_export.py:610`):** The public streaming exporter function is `export_unity_bundle_texts()` (update `category_counts` in both `_base_failed_report()` and `export_unity_bundle_texts()`).
2. **Quick Guide strict 1:1 backtick rule (`tests/test_quick_guide_dialog.py:254-262`):** `re.findall(r"`([^`]+)`", all_body_text)` must equal `{DELTA_PRESET["label"], *(p["label"] for p in PRESETS)}` with count `1` each. Wrap **only** `` `Bond Dialogue (lipsync_love_)` `` in backticks inside `src/ui/quick_guide_dialog.py`; write `lipsync_gacha_` and `.lipsync.json` as plain text **without** backticks.
3. **`PRESETS` `cp1252` encoding constraint (`tests/test_preset_resolver.py:354-358`):** Every preset `label` and `desc` is checked with `.encode("cp1252")` and must not contain `★` or non-`cp1252` glyphs (use ASCII `->` / `-`, never `→`).
4. **`BundleContentSummary.matches()` contract (`src/bundle_content_index.py:81-119`, `src/asset_bundle.py:624-632`, `src/dataminer.py:3654-3658`):**
   - For JP-bearing `love` and `gacha` bundles (`parsed_script_objects=1, text_assets=1, unparsed_script_objects=0, scan_status="complete"`), `matches()` returns `True` for `ALL`, `TEXT_AND_STORY`, and `TEXT_ONLY`.
   - For non-JP `home` and sampled `other` bundles (`parsed_script_objects=1, text_assets=0, unparsed_script_objects=0, scan_status="complete"`):
     - Under `ALL`, Stage 2 content filtering is inactive (`content_filtering_active = content_profile != "all"`), so bundles pass directly to Stage 3 and extract `.lipsync.json`.
     - Under `TEXT_ONLY` / `TEXT_AND_STORY`, `matches()` returns `False`, so Stage 2 intentionally filters out confirmed non-Japanese bundles.
   - **Do not** alter `BundleContentSummary.matches()` or `AssetBundle.inspect_bundle_details()` to count non-JP `LipSyncOthersData` as `text_assets`. Keep existing content-index invariants intact and cover this exact distinction in tests.
5. **Zero-JP source hygiene (`tests/test_cdn_explorer_tree.py:140-152`, `tests/test_gui_localization.py:69`, `tests/test_preset_capabilities_and_ui.py:630`, `tests/test_unity_text_export.py:1264`):** Keep all modified `src/` files and new synthetic test code free of raw Japanese characters (use `\uXXXX` escapes in synthetic test strings), and keep `unity_jp_coverage.json` strictly zero-JP.
6. **Compound-extension parity (`src/derivative_layout.py:186-194` vs `src/monobehaviour_extractors.py:427-435`):** Align `_split_derivative_name()` with `_split_compound_ext()` by including `".consttext.json"`, `".uitext.json"`, and `".lipsync.json"` alongside `".atlas.txt"`, `".atlas.json"`, and `".subtitle.json"`.

---

## Architecture Overview

```mermaid
flowchart LR
    B["Raw .unity3d bundle (preserved byte-intact)"] --> P["Pure extractor: extract_lipsyncothers_records(tree) in src/monobehaviour_extractors.py"]
    P -->|"Ordinary / Local Conversion (enable_convert & convert_text)"| J["Atomic single file: m_Name.lipsync.json (Schema v1) via DerivativeLayoutSession"]
    P -->|"Streaming Corpus Export (--export-unity-text / export_unity_bundle_texts)"| E["unity_jp_text.{csv,tsv,json} (source_table=unity_lipsyncothers, clean source_text + sibling context)"]
    M["lipsyncothers2_assetmanifest"] --> PR["Preset: Bond Dialogue (lipsync_love_) in src/cli.py + Quick Guide + Explorer group"]
```

---

## Proposed Changes

Delivered in **three focused steps** within **one PR** (version bump `1.0.131 -> 1.0.132`, recalculated from live `main` before promotion).

---

### Step 1 — Pure `Elements.LipSyncOthersData` Extractor & `.lipsync.json` Pipeline

#### [MODIFY] `src/monobehaviour_extractors.py`

1. **Constants & frozen result dataclass** (mirroring `ConstTextExtractionResult` at lines 154–168):
   - `LIPSYNCOTHERS_SCHEMA_VERSION = 1`
   - `MAX_LIPSYNCOTHERS_RECORDS = 10_000`
   - `MAX_LIPSYNCOTHERS_TEXT_LENGTH = 65_536`
   - `MAX_LIPSYNCOTHERS_TOTAL_TEXT_BYTES = 16 * 1024 * 1024`
   - `MAX_LIPSYNCOTHERS_FACE_ITEMS = 256`
   - `_LIPSYNCOTHERS_PROFILES = _CONSTTEXT_PROFILES` (`ALL`, `TEXT_AND_STORY`, `TEXT_ONLY`)
   - `@dataclass(frozen=True) class LipSyncOthersExtractionResult`:
     - `records: tuple[dict[str, Any], ...]`
     - `record_count: int`
     - `japanese_record_count: int`
     - `disabled_record_count: int`
     - `empty_lines_count: int`
     - `invalid_row_count: int`
     - `oversized_text_count: int`
     - `truncated: bool`
     - `truncation_reasons: tuple[str, ...]`
     - `valid_shape: bool`

2. **Pure extraction function `extract_lipsyncothers_records(tree, *, max_records=..., max_text_length=..., max_total_text_bytes=..., max_face_items=...) -> LipSyncOthersExtractionResult`:**
   - Zero file I/O, logging, or `veto_cleanup()` side effects (reused by `src/unity_text_export.py` and unit tests).
   - Requires `recordList` to be a non-string/non-bytes `Sequence`; otherwise returns `valid_shape=False`.
   - Empty `recordList` (`[]`) is valid (`valid_shape=True`, `record_count=0`).
   - Iterates `recordList` in serialized order without filtering by `is_enable` or deduplicating:
     - Enforces `max_records` (adds `"max_records"` truncation reason and stops).
     - Each row must be a `Mapping` with `"lines"` present as `str`; non-mapping or missing/non-string `lines` increments `invalid_row_count`.
     - Enforces `max_text_length` per record and `max_total_text_bytes` aggregate UTF-8 byte budget (adds `"max_text_length"` / `"max_total_text_bytes"`, increments `oversized_text_count`, never silently slices dialogue).
     - Preserves `lines` **verbatim** (literal `\n`, physical CR/LF, empty strings, whitespace, punctuation, non-Japanese text; never appends trailing `\n`).
     - Preserves sibling fields faithfully:
       - `voice_id`: `str` when `str`, non-bool `int` when `int`, `None` when missing (distinguishes missing from `""`).
       - `time`: `str` (or finite `int`/`float`) when present, `None` when missing.
       - `is_enable`: `int` as `int` (Stage 1 observed `1`), `bool` as `bool`, `None` when missing. Increments `disabled_record_count` when `is_enable == 0` or `is_enable is False`.
       - `face`: if present as non-string `Sequence`, copies up to `max_face_items` mapping entries preserving `{"Time": float, "Skin": str}` (finite float check on `Time`, bounded string on `Skin`); adds `"max_face_items"` truncation reason if clipped; `None` when missing.
     - Tracks `japanese_record_count` via `contains_japanese_text(lines)` and `empty_lines_count` when `lines == ""`.

3. **Payload builder `_build_lipsyncothers_payload(...)` & dispatcher hook in `extract_monobehaviour_structures(...)`:**
   - Gate helper `_is_lipsyncothers_enabled(settings, content_profile)`:
     ```python
     def _is_lipsyncothers_enabled(
         settings: RuntimeSettings | None,
         content_profile: str,
     ) -> bool:
         if content_profile not in _LIPSYNCOTHERS_PROFILES:
             return False
         if settings is None:
             return True
         return bool(settings.enable_convert and settings.convert_text)
     ```
   - Exact script recognition (never gated on filename or manifest):
     ```python
     is_lipsyncothers = (
         script_namespace == "Elements"
         and script_name == "LipSyncOthersData"
     )
     ```
   - Checks `_is_lipsyncothers_enabled` (`skipped += 1` when disabled), then `has_game_specific_typetree(...)` (warns + `veto_cleanup()` if stripped/missing), then `read_monobehaviour_typetree_checked(...)`.
   - Builds Schema v1 `<m_Name>.lipsync.json` (`path_id` stored as decimal string to prevent 64-bit IEEE-754 precision loss in JSON consumers):
     ```json
     {
       "schema_version": 1,
       "source_type": "Elements.LipSyncOthersData",
       "name": "lipsync_love_1413",
       "source_bundle": "lipsyncothers_lipsync_love_1413.unity3d",
       "serialized_file": "CAB-d5a741368488a268b099c3c2919091a9",
       "path_id": "529806039926934768",
       "record_count": 11,
       "japanese_record_count": 11,
       "disabled_record_count": 0,
       "empty_lines_count": 0,
       "invalid_row_count": 0,
       "oversized_text_count": 0,
       "truncated": false,
       "truncation_reasons": [],
       "records": [
         {
           "index": 0,
           "voice_id": "141300101",
           "lines": "...",
           "time": "...",
           "is_enable": 1,
           "face": [
             { "Time": 0.0, "Skin": "..." }
           ]
         }
       ]
     }
     ```
   - On `not result.valid_shape`: calls `veto_cleanup()`, logs bounded warning, skips emitting partial JSON.
   - On `result.truncated` or `result.invalid_row_count > 0`: calls `veto_cleanup()`, logs bounded warning (matching `_build_consttext_payload`).
   - On clean complete extraction: writes via existing `_write_json_atomic` + `note_output(target_path)`.
   - Applies `regex` (File Filter) to `out_filename = f"{_sanitize_filename(obj_name)}.lipsync.json"`, then appends `_PendingMonoBehaviourOutput` with `source_identity=f"monobehaviour|{bundle_raw_path}|{sf_or_idx}|{path_id}|LipSyncOthersData"`.
   - Extends `_split_compound_ext()` with `".lipsync.json"`.
   - Exports `LIPSYNCOTHERS_SCHEMA_VERSION`, `LipSyncOthersExtractionResult`, `extract_lipsyncothers_records`, and `MAX_LIPSYNCOTHERS_*` constants in `__all__`.

#### [MODIFY] `src/derivative_layout.py`

- Extend `_split_derivative_name()` (`src/derivative_layout.py:186-194`) compound extension tuple to:
  ```python
  (".atlas.txt", ".atlas.json", ".subtitle.json", ".consttext.json", ".uitext.json", ".lipsync.json")
  ```

---

### Step 2 — Structured Corpus Export in `src/unity_text_export.py`

#### [MODIFY] `src/unity_text_export.py`

1. Import `extract_lipsyncothers_records` from `.monobehaviour_extractors`.
2. Add `"lipsyncothers": 0` to `category_counts` in both `_base_failed_report()` and `export_unity_bundle_texts()`.
3. Add a structured `Elements.LipSyncOthersData` branch right alongside `ConstTextScriptableObject` and `SubtitleData` (before the generic `unity_monobehaviour` fallback):
   - Calls `extract_lipsyncothers_records(tree, max_text_length=CORPUS_EXTRACTION_BOUNDS.max_text_length)`.
   - When `ls_res.valid_shape`:
     - Propagates `ls_res.truncated` / `ls_res.invalid_row_count > 0` into `bundle_status = "partial"`, `truncated_objects`, and `truncation_reasons_set`.
     - For each record in `ls_res.records`:
       - Applies the same `include_non_japanese` / `contains_japanese_text` filter used by `unity_consttext` and `unity_subtitle` (skipping blank `""` rows in corpus tables; `.lipsync.json` preserves empty strings).
       - Emits rows with:
         - `source_table="unity_lipsyncothers"`
         - `category_key="lipsyncothers"`
         - `record_key=f"{bundle_rel_path}::{object_name or path_id}[{rec['index']}]"`
         - `record_title=object_name or bundle_path.name`
         - `full_field_path=f"recordList[{rec['index']}].lines"`
         - `source_text=lines_val` (100% verbatim)
         - `context`:
           ```python
           {
               "bundle_rel_path": bundle_rel_path,
               "serialized_file": sf_key,
               "path_id": path_id,
               "object_name": object_name,
               "record_index": rec["index"],
               "voice_id": rec["voice_id"],
               "time": rec["time"],
               "is_enable": rec["is_enable"],
               "face": rec["face"],
           }
           ```
   - Falls through to generic `unity_monobehaviour` only if `not ls_res.valid_shape`.

---

### Step 3 — Discovery Preset, Explorer Grouping, UI Copy & Documentation

#### [MODIFY] `src/cli.py`

- Add one built-in preset to `PRESETS` immediately after `UI & System Text (consttext)` (keeps `Master Data (CDB)` first and `Custom` last; preset count `14 -> 15`; ASCII/`cp1252`-safe):
  ```python
  {
      "label": "Bond Dialogue (lipsync_love_)",
      "manifest_filter": r"^lipsyncothers2_assetmanifest$",
      "assetbundle_filter": r"^lipsyncothers_lipsync_love_\d+\.unity3d$",
      "file_filter": "",
      "cdn": "a/",
      "desc": (
          "Character bond dialogue bundles from lipsyncothers2_assetmanifest (~356 targets / ~1.5 MiB). "
          "Narrow AssetBundle Filter to a unit ID (e.g. 1413) or swap 'love' for 'gacha' (~356 targets). "
          "Enable TextAssets (.txt) conversion to export structured .lipsync.json files."
      ),
  },
  ```

#### [MODIFY] `src/cdn_explorer_tree.py`

- Add a `lipsyncothers` group entry to `_ASSET_PREFIX_GROUPS` (zero raw JP characters, no Tkinter/UnityPy imports):
  ```python
  (
      "lipsyncothers",
      ("lipsyncothers",),
      "LipSync Dialogue (lipsyncothers)",
      "a/lipsyncothers_*",
      "Character bond, gacha, and UI lip-sync dialogue bundles.",
  ),
  ```

#### [MODIFY] `src/gui.py`, `src/ui/download_right_panel.py`, `src/ui/quick_guide_dialog.py`

- Update the `convert_text` tooltip in `src/gui.py` (line 2824) and `src/ui/download_right_panel.py` (line 97) to include `.lipsync.json` alongside `.consttext.json`, `.atlas.json`, and `.subtitle.json`.
- Add one bullet in `src/ui/quick_guide_dialog.py` under *Bulk Translation & UI Assets (Download Presets)* wrapping **only** `` `Bond Dialogue (lipsync_love_)` `` in backticks (no backticks on `lipsync_gacha_` or `.lipsync.json`):
  ```python
  "• Bond & gacha dialogue: `Bond Dialogue (lipsync_love_)` (~1.5 MiB; swap love for gacha in AssetBundle Filter for gacha lines; enable TextAssets (.txt) to export .lipsync.json).\n"
  ```

#### [MODIFY] `docs/ledger/UNITY_PIPELINE.md` (plus version bump files on PR promotion)

- Document `Elements.LipSyncOthersData` (`<m_Name>.lipsync.json`, Schema v1) under `src/monobehaviour_extractors.py` and mention `unity_lipsyncothers` under *Streaming Unity text corpus export*.
- At PR promotion, recalculate next patch version from live `main` (`1.0.132` from `1.0.131`) and update `src/__init__.py`, `README.md`, and `LEDGER.md` together per `AGENTS.md`.

#### Explicit Non-Goals (Unchanged Files)
- `src/config.py`, `src/preset_store.py`, `src/preset_capabilities.py`, `src/ui/local_converter_tab.py` — untouched.
- `src/dataminer.py` — untouched.
- `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/story_deserializer.py` — untouched.
- No `UnityEngine.TextMesh` reader.

---

## Verification Plan

### Automated Tests (ASCII / `\uXXXX`-only Synthetic Strings)

1. **`tests/test_monobehaviour_extractors.py`:**
   - Pure `extract_lipsyncothers_records()` unit tests:
     - Valid multi-record `recordList` preserving verbatim `lines` (literal `\n`, physical `\r\n` / `\n`, empty `""`, `\uXXXX` JP, non-JP), serialized order, `voice_id`, `time`, `is_enable` as `int` (`1`/`0`) and `bool` (`True`/`False`), and `face` (`[{"Time": float, "Skin": str}]`).
     - Disabled (`is_enable=0` / `False`) and duplicate `lines` / `voice_id` records preserved in order (`[1, 0, 1]` with repeated text -> 3 records, `disabled_record_count == 1`).
     - Empty `recordList: []` -> `valid_shape=True`, `record_count=0`.
     - Missing/non-list `recordList` -> `valid_shape=False`, `veto_cleanup()` called, no file written.
     - Malformed rows, over-length `lines`, aggregate byte cap, `max_records` cap, and `max_face_items` cap -> bounded output, `truncated=True` / `invalid_row_count > 0`, `veto_cleanup()` called.
   - Integration through `AssetBundle.extract_matching()` / `extract_monobehaviour_structures()`:
     - Recognized by `Elements.LipSyncOthersData` regardless of bundle filename (`love`, `gacha`, `home`, custom).
     - Unrelated script inside `lipsyncothers_lipsync_love_1413.unity3d` produces no `.lipsync.json`.
     - Stripped TypeTree warns, calls `veto_cleanup()`, and preserves raw bundle / sibling assets.
     - Gating: `enable_convert=False`, `convert_text=False`, `IMAGES_ONLY`/`SPINE_ONLY`/`STORY_ONLY` skip cleanly; `ALL`/`TEXT_AND_STORY`/`TEXT_ONLY` with `convert_text=True` extract; `File Filter` matches `.lipsync.json` basename.
     - `RawCleanup` parity: `note_output()` called on clean complete write; `veto_cleanup()` called on degraded/malformed/truncated/stripped paths.
     - Layout: `flatten_extracted_output`, `prefix_extracted_filenames`, Skip vs Overwrite, collision disambiguation, Windows 260-char ceiling preserving `.lipsync.json` (and `.consttext.json`/`.uitext.json`).
     - Cancellation before write leaves no output; disk write error surfaces in `errors` without touching raw bytes.
   - Explicit `BundleContentSummary.matches()` regression check confirming `parsed_script_objects=1, text_assets=0` returns `False` under `TEXT_ONLY`/`TEXT_AND_STORY` while `text_assets=1` returns `True`.

2. **`tests/test_unity_text_export.py`:**
   - `export_unity_bundle_texts()` emits `source_table="unity_lipsyncothers"`, `category_key="lipsyncothers"`, `full_field_path="recordList[i].lines"`, verbatim `source_text`, and `voice_id`/`time`/`is_enable`/`face` in `context`.
   - `category_counts["lipsyncothers"]` increments accurately; `unity_jp_coverage.json` and report dict remain strictly zero-JP.
   - `--include-non-japanese` excludes non-JP `home`-like rows by default and includes them when enabled.

3. **Preset, Explorer & UI contract tests:**
   - Update preset count (`14 -> 15`) and add resolution/capability/localization/Quick Guide/Explorer assertions in:
     - `tests/test_preset_resolver.py`
     - `tests/test_preset_capabilities_and_ui.py`
     - `tests/test_quick_guide_dialog.py`
     - `tests/test_gui_localization.py`
     - `tests/test_cdn_explorer_tree.py`

4. **Validation commands (on the clean worktree):**
   ```powershell
   py -3.12 -m unittest tests.test_monobehaviour_extractors tests.test_unity_text_export tests.test_preset_resolver tests.test_preset_capabilities_and_ui tests.test_quick_guide_dialog tests.test_gui_localization tests.test_cdn_explorer_tree
   py -3.12 -m unittest discover -s tests
   py -3.12 -m compileall -q src tests
   ```

### Isolated Real-Sample Verification (Read-Only Copy Only)

- Copy cached `lipsyncothers_lipsync_love_1413` (under manifest name `lipsyncothers_lipsync_love_1413.unity3d`), one cached `gacha` bundle, and one cached `home` bundle into an isolated temporary directory (never mutating game cache or repo).
- Verify raw SHA-256 before and after:
  1. Local conversion (`enable_convert=True, convert_text=True`) -> verifies `lipsync_love_1413.lipsync.json` has all 11 records in index order, byte-identical `lines` (no appended `\n`), exact `voice_id` map (`141300101`–`141300703`), `is_enable: 1`, and `face` list; verifies `gacha` and `home` `.lipsync.json` outputs cleanly.
  2. `py -3.12 kyouka_asset_explorer.py --export-unity-text <tmp_dir> --export-dir <out_dir> --export-format all` -> confirms `unity_lipsyncothers` rows for `love` (11 rows) and `gacha` (1+ rows), 0 rows for `home` by default (non-JP), `voice_id`/`time`/`is_enable`/`face` in `context`, and zero Japanese characters in `unity_jp_coverage.json`.
- Preview `Bond Dialogue (lipsync_love_)` against manifest `10071810` -> confirms 356 targets (excluding `home`, `gacha`, and other prefixes); narrowing AssetBundle Filter to `1413` previews 1 target.
- Report real-sample coverage separately from synthetic coverage (disabled `is_enable == 0`, physical CR/LF, empty `lines`, stripped TypeTrees, malformed rows).
