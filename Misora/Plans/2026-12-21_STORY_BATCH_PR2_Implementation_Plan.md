# Implementation Plan — PR 2 (Phase A3 / `STORY-BATCH-01`): Zero-Tk Headless Story Batch CLI & Python API

- **Date:** 2026-12-21 (WIB)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `origin/main@0a292a381dd3cd0120455cd12f5a7ea859775dd7` (new branch `feature/story-batch-cli`; local `D:\Misora-Editor` currently sits on clean `feature/gloss-02-dynamic-prompt@c8ca691` with stale local `origin/main@f6677cd`)
- **Upstream Approved Plan:** `ImaterialC/A` `Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md` (`cade3bda`, Revision 4 — PR 2 section)
- **Frozen Constraints:**
  - **Zero edits** to `misora.py`, `ui/`, `core/bundle_io.py`, or `core/story_glossary.py`
  - **Keep `__version__ = "1.4.15.38"`** untouched
  - **Zero Tk imports** anywhere in `core/story_batch/`; **lazy UnityPy** only when actually loading/saving `.unity3d` bundles
  - **Backward-compatible** `parse_canonical_sparse_csif()` (`allow_metadata=False`) for GUI `GLOSS-01`
  - **Core-coding stop boundary:** Stop immediately after core implementation + at most ONE BOM-safe in-memory `compile()` check (`py -3.12 -B -W error::SyntaxWarning`, zero `.pyc`); hand off the 39-suite test/CI-pin/doc/N-4 chores and branch push to Chores Agent via `ImaterialC/A` `Misora/Reports/2026-12-21_STORY_BATCH_PR2_Core_Implementation_Report.md`.

---

## Goal Description

Deliver **PR 2 (Option A Phase A3 — `STORY-BATCH-01`)** inside `ImaterialC/Misora-Editor`: a zero-Tk, pure-Python headless story batch library and CLI (`python -B -m core.story_batch {extract,export,verify,rebuild}`) designed for both direct operator use and Option B orchestration, built directly on PR 1's merged `core/story_glossary.py` and `core/glossary_plugin/` plus unmodified `core/bundle_io.py`.

---

## User Review Required — Live-Codebase Snags, Criticisms & Design Decisions

Inspecting the live PR 1 source (`core/bundle_io.py`, `core/glossary_plugin/session.py`, `core/story_glossary.py`, `core/glossary_plugin/loader.py`, `core/story_ast.py`, `tests/test_glossary_v3_headless_contract.py`) and probing `D:\A\Misora\sample\7023000.unity3d` uncovered **6 concrete snags** that should be resolved cleanly in this PR:

1. **Live Snag — `load_bundle_story_with_fingerprint()` Breaks `--asset-name` on Mixed Multi-`TextAsset` Bundles:**
   - In unmodified `core/bundle_io.py:199-222`, `load_bundle_story_with_fingerprint()` heuristically picks one `TextAsset` and calls `StoryDocument.from_binary()` **before** returning `env`. If a multi-`TextAsset` bundle contains a non-ADV `TextAsset` (e.g. JSON/notes) that gets picked by the heuristic, `load_bundle_story_with_fingerprint()` raises `BundleIOError` and disposes `env` before `extract.py` ever sees `env.objects` — breaking both `--asset-name` and the diagnostic listing all `(m_Name, path_id)` pairs.
   - **Proposed Solution (Zero edits to `core/bundle_io.py`):** Implement `open_bundle_story(path, *, asset_name=None)` in `core/story_batch/extract.py` using a reparse-safe single-FD zero-TOCTOU reader + `bundle_io.get_unitypy().load(raw_bytes)` + `bundle_io.extract_raw_story_bytes()` + `bundle_io.dispose_unity_env()`. Rebuilds still route exclusively through unmodified `bundle_io.save_bundle_story(..., expected_source_sha256=source_bundle_sha256)`.

2. **Live Snag — Metadata-Only Bundles/Parts vs. Frozen `core/story_glossary.py`:**
   - Both `core/story_glossary.py:prepare_story_glossary_export()` and `core/glossary_plugin/session.py:build_export_generation()` reject zero dialogue targets (`len(eligible_items) == 0`). That invariant is desirable for GUI `GLOSS-01`/`GLOSS-02` (`allow_metadata=False`), so we should **not** weaken it or touch `core/story_glossary.py`.
   - **Proposed Solution:** Add `allow_metadata_only: bool = False` to `parse_canonical_sparse_csif_with_metadata()` in `core/glossary_plugin/session.py`, and handle metadata-only parts directly in `core/story_batch/workpack.py` and `verify.py` using `GlossaryEngine`, `collect_active_cast_briefing()`, and `build_glossary_micro_prompt(..., include_metadata_directives=True, metadata_fields=...)`. Dialogue-bearing parts still call PR 1's `prepare_story_glossary_export()` directly.

3. **Live Bug in `session.py` — Multi-Fence Smuggling & Mismatched Fence Delimiters:**
   - Existing `core/glossary_plugin/session.py:_strip_optional_outer_fence()` checks only line `0` and line `-1`. Two separate Markdown code fences with commentary between them pass outer-fence stripping and smuggle commentary into Block #1's body; mismatched delimiters (```` ``` ```` closed by `~~~`) are also accepted.
   - **Proposed Solution:** Harden `_strip_optional_outer_fence()` / `extract_glossary_envelope()` in `session.py` to match the exact opening fence character & length (`>= 3`) and hard-reject any interior fence delimiter line when an outer fence is present. Single clean outer fence remains accepted for GUI/CLI parity.

4. **Governance Pin Watch — Keep `core/glossary_plugin/__init__.py` Untouched (`85` Exports Pin):**
   - `tests/test_glossary_v3_headless_contract.py:835` pins `len(gp.__all__) == 85`. Keeping `ParsedSparseDocument`, `parse_canonical_sparse_csif_with_metadata()`, and `verify_and_restore_sparse_blocks()` inside `core/glossary_plugin/session.py` (imported by `core/story_batch/` via `from core.glossary_plugin.session import ...`) preserves the `85` pin without churn.

5. **Windows Gotchas Avoided Up Front:**
   - **Relative CLI `--glossary` paths:** `core/glossary_plugin/loader.py:validate_external_glossary_path()` rejects relative paths. CLI `story_batch` will normalize relative `--glossary` arguments via `os.path.abspath()` (without resolving symlinks!) before calling `load_glossary_file()`, preserving full symlink/reparse/UNC/ADS rejections.
   - **Snapshot file permissions:** Do **not** set OS `0o444` (`FILE_ATTRIBUTE_READONLY`) on `glossary_snapshot.<sha12>.json` because Windows `shutil.rmtree()` / `tempfile.TemporaryDirectory` fails with `WinError 5`. Treat it as logically read-only and verify full 64-hex SHA-256 on every load.

6. **Workspace Rule vs. Lead AI Prompt Reconciliation:**
   - **Git branch in `D:\Misora-Editor`:** Local `.agents/rules/misora-reference-delivery.md` forbids `git commit/push/reset/clean/stash` in `D:\Misora-Editor`. Running `git fetch origin main` + `git checkout -b feature/story-batch-cli origin/main` and leaving PR 2 edits **uncommitted** for Chores Agent satisfies both rules cleanly.
   - **Report destination:** Confirm `ImaterialC/A` only (matching PR 1) vs. also mirroring into `D:\Reference\Misora-Reference`.

---

## Proposed Changes

### Component 1: Shared Sparse-CSIF Metadata & Typed Diagnostics Hook (`core/glossary_plugin/session.py`)

- Harden `_strip_optional_outer_fence()` / `extract_glossary_envelope()` to require matching fence characters/lengths and reject interior/multiple code fences.
- Add `METADATA_DIRECTIVE_ORDER = ("title", "subtitle", "summary")`, `ParsedSparseDocument(metadata, metadata_order, blocks)`, and `parse_canonical_sparse_csif_with_metadata(csif_body, *, allow_metadata=False, allow_metadata_only=False, allowed_metadata_fields=None)` accepting only exact standalone lowercase leading `@@!title`, `@@!subtitle`, `@@!summary` strictly before `@@#N|...` (rejecting duplicates, inline text, indentation, out-of-order or unrequested directives, enforcing `MAX_RESPONSE_BODY_CHARS` and `^\\+@@` unescaping).
- Keep `parse_canonical_sparse_csif()` 100% backward-compatible (`allow_metadata=False`).
- Add backward-compatible `diagnostics: Tuple[GlossaryDiagnostic, ...] = ()` to `ResponseVerificationResult` and factor `verify_and_restore_sparse_blocks(...)` out of `verify_and_restore_response(...)` so CLI and GUI share one verification pass without double-parsing, preserving typed `GlossaryDiagnostic` codes (including post-wrap checks) on both `ok=True` and `ok=False` paths.

### Component 2: Headless Story Batch Package (`core/story_batch/`)

Zero Tk imports, lazy UnityPy via unmodified `core/bundle_io.py`, zero persisted `Record.uid`, canonical signed 64-bit string `asset_path_id`:

- `core/story_batch/models.py`: Schema v1 constants & frozen dataclasses, `StoryBatchError` / `StoryBatchValidationError` (exit `2`) / `StoryBatchIOError` (exit `1`), strict bounded JSON I/O (`decode_strict_json_bytes`), atomic same-dir temp writers, reparse/symlink/hardlink/aliasing guards (`normcase(realpath)` + `os.path.samefile`), canonical `compute_binding_sha256()` (corruption/consistency digest, never authenticity MAC), `compute_review_sha256()`, Windows-safe bundle slugs.
- `core/story_batch/extract.py`: Reparse-safe sorted `.unity3d` discovery, `open_bundle_story(path, *, asset_name=None, verify_roundtrip=True)` (single-FD zero-TOCTOU fingerprint, lazy `bundle_io.get_unitypy().load()`, counts ALL `TextAsset`s including unreadable ones, unique integral `path_id`, single readable or exact `--asset-name`, raw binary round-trip verification, `dispose_unity_env()` in `finally:`), active `cmd_id` `0`/`1`/`32` uniqueness check, `extract_bundles()`.
- `core/story_batch/workpack.py`: Deduplicated `glossary_snapshot.<sha12>.json` (verbatim bytes), sparse `--locked-boxes` sidecar (schema v1 `files: {relative_path: {source_bundle_sha256, asset_name, asset_path_id, locked_addresses}}`, optional `--require-all-locked-rows`, strict rejection of unmatched/extra rows, duplicates, stale hashes/asset IDs, booleans, Box 0, out-of-range/duplicate ordinals), default-ON Box 0 metadata in Part 1 (`--no-metadata` opt-out, `context="dialogue"`, metadata-only bundle/part support), deterministic chunking (`--max-boxes 60`, `--max-chars 12000`, plugin bounds across dialogue + metadata combined), PR 1 `prepare_story_glossary_export()` delegation, round-trip preflight, atomic `batch_manifest.json` published last.
- `core/story_batch/verify.py`: Pinned `<pack_dir>/<glossary_snapshot_file>` (basename-only, exact `glossary_sha256`) or matching explicit `--glossary`, live source bundle reload & anti-drift re-derivation of every metadata & dialogue target + `binding_sha256`, fresh runtime UID rebinding via `build_live_target_snapshots()`, single-pass envelope + metadata + sparse CSIF parse, strict complete coverage & ascending exported order, typed `SoftFlagFinding`s strictly from `GlossaryDiagnostic(severity="soft_flag")`, per-bundle `review_sha256`.
- `core/story_batch/rebuild.py`: Path overlap/aliasing/reparse preflight, fresh in-process re-verification, default soft-flag refusal with single-bundle `--accept-soft-flag-codes CODE,... --review-sha256 DIGEST` (hard errors/`XU003`/drift non-bypassable), `stage_glossary_candidates()` + single `set_metadata()` call (`0..3` non-dialogue insertions + dialogue invariance check) + `scan_story_doc_xu003()` on AST + `to_v2_text()`, private scratch copy on destination filesystem -> unmodified `bundle_io.save_bundle_story(..., backup_dir=None, expected_source_sha256=source_bundle_sha256)` -> independent `DEF-01` fixed-point reopen (`raw_script == B == reopened.to_binary()` + record/arg equality to `StoryDocument.from_binary(B)` + `XU003` clean) -> original source SHA-256 invariance check -> atomic create-if-absent publish (`os.rename` on Windows, `os.link`+`os.unlink` on POSIX) or opt-in `--overwrite` (pre-replace lstat/non-reparse/non-samefile + bounded-retry `os.replace()`). Serial per-bundle execution.
- `core/story_batch/cli.py`, `core/story_batch/__main__.py`, `core/story_batch/__init__.py`: `python -B -m core.story_batch {extract,export,verify,rebuild}`, `--json` output, exit codes `0` clean / `2` validation or review rejection / `1` I/O or runtime failure (`1` takes precedence over `2`).

---

## Verification Plan

- **This Session (After Approval):** Core implementation + ONE BOM-safe in-memory `compile()` check (`py -3.12 -B -W error::SyntaxWarning`, zero `.pyc`), then publish core implementation report to `ImaterialC/A` `Misora/Reports/2026-12-21_STORY_BATCH_PR2_Core_Implementation_Report.md` and hand off to Chores Agent.
- **Chores Agent Handoff:**
  1. Fresh-process zero-Tk / zero-UnityPy `--help` and import guard.
  2. Real-program UnityPy E2E merge gate on disposable scratch copies of `7023000.unity3d` & `glossary.json` (positive + `--locked-boxes` + `--no-metadata` + full negative red-team suite).
  3. Pure-stdlib mocked `tests/test_story_batch_headless_contract.py` (zero UnityPy / zero `.unity3d` on Hosted CI).
  4. All 5 CI suite-count pins (`38 -> 39`, `__version__ = "1.4.15.38"` untouched), `DEC-29` in `docs/project/DECISIONS.md`, surgical `TECHNICAL_SPEC.md`/`ARCHITECTURE.md` updates, N-4 `MISORA_SYMBOL_INDEX.md` regeneration + `--check`, full 39-suite headless CI + zero-`.pyc`, and branch commit/push.
