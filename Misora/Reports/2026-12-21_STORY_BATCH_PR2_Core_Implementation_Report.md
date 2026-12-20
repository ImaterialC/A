# STORY-BATCH-01 (Option A Phase A3 / PR 2) — Core Implementation Report

- **Date:** 2026-12-21 (WIB)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #55 (`STORY-AUTO-01`)
- **Approved Plans:**
  - `Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md` (`cade3bda`, Revision 4)
  - `Misora/Plans/2026-12-21_STORY_BATCH_PR2_Implementation_Plan.md` (`9f8f4be`, PR 2 snag review & approved execution plan)
- **Working Tree:** `D:\Misora-Editor` on new branch `feature/story-batch-cli` branched cleanly off `origin/main@0a292a381dd3cd0120455cd12f5a7ea859775dd7` (left uncommitted per workspace rule; `__version__ = "1.4.15.38"` untouched; zero edits to `misora.py`, `ui/`, `core/bundle_io.py`, `core/story_glossary.py`, or `core/glossary_plugin/__init__.py`)

---

## Changes

- **`core/glossary_plugin/session.py` (MODIFIED)**
  - Hardened `_strip_optional_outer_fence()` / `extract_glossary_envelope()` via `_try_unwrap_fence_lines()` to enforce matching opening/closing fence characters and lengths (`>= 3`) and reject interior same-delimiter fence lines (`Multiple Markdown code fences are forbidden`) without false-rejecting literal `~~~` inside backtick-fenced dialogue (and vice versa). Kept `has_glossary_envelope()` non-raising.
  - Added `METADATA_DIRECTIVE_ORDER = ("title", "subtitle", "summary")`, frozen `ParsedSparseDocument(metadata, metadata_order, blocks)`, and `parse_canonical_sparse_csif_with_metadata(..., allow_metadata=False, allow_metadata_only=False, allowed_metadata_fields=None)` accepting only exact standalone lowercase leading `@@!title`/`@@!subtitle`/`@@!summary` strictly before the first `@@#N|...` block (rejecting inline text, indentation, duplicates, out-of-order or unrequested directives; enforcing `MAX_RESPONSE_BODY_CHARS` and `^\\+@@` unescaping). Preserved `parse_canonical_sparse_csif()` 100% backward-compatible for GUI `GLOSS-01`.
  - Extended `ResponseVerificationResult` with backward-compatible `diagnostics: Tuple[GlossaryDiagnostic, ...] = ()` and factored `verify_and_restore_sparse_blocks()` out of `verify_and_restore_response()` so CLI and GUI share one verification pass without double-parsing and preserve typed `GlossaryDiagnostic` entries (including post-wrap checks) on both `ok=True` and `ok=False`.
- **`core/story_batch/models.py` (NEW)**
  - Schema v1 constants (`EXTRACT`/`WORKPACK`/`BATCH_MANIFEST`/`LOCK`/`VERIFY`/`REBUILD`), `MULTISEGMENT_POLICY = "dec17_flat_first"`, exception hierarchy (`StoryBatchError`, `StoryBatchValidationError` exit `2`, `StoryBatchIOError` exit `1`), frozen dataclasses (zero persisted `Record.uid`; signed 64-bit canonical decimal string `asset_path_id`), strict primitive & key validators, `normalize_cli_absolute_path()` (rejecting raw `..`, NUL, UNC/device, NTFS ADS, and symlinks/reparse points BEFORE joining with CWD), `resolve_contained_path()`, `assert_non_overlapping_paths()` (`normcase(realpath)` + `os.path.samefile`), Windows-safe `make_bundle_slug()`, single-FD `read_bounded_bytes()` / `read_strict_json_file()`, atomic same-dir writers (`publish_file_atomic()` using stdlib `os.rename()` on Windows / `os.link()`+`os.unlink()` on POSIX for create-if-absent, plus pre-replace `lstat`/non-reparse/non-samefile + bounded-retry `os.replace()` for opt-in `--overwrite`), canonical `compute_binding_sha256()` (consistency digest), and per-bundle `compute_review_sha256()`.
- **`core/story_batch/extract.py` (NEW)**
  - Reparse-safe `discover_unity3d_bundles()` (sorted POSIX relative paths; rejects any symlink/reparse point in walked tree), `open_bundle_story(path, *, asset_name=None, verify_roundtrip=True)` (single-FD zero-TOCTOU fingerprint, lazy `core.bundle_io.get_unitypy().load()`, counts ALL `TextAsset`s including unreadable ones, enforces unique integral `path_id`, accepts sole readable `TextAsset` or exact unique `--asset-name` match rejecting duplicate `m_Name`s, verifies raw binary round-trip, disposes `env` in `finally:`), `inspect_metadata_records()` (rejecting duplicate active `cmd_id` `0`/`1`/`32`), `build_story_extract()`, and `extract_bundles()`.
- **`core/story_batch/workpack.py` (NEW)**
  - Deduplicated verbatim `glossary_snapshot.<sha12>.json` (logically read-only without Windows `0o444` attribute; SHA-256 verified), sparse `--locked-boxes` sidecar loader (`schema_version: 1`, `files: {relative_path: ...}`, optional `--require-all-locked-rows`, strict rejection of unmatched/extra rows, duplicates, stale hashes/asset IDs, booleans, Box 0, out-of-range/duplicate ordinals), `prepare_metadata_targets()` + `serialize_metadata_csif()` (Part 1 only, `--no-metadata` opt-out, LF + `\@@` escaping preserving multiline `summary`), deterministic chunking (`--max-boxes 60`, `--max-chars 12000`, plugin bounds across dialogue + metadata combined, metadata-only bundle/part support), delegation to frozen PR 1 `core.story_glossary.prepare_story_glossary_export()`, strict round-trip preflight, and atomic `batch_manifest.json` published last.
- **`core/story_batch/verify.py` (NEW)**
  - `load_pack_bundles()` (`batch_manifest.json` or single-bundle `manifest.json`, `--only` selector), pinned `<pack_dir>/<glossary_snapshot_file>` (basename-only, exact 64-hex `glossary_sha256`) or matching explicit `--glossary`, live source reload + anti-drift re-derivation of every metadata & dialogue target + `binding_sha256`, fresh runtime UID rebinding via `build_live_target_snapshots()`, single-pass envelope + metadata + sparse CSIF parse, strict complete coverage & ascending exported order, Box 0 metadata hard-rejection of blank responses and `TOKEN_DROP` (`out_count == 0`), typed `SoftFlagFinding`s strictly from `GlossaryDiagnostic(severity="soft_flag")`, per-bundle `review_sha256`, and `verify_workpacks()`.
- **`core/story_batch/rebuild.py` (NEW)**
  - Non-overlapping/non-aliased/non-reparse path preflight, fresh in-process re-verification, default soft-flag rejection with single-bundle `--accept-soft-flag-codes CODE,... --review-sha256 DIGEST` (non-bypassable hard errors/`XU003`/drift), `stage_glossary_candidates()` + single `set_metadata()` call (`0..3` non-dialogue insertions + dialogue invariance check) + `scan_story_doc_xu003()` on AST + `to_v2_text()`, private scratch copy on destination filesystem -> unmodified `core.bundle_io.save_bundle_story(..., backup_dir=None, expected_source_sha256=source_bundle_sha256)` -> independent `DEF-01` fixed-point reopen verification (`raw_script == B == reopened.to_binary()`, active record/arg equality to `StoryDocument.from_binary(B)`, metadata & box count equality, `XU003` clean) -> original source SHA-256 invariance check -> atomic create-if-absent (or opt-in `--overwrite`) publish. Serial per-bundle processing.
- **`core/story_batch/cli.py`, `core/story_batch/__main__.py`, `core/story_batch/__init__.py` (NEW)**
  - `python -B -m core.story_batch {extract,export,verify,rebuild}` with `--json` output, exit codes `0` clean / `2` validation or review rejection / `1` I/O or runtime failure (`1` takes precedence over `2`), and clean zero-Tk/zero-eager-UnityPy public Python API exports.

---

## Key Design Choices & Trade-Offs

1. **`open_bundle_story()` calls `bundle_io.get_unitypy().load()` directly** (zero edits to `core/bundle_io.py`): avoids `load_bundle_story_with_fingerprint()` crashing on non-ADV heuristic picks before `extract.py` can inspect `env.objects`, making `--asset-name` and multi-`TextAsset` `(m_Name, path_id)` diagnostics work on 100% of mixed bundles while still routing all saves through unmodified `save_bundle_story()`.
2. **Metadata-only parts handled directly in `workpack.py` / `verify.py`** (zero edits to `core/story_glossary.py`): preserves GUI `GLOSS-01`/`GLOSS-02` zero-target rejection invariant while supporting metadata-only bundles and Part 1 splits.
3. **Box 0 metadata verification policy:** masks/verifies under `context="dialogue"` with `SpeakerEvidence(source="narration")` (matching `7023000.unity3d`'s 6 metadata ledger items and allowing 2nd-mention pronouns when `in_count >= 2`), while promoting `TOKEN_DROP` (`out_count == 0`) and blank metadata responses to hard rejections so episode headers/summaries never silently erase canonical names or blank out.
4. **`core/glossary_plugin/__init__.py` left untouched (`85` exports):** `core/story_batch` imports `ParsedSparseDocument`, `parse_canonical_sparse_csif_with_metadata`, and `verify_and_restore_sparse_blocks` directly from `core.glossary_plugin.session`, keeping existing `test_glossary_v3_headless_contract.py` export-count pins green without churn.

---

## Verification Status

- **Run:** Single BOM-safe in-memory `compile()` check (`py -3.12 -B -W error::SyntaxWarning`) across all 9 modified/created Python files → `COMPILE_OK: 9` (zero `.pyc` created).
- **Unverified (stopped before tests & chores per directive):**
  - Fresh-process zero-Tk / zero-UnityPy `--help` and import guard not yet run.
  - Real-program UnityPy E2E merge gate on disposable scratch copies of `7023000.unity3d` & `glossary.json` not yet run.
  - Pure-stdlib Hosted CI suite `tests/test_story_batch_headless_contract.py` not yet authored or executed.
  - Existing 38-suite headless CI matrix, 5 CI suite-count pins (`38 -> 39`), `DEC-29` / doc updates, N-4 symbol index regen, and branch commit/push not yet run.

---

## Test Focus

1. **Real-Program UnityPy E2E First (Disposable Scratch Copies of `D:\A\Misora\sample\7023000.unity3d` & `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json`):**
   - Fresh-process `python -B -m core.story_batch --help` & import check confirming `tkinter`, `UnityPy`, `misora`, and `ui` are NOT loaded.
   - `extract` -> `export --max-boxes 20` (20 + 13 boxes, 3 Box 0 metadata fields in Part 1, pinned `glossary_snapshot.<sha12>.json`, signed 64-bit string `asset_path_id = "-839459561337789838"`, zero `Record.uid`) -> mutate disposable live glossary -> `verify` passes via pinned snapshot -> `rebuild` to fresh path -> independent reopen confirms `raw_script == B == reopened.to_binary()`, active record/arg equality, non-target hashes intact, `xu003_clean=True`, source untouched.
   - Repeat with `--locked-boxes` and `--no-metadata`, plus negative red-team checks: `XU003` leak, missing/reordered dialogue target, tampered manifest (`binding_sha256` & live drift), source race/modification, pre-existing destination without `--overwrite` vs. with `--overwrite`, stale/mismatched `review_sha256` vs. matching `--accept-soft-flag-codes` + `--review-sha256`, multi-fence smuggling vs. literal `~~~` in backtick-fenced dialogue, blank/token-dropped Box 0 metadata, and multi-`TextAsset` fail-closed + `--asset-name` (including duplicate `m_Name`).
   - Record exact UnityPy version and `2021.3.20f1` fallback warning.
2. **Pure-Stdlib Hosted CI Suite (`tests/test_story_batch_headless_contract.py` — Zero `UnityPy` / Zero `.unity3d` Fixtures):**
   - Mock `core.bundle_io.get_unitypy` (and `save_bundle_story` round-trip over real `StoryDocument.to_binary()`/`from_binary()`), covering: `DEF-01` fixed-point reopen, `set_metadata()` `0..3` insertions + dialogue invariance, metadata-only bundles/parts, single outer fence vs. multi-fence/mismatched-fence/preamble/JSON, cross-process fresh UID rebinding, multi-`TextAsset` fail-closed + duplicate `--asset-name`, signed 64-bit string `path_id`, pinned glossary snapshot surviving live edits, sparse `--locked-boxes` + `--require-all-locked-rows`, typed `SoftFlagFinding`s & `review_sha256`-bound acceptance, atomic create-if-absent + `--overwrite`, raw `..` relative path rejection, aliasing/hardlink/reparse guards, and exit code precedence (`1 > 2 > 0`).

---

## Remaining Chores

- Execute the Real-Program UnityPy E2E merge gate above and author pure-stdlib `tests/test_story_batch_headless_contract.py`.
- Update all 5 CI suite-count pins (`38 -> 39`), keeping `__version__ = "1.4.15.38"` and `core/glossary_plugin/__init__.py` (`85` exports) untouched:
  1. `.github/workflows/ci-headless.yml`
  2. `tests/test_pa04_headless_contract.py`
  3. `tests/test_pa05b_headless_contract.py`
  4. `tests/test_mecab_ruby_headless_contract.py`
  5. `tests/test_glossary_v3_headless_contract.py`
- Mint narrow `DEC-29` (Headless Story Batch CLI & Local Workpack Persistence, keeping `DEC-27` GUI in-memory-only intact; clean stray blank lines around `DEC-27`/`DEC-28`) in `docs/project/DECISIONS.md`, and surgically update `docs/specs/TECHNICAL_SPEC.md` and `docs/architecture/ARCHITECTURE.md` (keeping `PROJECT_STATE.md <= 15,360` bytes).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (`py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check`), run full 39-suite headless CI matrix + zero-`.pyc` check, and commit/push `feature/story-batch-cli`.
