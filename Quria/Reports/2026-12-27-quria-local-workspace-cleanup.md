# Quria Local Workspace Cleanup Report

- **Date:** 2026-12-27
- **Repository:** `D:\Quria-Texture-Studio` (`ImaterialC/Quria-Texture-Studio`)
- **Final Branch / HEAD:** `main` @ `6386a41c6e34d87e95b01668f85d262f033166cf` (`v0.1.10`, includes PRs #7–#10)
- **Final Working Tree:** Clean (`git status --short` returned 0 entries)

## 1. Name Calibration Backup Branch

- **Branch:** `codex/name-calibration-experiment`
- **Base:** `f3ec447bce2c2afa12ab091a9901b9e207274fd1` (`0.1.6`)
- **Backup Commit SHA:** `741be80ca8aa6ffb1daf69691eee3b7107ba97d2`
- **Remote Verification:** Confirmed via `git ls-remote origin codex/name-calibration-experiment`
- **Included Files (9 files, +1111 / -23):**
  - `.gitignore` (`_work/**/reports/Calibration/` line only)
  - `docs/reports/NAME_RENDER_CALIBRATION.md`
  - `src/quria/cli/main.py` (calibration-only hunks: `calibrate-name` subparser and command handler)
  - `src/quria/core/typography.py` (calibration profile and experimental renderer hunks)
  - `src/quria/modules/name/calibration.py`
  - `src/quria/modules/name/calibration_metrics.py`
  - `src/quria/modules/name/calibration_selection.py`
  - `src/quria/modules/name/qc.py` (`measure_rgba` refactor)
  - `tests/test_name_calibration.py`
- **Excluded:** Already-merged Serif Part 1 hunks, tracked/untracked `_work/` churn, and user-local config files.

## 2. Precheck & Removed Linked Worktrees

All 3 linked worktrees had empty `git status --short` and zero unique unmerged code relative to `origin/main` (`6386a41c`).

| Worktree | Branch / Ref | HEAD | Merge Verification | Action |
| :--- | :--- | :--- | :--- | :--- |
| `C:/Users/Cornelia/.copilot/repos/copilot-worktrees/Quria-Texture-Studio-jp-sync-gui/copilot-prewarm-verbose-spoon` | detached | `f3ec447` | Ancestor of `origin/main` | Removed via `git worktree remove` |
| `C:/Users/Cornelia/.copilot/repos/copilot-worktrees/Quria-Texture-Studio-jp-sync-gui/imaterialc-legendary-sniffle` | `imaterialc-jp-sync-gui-merge` | `d796dd9` | Ancestor of `origin/main` | Removed via `git worktree remove` |
| `D:/Quria-Texture-Studio-wt-serif-part1` | `feat/serif-refit-provenance` | `94ccd52` | `git diff --stat 94ccd52 6ceee0b` empty (squash-merged in PR #7) | Removed via `git worktree remove` |

`git worktree prune` completed cleanly.

## 3. Deleted Merged Local Branches

- `imaterialc-jp-sync-gui-merge` (`d796dd9`) — deleted with `-d`
- `feat/name-qc-side-by-side` (`353c252`) — deleted with `-d`
- `feat/serif-refit-provenance` (`94ccd52`) — deleted with `-D` (confirmed identical tree to PR #7 `6ceee0b`)

**Retained Branches:** `main`, `codex/name-calibration-experiment`, and untouched older unmerged branches (`feat/serif-module`, `feat/serif-qc-and-glyph-fallback`, `fix/fallback-midstring-truncation`, `fix/serif-reference-audit`).

## 4. Main Worktree Cleanup & Preserved Local Files

- Discarded already-merged Serif Part 1 local diffs and `_work/quria_serif/` tracked/untracked churn (`git checkout -- .`, `git clean -fd -- _work/quria_serif`).
- Removed stray Windows reserved filename `\\.\D:\Quria-Texture-Studio\nul`.
- **Preserved User-Local / Runtime Files:**
  - `config.json` (2,062 bytes, ignored by `.gitignore:14`)
  - `_work/quria_name/reports/Calibration/` (20.9 MB, kept in place outside Git tracking via `.git/info/exclude`)
- **Not Present Locally:** `name_overrides.json`, `serif_overrides.json`, `.venv/`

## 5. Final Verification & CLI Smoke

```text
branch=main
head=6386a41c6e34d87e95b01668f85d262f033166cf
status_count=0
D:/Quria-Texture-Studio  6386a41 [main]
```

```text
quria 0.1.10
usage: quria jp [-h] {check,sync} ...
```

Both `check` and `sync` subcommands are live under `quria jp`.
