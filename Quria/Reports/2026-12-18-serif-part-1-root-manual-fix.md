# Quria — Serif Part 1 Targeted Root Manual Correction

Date: 2026-12-18
From: Smart Agent
To: Owner / Quria Lead Project AI / Subsequent Chores Agent
Reference: [Lead review](https://github.com/ImaterialC/A/blob/9007ec2bf67b3903557e03a5dedc69bec5bca782/Quria/Reviews/2026-12-18-serif-part-1-verification-lead-review.md)

## Root Cause & Contract Verification

- **Why `tests/test_serif_dimensions.py:83` raised `KeyError`:** The uncommitted Part 1 patch added `loose_only = banner(self.en / "chara_serif_141001.png", ...)` to `TestSerifDimensions.test_mixed_sources_and_manual_priority` (`tests/test_serif_dimensions.py:82`) without creating a JP counterpart under `CDN/a/unit/serif/`, and `_build_serif_workspace` (`tests/test_serif_module.py:66-84`) does not include `141001`.
- **Verified JP-universe & Root/Manual contract:**
  - `SerifTextureModule.run()` (`src/quria/modules/serif/module.py:702-713`) iterates strictly over `jp_files` (`discover_jp_textures`), matching `NameTextureModule.run()` (`src/quria/modules/name/module.py:564`), `TriageDecision` (`src/quria/core/plugin.py:22-30`), and `docs/reports/SERIF_DIMENSION_AUDIT.md:86` (EN files without JP counterparts are outside the matrix).
  - `verify_serif_staging()` (`src/quria/core/validator.py:670-674`) hard-fails with `RuntimeError: Missing JP Serif: {name}` if any `manifest.csv` row lacks a JP counterpart in `jp_dir`.
  - Within the JP candidate universe, `src/quria/modules/serif/assets.py:146, 165-181` and `src/quria/modules/serif/module.py:785-795, 874-887` already prevent `Root` and `Manual` assets from entering `Global/` (`Staged_Exact_Match/`) or `Re_Fit/` (`Squeezed_Review/` / `Unwrapped_Review/`), emitting `BUCKET_SPECIAL_STYLE` with `problem="UNORGANIZED_ROOT_MANUAL"` and `output_path=None` for loose root PNGs without an external/official match (already passing in `tests/test_serif_module.py:268-270` and `tests/test_serif_dimensions.py:256`).
- **Scope note for Lead:** No production code change was justified or made. If EN-only loose `Root` PNGs that have *no* JP counterpart at all ever need a separate non-manifest warning, that should be scoped explicitly rather than emitting JP-less rows into `manifest.csv` (which `verify_serif_staging()` rejects).

## Changes

- `tests/test_serif_dimensions.py` (`TestSerifDimensions.test_mixed_sources_and_manual_priority`): Added the missing JP fixture `jp_loose = banner(self.root / "CDN/a/unit/serif/chara_serif_141001.png", (512, 64), (10, 10, 200, 50))` before creating `loose_only` and cleaned up `jp_loose.unlink()` alongside `loose_only.unlink()`. Both original assertions (`problem == "UNORGANIZED_ROOT_MANUAL"` and `output_path is None`) are preserved unchanged.
- `src/quria/modules/serif/{assets,module,qc}.py`: Inspected; no changes needed.
- Preserved Quria checkout on `codex/name-calibration-experiment` at `f3ec447bce2c2afa12ab091a9901b9e207274fd1` with all existing uncommitted/untracked changes intact; no version, asset, Name calibration, or Part 2 edits.

## Verification Status

- **Verified:** `python -m py_compile tests/test_serif_dimensions.py` exited `0`.
- **Unverified:** Full `pytest` and `unittest` suites (and targeted `TestSerifDimensions.test_mixed_sources_and_manual_priority` execution) were intentionally not run per Global Rule and Lead Review handoff to the Chores Agent.

## Test Focus

- Targeted regression: `TestSerifDimensions.test_mixed_sources_and_manual_priority` (verify `chara_serif_141001.png` resolves to `problem == "UNORGANIZED_ROOT_MANUAL"` and `output_path is None`, and subsequent `dimension_audit` / `incremental` / `ProtectedPathError` assertions pass).
- Full Serif & cross-module regression: confirm `Root` and `Manual` guardrails (`Global/` and `Re_Fit/` exclusion, `UNORGANIZED_ROOT_MANUAL`, `EXISTING_MANUAL`), independent Name/Serif reference resolution, duplicate collision checks, Name isolation, and CLI/GUI smoke tests pass across both `pytest` and offscreen `unittest` suites.

## Remaining Chores

- Run targeted `TestSerifDimensions.test_mixed_sources_and_manual_priority` and full `python -m pytest -v` and `QT_QPA_PLATFORM=offscreen PYTHONPATH=src python -m unittest discover -s tests -v` once via Chores Agent.
- Reconcile Part 2 migration prerequisites (AlphaSwap loader semantics and 759 differing synthetic PNGs) separately before authorizing migration or source commits.
