# M-09.3 F1 Quick Guide verification

## Scope

Extracted the F1 Quick Guide dialog and eight sections into `src/ui/quick_guide_dialog.py`. `src/gui.py` retains the entry point, compatibility export and app-owned tooltip callback. Spine, Failed and Log remain separate slices. Log has app-level hooks that merit a separate audit.

Source PR [#182](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/182), head `0a08a54e7ae40b3d7b704eb253ca515862d2103d`, base `b113f347f3923e4ad11ada06758e5cdcb5f67942`.

## Local verification

- `python -m unittest tests.test_quick_guide_dialog tests.test_gui_localization tests.test_preset_capabilities_and_ui tests.test_completion_popup_and_tray` passed 55 tests.
- `python -m unittest discover -s tests -v` ran 1,004 tests with 1 failure and 5 skips. The final exact-head run took 157.499 seconds. The failure occurred before parsing the external `0000011.unity3d` Story sample. Expected SHA-256 `4c6e682d9f09b996e769ce533e7443c1aef06c42fcf999f5cf0e2f1b63523494`, observed `28ca31611e36668589aa691633d51591d2e4338a40c14edf47c1559f9b148e73` in `D:/Kyouka-Reference/sample`. The fixture and assertion were left unchanged.
- Five skips concern unavailable FIFO or symlink support and a POSIX-only executable stub.
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` passed. UnityPy, `src.gui` and visual asset imports passed.
- All eight section values match the base using an AST comparison. The new module passed `python -m ruff check src/ui/quick_guide_dialog.py`. Scoped Ruff comparison found no added findings by rule in the four existing changed Python files. Existing findings remain.

## Hosted verification

[Python quality checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50668608674) completed successfully for both Windows and Ubuntu on the PR head above, including compile, imports and unit tests. Hosted runners do not establish compatibility with the mismatched local sample.

## Remaining work

Interactive Tk visual checks remain deferred to the consolidated pass. The PR remains draft and unmerged. Live main is still 1.0.125. Open PR #181 reserves 1.0.126, so this draft has no new version allocation. Recalculate one patch increment from live main before promotion and update `src/__init__.py`, `README.md` and `LEDGER.md` together. Recheck exact-head CI after that change.

