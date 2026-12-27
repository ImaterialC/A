# Quria JP sync PR 3 — Verification & Blocker Report

- **Status:** **BLOCKED (stop before PR/merge)** — genuine production-logic bug found in `src/quria/gui/widgets.py` during offscreen GUI lifecycle testing.
- **Worktree (preserved for inspection):** `D:\Quria-Texture-Studio-jp-sync-gui` on `feat/jp-sync-gui` (base `origin/main` @ `d796dd97a63bbc574a1a63f1fe3d1b3d7ebb682f`, `v0.1.9`).
- **Handoff & Plan:**
  - [2026-12-27-jp-sync-pr3-handoff.md](https://github.com/ImaterialC/A/blob/4f2bcc387a0b36e2d9ec3deee4575a5f343c2348/Quria/Reports/2026-12-27-jp-sync-pr3-handoff.md)
  - [2026-12-26-kyouka-jp-sync.md](https://github.com/ImaterialC/A/blob/a6f6a5a7846987966246e10960e98a65f70715ce/Quria/Plans/2026-12-26-kyouka-jp-sync.md)

## Genuine Production-Logic Bug Found (`src/quria/gui/widgets.py`)

In `SourcePickerRow.__init__` (`src/quria/gui/widgets.py` lines 129 and 140):

```python
self.local_edit.textChanged.connect(self.changed.emit)
...
self.cdn_edit.textChanged.connect(self.changed.emit)
```

`QLineEdit.textChanged(str)` emits 1 string argument, whereas `SourcePickerRow.changed = Signal()` accepts 0 arguments. Connecting directly to `self.changed.emit` (instead of `self.changed` or a 0-arg wrapper) fails at runtime with:

```text
TypeError: changed() only accepts 0 argument(s), 1 given!
```

### Impact

- Editing any `SourcePickerRow` field (including `KyoukaSettings.root`, `KyoukaSettings.python`, `row_master_db`, `row_jp_dir`, etc.) never emits `SourcePickerRow.changed`.
- Consequently, `QuriaMainWindow._sync_config_from_fields` and `_invalidate_changed_sources` do not fire on `SourcePickerRow` edits, breaking A→B→A snapshot invalidation during an active JP check (confirmed by `TestSerifPluginAndGuiSmoke.test_jp_sync_gui_lifecycle_and_recovery` failing at `tests/test_serif_plugin_and_gui_smoke.py:352` with `AssertionError: JPCheck(...) is not None` and `TypeError: changed() only accepts 0 argument(s), 1 given!` on stderr).

### Minimal Repro

```python
from PySide6.QtWidgets import QApplication
from quria.gui.widgets import SourcePickerRow

app = QApplication([])
r = SourcePickerRow("Test")
fired = []
r.changed.connect(lambda: fired.append(1))
r.local_edit.setText("abc")
# Prints: FIRED: [] and stderr: TypeError: changed() only accepts 0 argument(s), 1 given!
```

## Windows Disposable Smoke Results (Kyouka `1.0.148`, TruthVersion `10071920`)

All disposable checks ran in `C:\Users\Cornelia\AppData\Local\Temp\quria_jp_sync_verify` (subsequently deleted; live `D:\Quria-Texture-Studio`, `D:\Kyouka-Asset-Explorer-Beta`, `D:\CDN`, and `C:\[Gacha]\PriconneRe-TL` untouched):

| Check | Result | Notes |
|---|---|---|
| CLI `quria jp check --json` vs GUI startup check | **PASS** | Both reported `db_status=up_to_date`, `active=10071920`, `remote=10071920`, `kyouka=1.0.148`, `missing_name=0`, `missing_serif=1` (`unit_chara_serif_100101_01.unity3d`), `unresolved=["unit_chara_serif_108401png.unity3d"]`. |
| Delete `chara_serif_100101_02.png` → Check → **Update JP sources** → Recheck | **PASS** | Restored missing Serif PNGs; recheck showed `missing_name=0`, `missing_serif=0`, `actionable=False`, `update_visible=False` (no prompt for `unit_chara_serif_108401png.unity3d` alone). |
| Competing SQLite reader (`mode=ro`) open during DB advance (`10071910 -> 10071920`) | **PASS (safe fail)** | Kyouka failed cleanly with `PermissionError: [WinError 5] Access is denied`; reader stayed alive (`463` rows); stale previews/QC/galleries cleared in both Name and Serif modes; `_work` and `PriconneRe-TL` hashes unchanged. |
| Real DB advance (`10071910 -> 10071920`, `181101 シズル＆リノ` removed from DB + CDN) | **PASS** | DB updated to `10071920`; `chara_name_1811.png` and `chara_serif_181101.png` restored; `_work` and `PriconneRe-TL` hashes unchanged before manual **Run Pipeline**; manual **Run Pipeline** surfaced `(1811, None, 'chara_name_1811.png', 'EXISTING')` without restarting. |
| Name `InvalidPNGHeader` (`chara_name_1002.png`), Serif `INVALID_PNG` (`chara_serif_100201.png`), QC snapshot failure (`chara_serif_100301.png`) | **PASS** | Healthy canonical JP with corrupt QC snapshot did not offer repair (`repair=None`); damaged canonical JP offered single-file repair and restored valid PNGs; healthy `repair_paths` was a no-op; outside path was rejected (`error`); sibling SHA-256 hashes (`chara_name_1001.png`, `chara_serif_100101.png`) remained intact. |

## Automated Suite & Lint State (Exact Tree in Preserved Worktree)

- `py -3.12 -m compileall -q src/quria .github/scripts tests`: **PASS** (exit 0)
- `QT_QPA_PLATFORM=offscreen PYTHONPATH=src py -3.12 -m pytest -v`: **139 passed, 1 failed (63 subtests passed)** in 41.92s — failure: `TestSerifPluginAndGuiSmoke::test_jp_sync_gui_lifecycle_and_recovery` at `tests/test_serif_plugin_and_gui_smoke.py:352` due to the `SourcePickerRow.changed` `TypeError` above.
- `ruff check --select F,E9` on all 6 `src/` files + `tests/test_serif_plugin_and_gui_smoke.py`: 0 errors on new/changed lines (2 pre-existing `F401` unused imports on untouched lines: `src/quria/gui/main_window.py:68` `render_qc_html`, `tests/test_serif_plugin_and_gui_smoke.py:17` `add_serif_override`).
- Chores completed in preserved worktree (uncommitted): `README.md` GUI usage notes added; `tests/test_serif_plugin_and_gui_smoke.py` extended with `test_jp_sync_gui_lifecycle_and_recovery`.
- `src/quria/version.py` (`0.1.9`) and `.github/version-bumps.log`: untouched.
