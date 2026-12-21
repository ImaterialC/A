# Kyouka LipSyncOthers Dialogue Discovery & Extraction — Plan Rev 2

**Date:** 21 December 2026  
**Status:** Proposed (re-evaluates and supersedes [Rev 1](2026-12-21-lipsyncothers-dialogue-export.md))  
**Codebase baseline:** `origin/main` at `9c82cffcb3c39dbbfc0400885097427b091a2636` (`v1.0.131`; 4/4 CI checks passing, 0 open PRs; local checkout left untouched on `codex/m-09-4-simple-leaf-tabs` at `e71abdf4`)  
**Evidence inputs:**
- [Daring Tact 1413 dialogue provenance](../Reports/2026-12-21-daring-tact-1413-lipsync-source.md)
- [LipSyncOthers Stage 1 sample census](../Reports/2026-12-21-lipsyncothers-stage1-sample-census.md)

---

## Goal Description

Enable users to discover, preview, selectively acquire, and extract `Elements.LipSyncOthersData` dialogue in Kyouka Asset Explorer using Kyouka's existing structured MonoBehaviour and streaming Unity text corpus conventions — preserving original raw `.unity3d` bundles byte-for-byte, keeping `lines` verbatim (no synthetic trailing `\n`), and preserving sibling metadata (`voice_id`, `time`, `is_enable`, `face`) for alignment and downstream translation.

This Rev 2 plan critically re-evaluates [Rev 1](2026-12-21-lipsyncothers-dialogue-export.md) against:
1. The completed **Stage 1 sample census** (25 cached bundles across `love`, `gacha`, `home`, and 7 other prefixes out of 2,519 rows in `lipsyncothers2_assetmanifest`), and
2. The actual architecture of `src/monobehaviour_extractors.py`, `src/unity_text_export.py`, `src/derivative_layout.py`, `src/config.py`, `src/cli.py`, `src/raw_cleanup.py`, and `src/dataminer.py` at `v1.0.131`.

---

## Candid Assessment of Rev 1 (What Changed & Why)

Rev 1 got the core safety invariants right (script-identity recognition rather than filename gating, verbatim `lines` preservation, no `TextMesh` reader, no inventory schema bump, keeping all records in serialized order). However, inspecting the live codebase alongside the Stage 1 census shows that **four major pieces of Rev 1 are over-engineered or actively fight Kyouka's existing patterns**:

| Area | Rev 1 Design | Reality in `v1.0.131` + Stage 1 Census | Rev 2 Simplification |
| :--- | :--- | :--- | :--- |
| **Per-bundle output format & writer** | Paired `.lipsync.txt` + `.lipsync.json` with UTF-8 byte offsets, TXT SHA-256, raw bundle SHA-256, 2-file reservation, orphan/digest conflict checks, and 2-phase rollback writer | All 4 existing structured MonoBehaviour extractors (`UIAtlas`, `SubtitleData`, `ConstTextScriptableObject`, `UIText`) write **one** atomic JSON file via `_write_json_atomic`. Stage 1 confirmed 84/84 sampled `love`/`gacha` records use literal `\n` (0 physical CR/LF bytes), and JSON encodes literal `\n`, CR/LF, empty strings, and Unicode 100% losslessly in one atomic file. Meanwhile 1,807/2,519 bundles (`home`/`other`) had 0 JP strings and 80+ duplicates, making mandatory `.txt` sidecars noisy. | Emit **one** atomic `<m_Name>.lipsync.json` (Schema v1) through the existing `_PendingMonoBehaviourOutput` + `_write_json_atomic` + `DerivativeLayoutSession` loop. Eliminate byte-offset math, sidecar hashing, and 2-file rollback machinery. |
| **Corpus / table export (`--export-unity-text`)** | Explicitly left `src/unity_text_export.py` untouched ("generic export omits sibling voice IDs and timing") | `src/unity_text_export.py` already has dedicated structured branches (`unity_consttext`, `unity_subtitle`, `unity_uitext`) that reuse the pure extractor functions from `src/monobehaviour_extractors.py` and attach sibling metadata to `context` while keeping `source_text` clean of inline IDs. | Wire the pure `extract_lipsyncothers_records()` into `src/unity_text_export.py` (`source_table="unity_lipsyncothers"`, `category_key="lipsyncothers"`). Gives users clean CSV/TSV/JSON corpus search & diff across 1 or 356 bundles with `voice_id`, `time`, `is_enable`, `face` in `context`. |
| **Settings, UI & CLI surface** | New 7th boolean `convert_lipsyncothers` (default `True`) across `config.py`, `preset_store.py`, `preset_capabilities.py`, `gui.py`, `download_right_panel.py`, `local_converter_tab.py`, Spine helper, plus `--lipsyncothers` / `--no-lipsyncothers` CLI flags | **None** of `UIAtlas`, `SubtitleData`, `ConstText`, or `UIText` has its own top-level checkbox. `ConstText` and `UIText` are both gated by `enable_convert and convert_text` (`ALL`, `TEXT_AND_STORY`, `TEXT_ONLY`). `src/cli.py` has **no** per-converter CLI flags at all (`--text`, `--storydata`, `--images`, `--spine` do not exist — only `--convert` / `--no-convert`). | Gate `Elements.LipSyncOthersData` under `settings.enable_convert and settings.convert_text` (`_LIPSYNCOTHERS_PROFILES = _CONSTTEXT_PROFILES`). Update `convert_text` tooltips/Quick Guide. Zero config/preset schema churn, zero Spine-helper leak risk, zero UI clutter. |
| **Failure-queue identity & `veto_cleanup()`** | Add a LipSync-only converter discriminator to `_failed_record_identity()` in `src/dataminer.py`; call `veto_cleanup()` unconditionally even on successful conversion | All 25/25 sampled `lipsyncothers2_assetmanifest` bundles contain **only 3 objects** (`MonoBehaviour`, `MonoScript`, `AssetBundle` — no textures/TextAssets; not mixed bundles). Across the entire repo, `veto_cleanup()` is only called on degraded/malformed/truncated/unreadable paths; clean outputs call `note_output()`, and one-shot cleanup is opt-in and off by default. | Do **not** hack a LipSync-only discriminator into `failed_tasks.json` (if converter-scoped failure identity is ever wanted for mixed bundles, fix it generally across all Unity converters in a separate PR). Call `veto_cleanup()` on degraded/malformed/truncated/stripped paths like `ConstText`/`SubtitleData`. |
| **Record field types** | Assumed `is_enable` is `bool` (`[true, false, true]`) | Stage 1 census observed exact 5-field records across all 25 samples: `voice_id: str`, `lines: str`, `time: str`, **`is_enable: int`** (`1`), `face: list[dict]` (`{"Time": float, "Skin": str}`). | Preserve observed `int`/`bool` on `is_enable` (do not lossily coerce unknown integers to bool), validate/bound `face` entries, and preserve `voice_id`/`lines`/`time` as strings. |
| **Family discovery scope** | Assumed only `love_1413` had verified JP dialogue; deferred `gacha` | Stage 1 census verified **both `love` (356 bundles, 79/79 JP) and `gacha` (356 bundles, 5/5 JP)** contain Japanese `lines`, while `home` (357 bundles, 0/85 JP) and 10 sampled `other` bundles had 0 JP. | Add the narrow `love` preset (`Bond Dialogue (lipsync_love_)`) and document `gacha` (`^lipsyncothers_lipsync_gacha_\d+\.unity3d$`) in Quick Guide — or optionally add a `gacha` preset too (see Open Questions). Also note an optional small `cdn_explorer_tree.py` prefix group so Explorer doesn't bury all 2,519 bundles under uncategorized. |

> [!TIP]
> **Also spotted in `src/derivative_layout.py`:** `_split_derivative_name()` (`src/derivative_layout.py:186-194`) currently recognizes `(".atlas.txt", ".atlas.json", ".subtitle.json")` while `_split_compound_ext()` (`src/monobehaviour_extractors.py:427-435`) recognizes `(".atlas.json", ".subtitle.json", ".consttext.json", ".uitext.json")`. Adding `.lipsync.json` is a clean moment to keep both compound-extension lists aligned (including `.consttext.json` and `.uitext.json`) so Windows 260-char truncation and collision suffixes preserve compound extensions consistently.

---

## User Review Required & Open Questions

> [!IMPORTANT]
> Please confirm these 4 concise product/design choices before implementation begins. Recommended defaults are marked **(Recommended)**.

1. **Per-bundle output format:**
   - **(Recommended) Option A — Single `.lipsync.json` + structured `--export-unity-text` CSV/TSV/JSON:** Matches `.subtitle.json`, `.consttext.json`, `.atlas.json`, and `.uitext.json` 1-for-1. Uses existing single-file atomic writes; bulk plain-text searching/diffing goes through `--export-unity-text` (`unity_jp_text.{csv,tsv,json}`).
   - **Option B — `.lipsync.json` plus a secondary plain `.lipsync.txt`:** Only if you specifically want a per-bundle Notepad-readable `.txt` directly in the converted folder. Even under Option B, drop Rev 1's byte-offset + TXT-SHA-256 coupling (`.lipsync.json` already stores lossless `lines` directly).

2. **Conversion toggle gating:**
   - **(Recommended)** Gate under existing `convert_text` (`enable_convert and convert_text`, profiles `ALL`, `TEXT_AND_STORY`, `TEXT_ONLY`), identical to `ConstTextScriptableObject` and `UIText`.
   - Alternative: Keep Rev 1's dedicated 7th `convert_lipsyncothers` checkbox across Settings/Download/Local Converter/presets (not recommended — creates UI/config sprawl for one MonoBehaviour class).

3. **Preset scope (`love` vs `love` + `gacha`) and Explorer group:**
   - **(Recommended)** Add 1 built-in preset **`Bond Dialogue (lipsync_love_)`** (`^lipsyncothers_lipsync_love_\d+\.unity3d$`, ~356 targets / ~1.5 MiB) and note `gacha` (`^lipsyncothers_lipsync_gacha_\d+\.unity3d$`, ~356 targets) in Quick Guide. Optionally add a `lipsyncothers` prefix group in `src/cdn_explorer_tree.py` so Explorer browses all 2,519 bundles cleanly.
   - Alternative: Add two built-in presets (`Bond Dialogue (lipsync_love_)` and `Gacha Dialogue (lipsync_gacha_)`).

4. **One-shot raw cleanup (`RawCleanup`) behavior on clean LipSyncOthers conversion:**
   - **(Recommended)** Match `ConstText`, `SubtitleData`, `UIAtlas`, and `UIText`: call `note_output()` on clean complete conversion and call `veto_cleanup()` on any stripped TypeTree, invalid shape, malformed row, truncation, or write error. (Raw files are always preserved by default; cleanup only runs if the user explicitly checks the non-persisted one-shot delete box.)
   - Alternative: Unconditionally call `veto_cleanup()` for all `LipSyncOthersData` bundles so even explicit one-shot cleanup can never delete a LipSyncOthers `.unity3d`.

---

## Architecture Overview

```mermaid
flowchart LR
    B["Raw .unity3d bundle<br/>(preserved byte-intact)"] --> P["Pure extractor:<br/>extract_lipsyncothers_records(tree)<br/>in src/monobehaviour_extractors.py"]
    P -->|"Ordinary / Local Conversion<br/>(enable_convert & convert_text)"| J["Atomic single file:<br/>&lt;m_Name&gt;.lipsync.json (Schema v1)<br/>via DerivativeLayoutSession"]
    P -->|"Streaming Corpus Export<br/>(--export-unity-text)"| E["unity_jp_text.{csv,tsv,json}<br/>source_table='unity_lipsyncothers'<br/>clean source_text + sibling context"]
    M["lipsyncothers2_assetmanifest"] --> PR["Preset: Bond Dialogue (lipsync_love_)<br/>src/cli.py + Quick Guide"]
```

---

## Proposed Changes

Implementation collapses Rev 1's five stages into **three focused steps** delivered in **one PR** (recalculating the next `1.0.x` patch version from live `main` at promotion time; currently `1.0.132` from `9c82cff` `v1.0.131`).

---

### Step 1 — Pure `Elements.LipSyncOthersData` Extractor & `.lipsync.json` Conversion Pipeline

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
   - Zero file I/O, logging, or `veto_cleanup()` side effects (safe to reuse in `unity_text_export.py` and unit tests).
   - Requires `recordList` to be a non-string/non-bytes `Sequence`; otherwise returns `valid_shape=False`.
   - Empty `recordList` (`[]`) is valid (`valid_shape=True`, `record_count=0`).
   - Iterates `recordList` in serialized order without filtering by `is_enable` or deduplicating:
     - Enforces `max_records` (adds `"max_records"` truncation reason and stops).
     - Each row must be a `Mapping` with `"lines"` present as `str`; non-mapping or non-string/missing `lines` increments `invalid_row_count`.
     - Enforces `max_text_length` per record and `max_total_text_bytes` UTF-8 aggregate budget (adds `"max_text_length"` / `"max_total_text_bytes"`, increments `oversized_text_count`, never silently slices dialogue).
     - Preserves `lines` **verbatim** (literal `\n`, physical CR/LF, empty strings, whitespace, punctuation, non-Japanese text; never appends trailing `\n`).
     - Preserves sibling fields faithfully:
       - `voice_id`: `str` if present as `str` (or `None` if missing; stringify scalar ints only if non-bool int? Better: preserve `str` when `str`, `int` when non-bool `int`, `None` when missing — distinguishes missing from empty string `""`).
       - `time`: preserve `str` (or finite `int`/`float`) when present, `None` when missing.
       - `is_enable`: preserve `int` as `int` (Stage 1 observed `1`), `bool` as `bool`, `None` when missing. Count `disabled_record_count` when `is_enable == 0` or `is_enable is False`.
       - `face`: if present as non-string `Sequence`, copy up to `max_face_items` dict entries preserving `{"Time": float, "Skin": str}` (finite float check on `Time`, bounded string on `Skin`); record `"max_face_items"` truncation if clipped; `None` if missing.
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
   - Recognition (exact script identity, independent of filename/manifest):
     ```python
     is_lipsyncothers = (
         script_namespace == "Elements"
         and script_name == "LipSyncOthersData"
     )
     ```
   - Checks `_is_lipsyncothers_enabled` (counts `skipped += 1` if disabled), then `has_game_specific_typetree(...)` (warns + `veto_cleanup()` if stripped/missing), then `read_monobehaviour_typetree_checked(...)`.
   - Builds Schema v1 `<m_Name>.lipsync.json`:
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
     *(Path ID is stored as a decimal string to avoid IEEE-754 precision loss on 64-bit Unity Path IDs in JSON consumers.)*
   - On `not result.valid_shape`: calls `veto_cleanup()`, logs bounded warning, skips emitting partial JSON.
   - On `result.truncated` or `result.invalid_row_count > 0`: calls `veto_cleanup()` and logs bounded warning (matching `_build_consttext_payload`).
   - Applies `regex` (File Filter) to `out_filename = f"{_sanitize_filename(obj_name)}.lipsync.json"`, then appends a standard `_PendingMonoBehaviourOutput` with `source_identity=f"monobehaviour|{bundle_raw_path}|{sf_or_idx}|{path_id}|LipSyncOthersData"`.
   - Extends `_split_compound_ext()` with `".lipsync.json"`.
   - Exports `LIPSYNCOTHERS_SCHEMA_VERSION`, `LipSyncOthersExtractionResult`, `extract_lipsyncothers_records`, and the `MAX_LIPSYNCOTHERS_*` constants in `__all__`.

#### [MODIFY] `src/derivative_layout.py`

- Extend `_split_derivative_name()` compound extension tuple from `(".atlas.txt", ".atlas.json", ".subtitle.json")` to `(".atlas.txt", ".atlas.json", ".subtitle.json", ".consttext.json", ".uitext.json", ".lipsync.json")` so Windows 260-char truncation and deterministic collision suffixes keep `.lipsync.json` (and existing `.consttext.json`/`.uitext.json`) intact.

---

### Step 2 — Structured Corpus Export in `src/unity_text_export.py`

#### [MODIFY] `src/unity_text_export.py`

1. Import `extract_lipsyncothers_records` from `.monobehaviour_extractors`.
2. Add `"lipsyncothers": 0` to `category_counts` in `_base_failed_report()` and `export_unity_text_corpus()` (alongside `"story"`, `"consttext"`, `"subtitle"`, `"uitext"`, `"text_asset"`, `"monobehaviour"`).
3. Add a structured `Elements.LipSyncOthersData` branch right alongside `ConstTextScriptableObject` and `SubtitleData` (before the generic `unity_monobehaviour` fallback):
   - Calls `extract_lipsyncothers_records(tree, max_text_length=CORPUS_EXTRACTION_BOUNDS.max_text_length)`.
   - If `ls_res.valid_shape`:
     - Propagates `ls_res.truncated` / `ls_res.invalid_row_count > 0` into `bundle_status = "partial"`, `truncated_objects`, and `truncation_reasons_set`.
     - For each record in `ls_res.records`:
       - Applies the exact same `include_non_japanese` / `contains_japanese_text` filtering used by `unity_consttext` and `unity_subtitle` (`--include-non-japanese` includes non-JP and empty/disabled records? Wait: for consistency with `consttext`/`subtitle` lines 1279–1282, skip empty `""` unless needed — or preserve empty only in `.lipsync.json` while table export skips blank text rows as `consttext`/`subtitle` do).
       - Emits rows with:
         - `source_table="unity_lipsyncothers"`
         - `category_key="lipsyncothers"`
         - `record_key=f"{bundle_rel_path}::{object_name or path_id}[{rec['index']}]"`
         - `record_title=object_name or bundle_path.name`
         - `full_field_path=f"recordList[{rec['index']}].lines"`
         - `source_text=lines_val` (100% unchanged!)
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
   - Falls through to generic `unity_monobehaviour` only if `not ls_res.valid_shape` (defensive fallback matching `consttext`/`subtitle`).

**Why this matters:** In the 1413 provenance report, the user ran `--export-unity-text` and noted the generic exporter already captured all 11 exact Japanese strings but lacked `voice_id` and `time`. Adding this ~45-line structured branch solves that gap cleanly across CSV, TSV, and JSON without breaking `UNITY_EXPORT_SCHEMA_VERSION = 1` or changing any Story/TextAsset/inventory behavior.

---

### Step 3 — Discovery Preset, UI Copy & Documentation

#### [MODIFY] `src/cli.py`

- Add one built-in preset to `PRESETS` right after `UI & System Text (consttext)` (keeping `Master Data (CDB)` first and `Custom` last; updates preset count from 14 to 15):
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
- No new CLI flags needed (`--convert` / `--no-convert` and `--export-unity-text` already cover all CLI workflows).

#### [MODIFY] `src/gui.py`, `src/ui/download_right_panel.py`, `src/ui/quick_guide_dialog.py`

- Update the `convert_text` tooltip in `src/gui.py` (line 2824) and `src/ui/download_right_panel.py` (line 97) to mention `.lipsync.json` alongside `.consttext.json`, `.atlas.json`, and `.subtitle.json`.
- Add one bullet in `src/ui/quick_guide_dialog.py` under *Bulk Translation & UI Assets (Download Presets)* documenting `Bond Dialogue (lipsync_love_)` (and noting `lipsync_gacha_` for gacha dialogue).
- *(Optional, pending user choice in Open Question 3)* Add a `lipsyncothers` group to `_ASSET_PREFIX_GROUPS` in `src/cdn_explorer_tree.py` (`("lipsyncothers", ("lipsyncothers",), "LipSync Dialogue (lipsyncothers)", "a/lipsyncothers_*", "Character bond, gacha, and UI lip-sync dialogue bundles.")`) so CDN Explorer groups `lipsyncothers2_assetmanifest` bundles instead of burying them under uncategorized.

#### [MODIFY] `docs/ledger/UNITY_PIPELINE.md` (and version files at PR promotion)

- Document `Elements.LipSyncOthersData` (`<m_Name>.lipsync.json`, Schema v1) under the `src/monobehaviour_extractors.py` bullet list and mention `unity_lipsyncothers` under *Streaming Unity text corpus export*.
- When promoting the PR, recalculate patch version from live `main` and update `src/__init__.py`, `README.md`, and `LEDGER.md` together per `AGENTS.md`.

#### Explicit Non-Goals (Unchanged Files)
- `src/config.py`, `src/preset_store.py`, `src/preset_capabilities.py`, `src/ui/local_converter_tab.py` — **untouched** (reusing `convert_text` gives full Settings, Download, Local Converter, saved preset, and Spine-helper isolation automatically!).
- `src/dataminer.py` — **untouched** (existing conversion error reporting, retry queue, and `AssetBundle.extract_matching()` flow handle `.lipsync.json` out of the box).
- `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/story_deserializer.py` — **untouched**.
- No `UnityEngine.TextMesh` reader.

---

## Verification Plan

### Automated Tests

1. **`tests/test_monobehaviour_extractors.py`:**
   - Pure `extract_lipsyncothers_records()` unit tests:
     - Valid multi-record `recordList` preserving verbatim `lines` (literal `\n`, physical `\r\n` / `\n`, empty `""`, multibyte JP, non-JP), serialized order, `voice_id`, `time`, `is_enable` as `int` (`1`/`0`) and `bool` (`True`/`False`), and `face` (`[{"Time": float, "Skin": str}]`).
     - Disabled (`is_enable=0` / `False`) and duplicate `lines` / `voice_id` records are all preserved in order (e.g., 3 records with `[1, 0, 1]` and repeated text → 3 records out, `disabled_record_count == 1`).
     - Empty `recordList: []` → `valid_shape=True`, `record_count=0`.
     - Missing/non-list `recordList` → `valid_shape=False`, `veto_cleanup()` called, no output written.
     - Malformed rows (non-dict item, missing/non-string `lines`), over-length `lines`, aggregate byte cap, `max_records` cap, and `max_face_items` cap → bounded output, `truncated=True` / `invalid_row_count > 0`, `veto_cleanup()` called.
   - Integration tests through `AssetBundle.extract_matching()` / `extract_monobehaviour_structures()`:
     - Recognized by `Elements.LipSyncOthersData` regardless of bundle filename (e.g., `love`, `gacha`, `home`, custom name).
     - Unrelated script inside `lipsyncothers_lipsync_love_1413.unity3d` produces no `.lipsync.json`.
     - Stripped TypeTree logs warning, calls `veto_cleanup()`, and does not fail raw download or sibling assets.
     - Gating: `enable_convert=False` (raw-only), `convert_text=False`, `IMAGES_ONLY`/`SPINE_ONLY`/`STORY_ONLY` profiles skip cleanly; `ALL`/`TEXT_AND_STORY`/`TEXT_ONLY` with `convert_text=True` extract; `File Filter` matches `.lipsync.json` basename.
     - Layout: `flatten_extracted_output`, `prefix_extracted_filenames`, Skip vs Overwrite, collision disambiguation, and Windows 260-char ceiling preserving `.lipsync.json` suffix (`tests/test_derivative_layout.py` or `tests/test_monobehaviour_extractors.py`).
     - Cancellation before write leaves no output file; disk write error surfaces in `errors` without touching raw bundle bytes.

2. **`tests/test_unity_text_export.py`:**
   - Structured `Elements.LipSyncOthersData` emits `source_table="unity_lipsyncothers"`, `category_key="lipsyncothers"`, `full_field_path="recordList[i].lines"`, verbatim `source_text`, and `voice_id`/`time`/`is_enable`/`face` in `context`.
   - `category_counts["lipsyncothers"]` increments accurately; `unity_jp_coverage.json` remains zero-JP.
   - `--include-non-japanese` behavior verified (e.g., `home`-like non-JP rows excluded by default, included when flag set).

3. **Preset & UI contract tests:**
   - Update preset count (`14 -> 15`) and add resolution/capability/localization assertions in `tests/test_preset_resolver.py`, `tests/test_preset_capabilities_and_ui.py`, `tests/test_gui_localization.py`, and (if `cdn_explorer_tree.py` is updated) `tests/test_cdn_explorer_tree.py`.

4. **Focused then full validation commands (during implementation):**
   ```powershell
   py -3.12 -m unittest tests.test_monobehaviour_extractors tests.test_unity_text_export tests.test_preset_resolver tests.test_preset_capabilities_and_ui tests.test_gui_localization
   py -3.12 -m unittest discover -s tests
   py -3.12 -m compileall -q src tests
   ```

### Manual / Real-Sample Verification (Isolated Copy Only)

- Copy cached `lipsyncothers_lipsync_love_1413` (under its manifest filename `lipsyncothers_lipsync_love_1413.unity3d`), one cached `gacha` bundle, and one cached `home` bundle into an isolated temporary folder (never modifying game cache or repo).
- Verify SHA-256 of raw bundles before and after:
  1. Local conversion with `enable_convert=True, convert_text=True` → confirms `lipsync_love_1413.lipsync.json` has all 11 records in index order, byte-identical `lines` (no appended `\n`), exact `voice_id` map (`141300101`–`141300703`), `is_enable: 1`, and `face` list.
  2. `py -3.12 kyouka_asset_explorer.py --export-unity-text <tmp_dir> --export-dir <out_dir> --export-format all` → confirms `unity_lipsyncothers` rows for `love` (11 rows) and `gacha` (1+ rows), 0 rows for `home` by default (non-JP), `voice_id`/`time`/`is_enable` present in `context`, and zero Japanese characters in `unity_jp_coverage.json`.
- Preview `Bond Dialogue (lipsync_love_)` against manifest `10071810` → confirms 356 targets (excluding `home`, `gacha`, and other prefixes); narrowing AssetBundle Filter to `1413` previews exactly 1 target.
- Clearly distinguish real-sample coverage (all sampled records had `is_enable == 1` and 0 CR/LF bytes) from synthetic test coverage (disabled records `is_enable == 0`, physical CR/LF, empty `lines`, stripped TypeTrees, malformed rows).
