# Serif Part 1 — Branch Isolation, Verification & Push Report

- **Date:** 2026-12-26
- **Task:** Isolate the locally accepted Serif Part 1 changes (`Re_Fit` provenance, `serif_reference_root`, AlphaSwap collision validator) from the dirty `Quria-Texture-Studio` checkout into a clean dedicated branch, verify, push for PR #7, and publish this report.
- **Source checkout:** `D:\Quria-Texture-Studio` (dirty, reported on `codex/name-calibration-experiment` @ `f3ec447bce2c2afa12ab091a9901b9e207274fd1`, `v0.1.6`) — treated strictly read-only.
- **Base:** `origin/main` = `f3ec447bce2c2afa12ab091a9901b9e207274fd1` (confirmed after `git fetch origin`).
- **Isolated worktree:** `D:\Quria-Texture-Studio-wt-serif-part1`
- **Branch:** `feat/serif-refit-provenance`
- **Pushed commit:** `94ccd52f9de45d1a673e356b4a07927f0242f978` → `origin/feat/serif-refit-provenance` (verified via `git rev-parse origin/feat/serif-refit-provenance`).

## 1. Precheck snapshot (dirty checkout preservation)

- `git status --short` captured before isolation: **915 lines** (890 `_work/` entries, 20 modified + 5 untracked non-`_work/` files).
- SHA-256 of the status listing: `93d0b2c9d4c668fbbd4bc6373b190d22ba5f2a9f33de1069963471c058f85e6b`
- Postcheck after push: identical digest `93d0b2c9d4c668fbbd4bc6373b190d22ba5f2a9f33de1069963471c058f85e6b`, 915 lines, `HEAD` still `f3ec447…`. **Original checkout untouched.**

## 2. Isolation decisions

### Included (Serif Part 1 scope — 17 files, +604/−152)

| File | Content |
|---|---|
| `config.example.json`, `src/quria/defaults/default_config.json` | `sources.serif_reference_root`, `outputs.refit_subdir` keys |
| `src/quria/core/config.py` | `serif_reference_root` field, `refit_subdir`, serif-only reference-root resolution, Serif legacy-layout preflight warning |
| `src/quria/core/plugin.py` | `PromoteResult.promoted_refit`, `from_refit_dir` promote parameter |
| `src/quria/core/validator.py` | `verify_serif_alphaswap_scope` (AlphaSwap ordinal collision check), official-source provenance guard for `Staged_Exact_Match`/`Re_Fit`, stricter case-insensitive uniqueness check |
| `src/quria/cli/main.py` | `--serif-ref-root`, `--refit-subdir`, `--from-refit-dir` flags; `Re_Fit` promote plumbing (the two `calibrate-name` hunks were excluded) |
| `src/quria/gui/main_window.py` | Re_Fit promote messaging/button labels |
| `src/quria/modules/name/module.py` | `from_refit_dir` signature parity + `del` (required by plugin ABC; not calibration logic) |
| `src/quria/modules/serif/{assets,module,qc}.py` | Re_Fit routing, reference-root plumbing, provenance labels |
| `tests/test_serif_{dimensions,module,plugin_and_gui_smoke,qc,review,waterfall}.py` | Serif Part 1 test coverage |

### Excluded (Name calibration / out of scope)

- `src/quria/modules/name/calibration.py`, `calibration_metrics.py`, `calibration_selection.py` (untracked)
- `tests/test_name_calibration.py`, `docs/reports/NAME_RENDER_CALIBRATION.md` (untracked)
- `src/quria/core/typography.py` — entire diff is the experimental `NameRenderProfile`/`_experimental_name` calibration renderer
- `src/quria/modules/name/qc.py` — `measure_rgba` extraction is consumed only by `calibration_metrics.py`
- `.gitignore` — only adds `_work/**/reports/Calibration/` (calibration artifact ignore)
- All `_work/` changes (890 entries), `config.json`, `src/quria/version.py`, `.github/version-bumps.log` (none modified anyway)

### Coupling check

`cli/main.py` was the only mixed file: Serif hunks (`--serif-ref-root`, `--refit-subdir`, `--from-refit-dir`, promote help/`Re_Fit` output) were ported; the `calibrate-name` subparser and its dispatch handler were reverted in the worktree. No other Serif↔Name-calibration hunk coupling exists; `measure_rgba`/`NameRenderProfile` have zero references in the isolated tree.

## 3. Isolation verification

- `git status --short` in worktree: exactly the 17 files above; zero `_work/`, `config.json`, `version.py`, `version-bumps.log`, calibration files.
- `git diff origin/main --stat`: 17 files, +604/−152 — matches the Serif-only file set.
- Grep for `calibrat` across all changed files: only pre-existing terminology (`PaletteCalibration`, serif QC "calibration" prose); no `calibrate-name`, `NameRenderProfile`, or `run_calibration` references remain.

## 4. Verification results (isolated worktree)

| Check | Result |
|---|---|
| `python -m compileall -q src/quria .github/scripts tests` | PASS |
| `QT_QPA_PLATFORM=offscreen PYTHONPATH=src pytest -v` | **83 passed, 50 subtests passed** (34.8s) |
| `QT_QPA_PLATFORM=offscreen PYTHONPATH=src python -m unittest discover -s tests -v` | **71 tests, OK** (33.4s) |
| `ruff check` (changed files) | 174 findings, ~all pre-existing repo-wide style (`UP045`, `I001`, `BLE001`, etc.; repo has no ruff config/CI gate). Diff-scoped audit found 3 nits on added lines — all fixed in one pass: `UP037` quoted `"FontSpec"` annotation, `PIE810` chained `startswith`, `I001` unsorted test import. Remaining diff-scoped findings are `UP045` (`Optional`→`X \| None`) which match the files' pervasive existing convention; intentionally left. |
| `python -m quria.cli.main --version` | `quria 0.1.6` |
| Real-program CLI smoke — `run --module serif --offline --no-render-drafts --no-embed-images` | PASS on disposable fixture workspace (`%TEMP%\quria_smoke\fixture_ws`): 9 JP textures scanned, 3 pairs, EXACT=2, DIMENSION_MISMATCH=1, reports/gallery generated under temp `_work/quria_serif` |
| `validate --module serif --offline --no-git-check` | PASS on same disposable workspace: "QA validation passed — Unique active filenames: 3 …" |

### Smoke caveat (not a code defect)

An initial smoke attempt against the **real** `PriconneRe-TL` Serif tree correctly failed the new `verify_serif_alphaswap_scope` check: the live `Alpha/Serif/` folder genuinely contains AlphaSwap-colliding duplicates (loose root `chara_serif_14xx01*.png` shadowing `Global/<unit>/` copies — exactly the "AlphaSwap duplicate shadowing" the new preflight warning describes). This is the validator working as designed on real dirty data, not a production-logic bug; the disposable-workspace smoke above passes cleanly. `PriconneRe-TL` was not modified.

## 5. Push & publish

- Committed `94ccd52f9de45d1a673e356b4a07927f0242f978` on `feat/serif-refit-provenance` and pushed to `origin` (`ImaterialC/Quria-Texture-Studio`). No PR opened, no merge to `main`.
- This report committed to `ImaterialC/A` `main` at `Quria/Reports/2026-12-26-serif-part-1-branch-isolation-and-push.md`.
