# Hardening PR 3 verification

**Verdict: PASS.** Branch `fix/hardening-pr3-search-gui-cli-polish` pushed to `ImaterialC/Kyouka-Asset-Explorer-Beta` at commit `64c34b3d164b677164884e9b1f2a101c78998727` (base `origin/main` `3100820932960811a950fcf30c9d30c01f6bf813`, v1.0.146). No PR opened and nothing merged; Lead Web AI owns PR creation, exact-head CI, and merge.

Scope verified: A-04, A-14..A-23 across the 21 Smart Agent files. `D:\Kyouka-Asset-Explorer-Beta` was not touched; all work ran in isolated worktree `D:\Kyouka-pr3`.

## Prechecks

- Branch `fix/hardening-pr3-search-gui-cli-polish`, HEAD == live `origin/main` == `31008209` (re-fetched before version sync; still `1.0.146`).
- Exactly the 21 expected files modified; zero untracked files.
- Out-of-scope files confirmed unmodified via `git diff 31008209 -- <paths>`: `src/coneshell_v3.py`, `src/cdb_*`, `src/db_updater.py`, `src/asset_bundle.py`, `src/story_deserializer.py`, `src/cysp2skel.py`, `src/dataminer*.py`, `src/delta_update.py`.

## Compilation and focused regression suites

- `py -3.12 -m py_compile` on all 21 modified files: clean.
- All 12 focused suites together (`tests.test_cdn_explorer_tree`, `test_intent_resolver`, `test_metadata_catalog`, `test_alias_catalog`, `test_explorer_tab`, `test_settings_tab`, `test_download_tab`, `test_spine_tab`, `test_gui_settings_and_presets`, `test_completion_popup_and_tray`, `test_startup_probe`, `test_cli_exit_codes`): **Ran 234 tests — OK, skipped=1** (~24 s).

## Real native Windows Tk full-shell and CLI smoke

Disposable script `D:\Temp\kyouka_pr3_smoke.py` (real `tk.Tk`, `tk scaling 2.0`, `RuntimeSettings.load` patched to an isolated temp output dir; no real config/output touched). **12/12 checks PASS:**

- `_compute_clamped_window_geometry`: exact expected tuples for 2000x1600, 1280x800, 800x600, 1024x768, and degenerate 0x0 inputs.
- Full `KyoukaAssetExplorerApp` shell forced to `980x680` @ scaling 2.0: Settings tab selected; `btn_save_settings` and `btn_reset_settings` mapped with bottom edge at y=567 <= 680 (pinned below the scroll viewport, no scrolling needed).
- `btn_clear_typetree`: zero horizontal clipping (x=390, w=92, fully inside 980 px) and reachable by vertical scroll at canvas fraction 0.75 (single-column layout at this width).
- `_set_busy(True)`: `Edit User Aliases (user_aliases.json)...` and `Reload Aliases` -> `disabled`; `Open Alias Folder...`, `Open Output Folder...`, `Exit Kyouka` stay `normal`. `_set_busy(False)` restores all five to `normal`.
- Trace teardown: all 6 `DownloadRightPanelWidgets` vars (`manifest_filter_var`, `bundle_filter_var`, `file_filter_var`, `except_filter_var`, `cdb_export_scope_var`, `cdb_local_input_var`) reach `trace_info() == []` after frame destroy and accept post-destroy writes; `SpineTab.unit_var` trace cleared, post-destroy `set("101001")` fires zero callbacks; both metadata inventory dialogs' captured `filter_var`s cleared on Toplevel destroy with zero `TclError`.
- Cancel-and-exit: `force_quit=True` while busy sets `_close_when_idle`, sets the cancel event, drains, and destroys the root; a wedged-worker drain with `CLOSE_DRAIN_TIMEOUT_SECONDS` patched to 0.05 forces exit and destroys the root.
- CLI smoke: `pae_gui.py` contains zero Indonesian fragment (`"lalu klik"` absent; English `then double-click 'run_gui.bat'` present); `src/cli.py --workers 0 --manifest __nomatch__` through `_run_noninteractive` clamps `settings.max_workers` to `1` (exit 0, in-memory settings only — no config/output writes).

Note: Tk prints benign `invalid command name "..._drain_queue"` after-script noise on abrupt `root.destroy()`; the reschedule pattern is identical at base `31008209` and unrelated to this PR.

## Static hygiene

- **Ruff** (`py -3.12 -m ruff check`, concise, same 21 files, diffed against base worktree at `31008209`): head **102 findings vs base 111** — zero added findings, and **zero `F401`/`F821`/`F841`** in the final tree. Mechanical fixes applied in one pass: I001 import sorting (`priconne_asset_extractor.py`, `tests/test_gui_settings_and_presets.py`, `src/metadata_catalog.py`), UP035/PYI025 `typing.AbstractSet` -> `collections.abc.Set as AbstractSet` (`src/metadata_catalog.py`), B023 loop-variable binding in the new inventory-trace test, removal of genuinely unused `import os` (test file) and `get_master_db_path` (`src/gui.py`), `Sequence` added via `collections.abc` fixing pre-existing F821, and `# noqa: F401` on the intentional `DANGER_TOOLTIP_COLORS`/`is_danger_tooltip` re-export line (still imported by tests via `src.gui`).
- **G-09 AST import check** across `src/ui/*.py`: **0 added violations**. The only hits (`from PIL import ...` x2, lazy `import pystray`) are byte-identical at base `31008209` — deliberate lazy optional-dependency imports inside function bodies, unchanged by this PR. All four PR-touched `src/ui/` modules are clean.
- **Zero-JP scan**: `git diff 31008209` added lines scanned with the full JP range — **0 added raw Japanese characters** (docs included; an earlier console-encoding false positive was re-verified by decoding the diff as UTF-8).
- `git diff --check`: clean.

## Version and doc sync (post-verification)

`origin/main` re-verified still `31008209` before editing. Updated `src/__init__.py` (`__version__ = "1.0.147"`), `README.md` version header, `LEDGER.md` revision preamble + new `1.0.147` current-revision entry, and concise owning notes: `docs/ledger/DELTA_AND_GUI.md` (A-15 Options busy-lock, A-16 Settings scroll/clamp, A-17 trace teardown on Download/Spine/inventory dialogs, A-18 bounded drain + escape hatch, A-19 dead method, A-22 drop-lock/probe re-arm) and `docs/ledger/INVENTORY_AND_EVIDENCE.md` (new "Explorer intent precision and search evidence (1.0.147)" section: A-04 G-07 fallback, A-14 provenance/UB slots, A-23 `MAX_RESOLVED_UNIT_IDS` parity). Zero raw JP in edited docs.

## Final `quality.yml` gate (final tree)

- `py -3.12 -c "import UnityPy; from src.config import HAS_UNITYPY; assert HAS_UNITYPY"`: **UnityPy import OK**.
- `py -3.12 -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`: clean.
- `py -3.12 -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"`: clean.
- `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ py -3.12 -m unittest discover -s tests`: **Ran 1124 tests — OK, skipped=29, 0 failures** (~101 s).

Transparency note: an earlier discovery run accidentally executed real local Story fixtures because `set KYOUKA_STORY_SAMPLE_DIR=...` was issued with cmd syntax inside a bash shell and never exported. That run reported 1 failure — `test_nine_additional_story_prefix_samples_parse_without_modification` for `0000011.unity3d`, a pinned-fixture SHA-256 mismatch (local file is 3096 bytes vs pinned 3148). Reproduced **identically at base `31008209`** in a detached worktree, proving pre-existing local fixture drift unrelated to this PR; with the intended env override the suite is fully green as above.

## Commit

`64c34b3d164b677164884e9b1f2a101c78998727` — `fix(search,gui,cli): harden Explorer G-07, intent precision, and Tk lifecycle (v1.0.147)` — 26 files (21 Smart Agent + 5 version/doc sync), pushed to `origin/fix/hardening-pr3-search-gui-cli-polish`. Working tree clean after push.
