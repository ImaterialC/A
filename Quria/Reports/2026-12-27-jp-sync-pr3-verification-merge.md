# Quria JP sync PR 3 — Verification & Merge Report

- **Status:** **MERGED & BUMPED** (`0.1.9 -> 0.1.10`)
- **PR:** https://github.com/ImaterialC/Quria-Texture-Studio/pull/10
- **Branch commit:** `5af0c16` (`feat/jp-sync-gui`, deleted locally and remotely)
- **Merge commit on `main`:** `fc00c00d7cd38f3c7aa6972c5f920619b89e1a35`
- **Automated patch bump commit:** `6386a41` (`chore(release): bump patch to 0.1.10 after PR #10`)
- **Handoff & Plan:**
  - [2026-12-27-jp-sync-pr3-handoff.md](https://github.com/ImaterialC/A/blob/4f2bcc387a0b36e2d9ec3deee4575a5f343c2348/Quria/Reports/2026-12-27-jp-sync-pr3-handoff.md)
  - [2026-12-26-kyouka-jp-sync.md](https://github.com/ImaterialC/A/blob/a6f6a5a7846987966246e10960e98a65f70715ce/Quria/Plans/2026-12-26-kyouka-jp-sync.md)

## Blocker Found & Resolved

During initial offscreen lifecycle testing, `SourcePickerRow.__init__` (`src/quria/gui/widgets.py`) connected `QLineEdit.textChanged(str)` directly to `self.changed.emit` (0-arg `Signal()`), raising `TypeError: changed() only accepts 0 argument(s), 1 given!` and preventing A→B→A snapshot invalidation on `SourcePickerRow` edits. After resolution (`@Slot(str) def _on_text_changed`), the full suite passed cleanly.

## Windows Disposable Smoke Results (Kyouka `1.0.148`, TruthVersion `10071920`)

All disposable checks ran in `C:\Users\Cornelia\AppData\Local\Temp\quria_jp_sync_verify` (deleted; live `D:\Quria-Texture-Studio`, `D:\Kyouka-Asset-Explorer-Beta`, `D:\CDN`, and `C:\[Gacha]\PriconneRe-TL` untouched):

| Check | Result | Notes |
|---|---|---|
| CLI `quria jp check --json` vs GUI startup check | **PASS** | Both reported `db_status=up_to_date`, `active=10071920`, `remote=10071920`, `kyouka=1.0.148`, `missing_name=0`, `missing_serif=1` (`unit_chara_serif_100101_01.unity3d`), `unresolved=["unit_chara_serif_108401png.unity3d"]`. |
| Delete `chara_serif_100101_02.png` → Check → **Update JP sources** → Recheck | **PASS** | Restored missing Serif PNGs; recheck showed `missing_name=0`, `missing_serif=0`, `actionable=False`, `update_visible=False` (no prompt for `unit_chara_serif_108401png.unity3d` alone). |
| Competing SQLite reader (`mode=ro`) open during DB advance (`10071910 -> 10071920`) | **PASS (safe fail)** | Kyouka failed cleanly with `PermissionError: [WinError 5] Access is denied`; reader stayed alive (`463` rows); stale previews/QC/galleries cleared in both Name and Serif modes; `_work` and `PriconneRe-TL` hashes unchanged. |
| Real DB advance (`10071910 -> 10071920`, `181101 シズル＆リノ` removed from DB + CDN) | **PASS** | DB updated to `10071920`; `chara_name_1811.png` and `chara_serif_181101.png` restored; `_work` and `PriconneRe-TL` hashes unchanged before manual **Run Pipeline**; manual **Run Pipeline** surfaced `(1811, None, 'chara_name_1811.png', 'EXISTING')` without restarting. |
| Name `InvalidPNGHeader` (`chara_name_1002.png`), Serif `INVALID_PNG` (`chara_serif_100201.png`), QC snapshot failure (`chara_serif_100301.png`) | **PASS** | Healthy canonical JP with corrupt QC snapshot did not offer repair (`repair=None`); damaged canonical JP offered single-file repair and restored valid PNGs; healthy `repair_paths` was a no-op; outside path was rejected (`error`); sibling SHA-256 hashes (`chara_name_1001.png`, `chara_serif_100101.png`) remained intact. |

## Automated Suite & CI Results

- **Local (`D:\Quria-Texture-Studio-jp-sync-gui` @ `5af0c16`):**
  - `py -3.12 -m compileall -q src/quria .github/scripts tests`: **PASS** (exit 0)
  - `QT_QPA_PLATFORM=offscreen PYTHONPATH=src py -3.12 -m pytest -v`: **140 passed** (exit 0)
  - `QT_QPA_PLATFORM=offscreen PYTHONPATH=src py -3.12 -m unittest discover -s tests -v`: **128 tests OK** (exit 0)
- **PR #10 CI checks (head `5af0c16`):**
  - `gui-smoke`: **pass** (39s)
  - `unit-tests`: **pass** (1m2s)
  - `publish / publish`: **fail** (46s) — known chronic non-blocking Riri 30s inventory timeout flake.

## Version Bump & Cleanup

- `src/quria/version.py`: `VERSION = "0.1.10"`
- `.github/version-bumps.log`: `10 0.1.9 0.1.10 fc00c00d7cd38f3c7aa6972c5f920619b89e1a35`
- Disposable temp directory `C:\Users\Cornelia\AppData\Local\Temp\quria_jp_sync_verify`: deleted.
- Worktree `D:\Quria-Texture-Studio-jp-sync-gui`: removed.
- Branch `feat/jp-sync-gui`: deleted locally and remotely.
- Original dirty `D:\Quria-Texture-Studio` (`codex/name-calibration-experiment`): untouched.
