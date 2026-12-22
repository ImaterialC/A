# `SUB-01` Core I/O Implementation & Chores Handoff Report

- **Date:** 2026-12-23
- **Worktree / Branch:** `D:\Misora-Editor-sub-01` · `feat/sub-01-core-io` (branched off `origin/main@f77c983c4f460e6fd2f05129c001b876b4f31f2c`; `D:\Misora-Editor` left untouched)
- **Plan Reference:** `Misora/Plans/2026-12-23_SUB01_Core_IO_Execution_Plan.md` (`ba50da43`) · Master Plan (`815eb984`) · Lead Audit (`8ebf8d15`)
- **Unchanged Protected Files:** `core/bundle_io.py`, `core/monobehaviour_io.py`, `core/story_ast.py`, `core/glossary_plugin/__init__.py`, `core/story_batch/`, `misora.py`, `ui/`, root `__init__.py` (`__version__ = "1.4.15.38"`)

## Verification Executed (Single Pre-Stop Check)
- Command (`D:\Misora-Editor-sub-01`, `py -3.12 -B -W error::SyntaxWarning`):
  - BOM-safe in-memory `compile()` across `core/subtitle_doc.py`, `core/subtitle_io.py`, `core/subtitle_codec.py`, `core/undo_journal.py`, `core/search_engine.py`, `core/__init__.py` → **PASS (`6 files`)**.
  - Rule 22 import check (`import core`) → **PASS** (`'UnityPy' not in sys.modules`, `'tkinter' not in sys.modules`, all public `SUB-01` exports present).
  - `.pyc` count in worktree → **`0`**.
- **Unverified (deferred to Chores Agent):** Unit tests, optional `MISORA_CDN_ROOT`-gated corpus smoke test, N-4 symbol index regeneration/check, full headless CI suite, git commit, and PR push.

## `[HANDOFF: READY FOR TESTING & CHORES]`

- **Changes:**
  - `core/subtitle_doc.py` (**NEW**, pure stdlib): `SubtitleBundleMeta`, `SubtitleRow`, `SubtitleRowSnapshot`, `SubtitleLoadSnapshot`, `RowDiagnostics`, `SubtitleDocument` (`from_typetree`, `to_typetree`, `mark_saved_baseline`, `set_row_text`, `set_row_timing`, `insert_row`, `delete_row`, `sort_by_start_time`, `shift_timings`, `replace_rows`, `repeat_sibling_indices`, `analyze_row_diagnostics`, `canonical_checkpoint_digest`, `to_translation_slots`, `apply_translation_slots`), `canonical_f32`, `f32_bytes`, `contains_japanese`, `parse_movie_id`, `capture_subtitle_snapshot`.
  - `core/subtitle_io.py` (**NEW**, lazy UnityPy via unmodified `core/monobehaviour_io.py`): `LoadedSubtitleBundle`, `SubtitleInspection`, `verify_subtitle_typetree` (exact header, row count, UTF-8 text, and 4-byte IEEE-754 `float32` bit-pattern parity), `load_bundle_subtitle_with_fingerprint`, `load_bundle_subtitle`, `open_bundle_subtitle`, `opened_subtitle`, `inspect_subtitle_bundle`, `save_bundle_subtitle` (calls `save_monobehaviour_typetree(..., expected_script=("Elements", "SubtitleData"), verify_tree_fn=verify_subtitle_typetree, verify_raw_noop=True)`).
  - `core/subtitle_codec.py` (**NEW**, pure stdlib): `format_timecode`, `parse_timecode`, `export_srt`, `parse_srt`, `export_subtitle_json` (Kyouka Schema v1), `parse_subtitle_json`, `serialize_subtitle_prompt_script`, `parse_subtitle_prompt_script`.
  - `core/undo_journal.py` (**MODIFY**): additive `SubtitleEditDelta` (with 2.0s coalescing on `(file_path, row_uid|row_index, source)`), `SubtitleRowsDelta`, and `_auto_label` entries.
  - `core/search_engine.py` (**MODIFY**): in-memory `SubtitleDocument` search + `load_bundle_story` → `NoTextAssetBundleError` fallback to `load_bundle_subtitle` (ignoring `MonoBehaviourNotFoundError` cleanly for non-subtitle bundles; `file_type="subtitle_bundle"`).
  - `core/__init__.py` (**MODIFY**): Rule-22-safe re-exports of `SUB-01` public symbols.
  - `docs/architecture/ARCHITECTURE.md` (**MODIFY**): documented `SUB-01` in `Core engine` row and removed the stray extra `|` on line 22 introduced in `6bfd50af`.
  - `docs/specs/TECHNICAL_SPEC.md` (**MODIFY**): documented `Elements.SubtitleData` (`SUB-01`) verified `save_monobehaviour_typetree` + 4-byte `float32` parity and `NoTextAssetBundleError` search fallback.

- **Test Focus:**
  - **Model & IEEE-754 `float32` exactness:** `canonical_f32` / `f32_bytes` reject `bool`/`NaN`/`Inf`/overflow; text-only edits leave `startTime`/`endTime` bit-identical; `\u3000` & leading ASCII spaces are never auto-stripped; official CDN anomalies (negative duration, overlap, out-of-order) load losslessly and emit expected `RowDiagnostics` flags; `to_translation_slots` / `apply_translation_slots` respect `locked_indices`, `require_complete`, and fail-closed bounds.
  - **Codecs:** `.srt` export clamps negative-duration cues with non-blocking warnings without mutating `SubtitleDocument`; `.srt` / Kyouka Schema v1 `.subtitle.json` round-trips; `parse_subtitle_prompt_script` strips a single outer Markdown fence and rejects duplicate/out-of-range/unaddressed lines.
  - **TypeTree I/O & rollback:** `verify_subtitle_typetree` rejects header drift, row-count mismatch, UTF-8 text mismatch, and 1-ULP `float32` bit mismatch; `save_bundle_subtitle` rejects wrong `path_id` and delegates rollback/non-target SHA-256 verification to `core/monobehaviour_io.py`; `inspect_subtitle_bundle` returns `INSPECT_NOT_SUBTITLE` / `INSPECT_ERROR` cleanly while disposing `env`.
  - **Undo & Search:** `SubtitleEditDelta` coalescing within `COALESCE_WINDOW_SECS` (blocked across `saved_revision` or non-empty `redo_stack`), `SubtitleRowsDelta` labels; `ProjectSearchEngine.search_file` preserves `load_bundle_story` monkey-patches, falls back on `NoTextAssetBundleError`, ignores non-subtitle `MonoBehaviourNotFoundError` without calling `on_error`, and searches in-memory `SubtitleDocument`.
  - **Optional local CDN smoke test:** Gate strictly on `os.environ.get("MISORA_CDN_ROOT")` (zero hardcoded machine paths in committed files) covering no-op raw-byte match, text edit, timing edit, and row insert/delete on temporary copies.

- **Remaining Chores:**
  - Author & run headless `SUB-01` unit tests (and optional `MISORA_CDN_ROOT`-gated smoke test).
  - Run `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check`.
  - Run full headless test suite (`py -3.12 -B -W error::SyntaxWarning -m unittest discover -s tests -p "test_*.py"`) and update `.github/workflows/ci-headless.yml` suite pins if registering new CI suites.
  - Commit on `feat/sub-01-core-io` and push branch to open a PR against `main` for Hosted CI 3/3 verification (do not merge directly to `main`).
