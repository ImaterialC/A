# Kyouka Asset Explorer — Segment 5 GUI / CLI Audit

**Audit date:** 2026-12-26 (Asia/Jakarta)  
**Target:** `ImaterialC/Kyouka-Asset-Explorer-Beta`  
**Version / commit:** `1.0.142` / `ef2ff663acd3c96d011829aa39386f44b18f6d2c`  
**Requested scope:** post-M-09 GUI shell and extracted `src/ui/*` modules, Tk thread/lifecycle behavior, G-12 busy lock, DPI/minimum geometry, CLI parity and settings isolation.  
**Result:** 5 actionable findings (3 Medium, 2 Low). No Critical or High finding established.

## Executive summary

The uploaded repository snapshot matches the requested commit. All 26 Python modules under `src/ui/` were scanned for forbidden `src.gui` imports; none were found. The application shell constructed successfully under Xvfb with all 11 expected tabs. The activity/control queue design follows the documented separation: worker callbacks enqueue data and Tk widget updates are applied by the Tk-side queue dispatcher.

Five concrete defects were reproduced or directly verified:

1. The `Options` menu bypasses G-12 while a foreground operation is busy; `Edit User Aliases` and `Reload Aliases` remain enabled.
2. The Settings page clips controls outside the viewport at the 980×680 minimum geometry under `tk scaling=2.0`; the TypeTree Clear and Save Settings buttons cannot be reached.
3. Both Metadata inventory dialogs leave `StringVar` write traces attached to the root Tcl interpreter after their Toplevels are destroyed, retaining dialog closures/data and allowing stale callbacks to touch destroyed Treeviews.
4. `DownloadTab.dispose()` removes only two of the right panel's traces; six right-panel traces survive destruction and still dispatch callbacks. `SpineTab` also owns an untracked trace without a destroy/dispose path.
5. CLI `--workers 0` is silently ignored because the code tests truthiness instead of whether the option was supplied.

No reproducible G-09 import violation, background-thread widget call, run-token/queue race, CLI settings persistence leak, or incorrect CLI exit-code behavior was established in this pass.

## Scope and method

- Inspected `src/gui.py`, all 26 `src/ui/*.py` modules, `src/cli.py`, `priconne_asset_extractor.py`, `kyouka_asset_explorer.py`, and `pae_gui.py` from the uploaded ZIP.
- Cross-checked the GUI/task-lock and queue contracts in `docs/ledger/DELTA_AND_GUI.md` and the repository's audit/engineering notes.
- The ZIP has no `.git` directory. The target commit was independently resolved through GitHub to the full SHA shown above.
- The supplied database artifact is `master_cdb_derived.db`; no `master.db` file was present in the ZIP. No database-content defect is claimed in this GUI/CLI audit.
- Used Python AST scans, `compileall`, focused pytest selections, direct CLI argument repros, and real Tk execution under Xvfb.

## Findings

### [Medium] G-12 does not lock state-changing Options menu commands

**Locations**

- `src/gui.py:913-940` — `_build_menubar()` creates the Options commands.
- `src/gui.py:6276-6347` — `_set_busy()` disables/restores widget controls, but never changes `self.options_menu` entry states.
- `src/gui.py:990-1022` — `_edit_user_aliases()` can create the user alias template and open it in an external editor.
- `src/gui.py:1036-1062` — `_reload_aliases()` clears catalog caches, invalidates the Explorer alias cache, rebuilds `AliasCatalog`, and updates UI state.
- Contract: `docs/ledger/DELTA_AND_GUI.md:99` says foreground jobs disable state-changing controls while preserving the documented exceptions.

**Evidence / reproduction**

1. Construct `KyoukaAssetExplorerApp` under a real Tk display.
2. Start a foreground job, or call `app._set_busy(True)` to put the shell into the same busy state.
3. Inspect `app.options_menu.entrycget(0, "state")` and `entrycget(3, "state")`: both remain `normal`.
4. Invoke `Edit User Aliases` or `Reload Aliases` while the foreground job is still active. Both commands are reachable despite G-12 being active.

The other Options commands are not the core finding: opening folders is read-only, and `Exit Kyouka` is intentionally available because the application has a safe cancellation/close flow. The defect is specifically that the state-changing alias-edit/reload actions bypass the busy lock.

**Impact**

An operator can edit the alias source or invalidate/rebuild alias-related application caches while a foreground operation is in progress. This violates the documented task-lock boundary and makes the UI's busy state incomplete.

**Minimal fix**

Include the state-changing menu entries in the busy-state snapshot/restore logic (preserving their pre-busy states), disabling the Edit User Aliases and Reload Aliases command entries while busy. Add defensive `_busy` guards to `_edit_user_aliases()` and `_reload_aliases()` so direct callbacks cannot bypass the lock. Leave safe-close and read-only folder actions available if that remains the intended policy.

### [Medium] Settings controls fall outside the 980×680 minimum-size viewport at Tk scaling 2.0

**Locations**

- `src/gui.py:520-521` — startup geometry is `1180x820`, with a minimum of `980x680`.
- `src/gui.py:2056-2085` — `SettingsTab.frame` is installed directly as the Settings notebook page.
- `src/ui/settings_tab.py:53-61` — Settings uses a fixed two-column frame with left/right panels.
- `src/ui/settings_tab.py:386-419` — TypeTree path controls and the Browse/Clear button row.
- `src/ui/settings_tab.py:421-435` — Save Settings and Reset buttons.

**Evidence / reproduction**

1. Create the full application under Xvfb.
2. Set `root.tk.call("tk", "scaling", 2.0)`, then set the window to `980x680`.
3. Select the Settings tab and call `root.update()`.
4. Measure widget bounds relative to the main window. In the reproduced full-shell run:

   - Main window: `980×680`.
   - Settings page requested size: `1246×725`; actual page allocation: `956×331`.
   - TypeTree Clear button: right edge `1039`, bottom edge `737`.
   - Save Settings button: bottom edge `975`.

Both buttons extend outside the visible window. The page has no scrollable Canvas/Scrollbar or responsive single-column fallback, so this is not merely a clipped decorative element: the user cannot reach the clear/save actions at the configured minimum size under this scaling.

The standalone regression test `test_settings_tab.py::SettingsTabTests::test_standalone_fit_inside_980x680_at_tk_scaling_2` independently asserts those same bounds and fails on the Clear button. The full application shell allocates less vertical space because the notebook shares the window with the header and footer, making the inaccessible Save button particularly clear.

**Impact**

Settings operations become inaccessible at a supported minimum geometry/high-scaling combination. Users may be unable to save configuration or clear the TypeTree path without enlarging the window beyond the available display area.

**Minimal fix**

Make the Settings page responsive: reflow the two columns at narrow widths and place the full form in a vertically scrollable container (or keep its action row fixed and visible). Add a real-shell geometry test that selects Settings at `980x680` with scaling 2.0 and checks the actual viewport, not only a standalone frame.

### [Medium] Metadata inventory dialog traces survive Toplevel destruction

**Locations**

- `src/gui.py:4172-4228` — `_show_metadata_inventory()` creates `filter_var`, registers `_refill` at line 4226, then destroys the dialog through its Close button.
- `src/gui.py:4250-4334` — `_show_metadata_comment_inventory()` repeats the same pattern; its trace is registered at line 4330.

**Evidence / reproduction**

Both methods create `filter_var = tk.StringVar()` without storing the trace ID. Each then registers a closure (`_refill`) that captures the inventory list and Treeview. There is no `trace_remove()` or Toplevel `<Destroy>` cleanup for either trace.

With a real Tk root, opening the first inventory dialog gives the filter variable one write trace. After destroying its Toplevel, `trace_info()` still reports one trace. Writing that variable after destruction invokes `_refill`; the callback attempts `tree.get_children()` on the destroyed Treeview and emits a `TclError` (`invalid command name ...treeview`). The same construction and missing cleanup exist in the comment/text inventory dialog.

**Impact**

Every open/close cycle leaves the Tcl trace and its Python callback closure registered until the application interpreter exits. The closure retains the inventory list (up to the method's configured 2,000/5,000 item limit), the `filter_var`, and the destroyed Treeview wrapper. Repeatedly opening these dialogs therefore accumulates retained dialog state and leaves callbacks capable of targeting dead widgets.

**Minimal fix**

Keep the trace token for each dialog and remove it from a Toplevel destroy handler. Make cleanup idempotent and ensure it runs for both the window manager close path and the Close button. Add a real-Tk regression that asserts `trace_info()` is empty after each dialog is destroyed and that no callback runs against a dead Treeview.

### [Low] DownloadTab teardown leaves six right-panel traces attached; SpineTab has another unowned trace

**Locations**

- `src/ui/download_right_panel.py:1291-1298` — one `trace_add()` for each of Manifest, AssetBundle, and File filter variables.
- `src/ui/download_right_panel.py:1317` — `except_filter_var` trace.
- `src/ui/download_right_panel.py:1646-1653` — CDB export-scope and local-input traces.
- `src/ui/download_tab.py:449-484` — `_on_destroy()` calls `dispose()`, but `dispose()` removes only `_manifest_trace_id` and `_cdn_trace_id`; it does not dispose the right-panel-owned traces.
- `src/ui/spine_tab.py:36-37` — `SpineTab` installs an untracked `unit_var.trace_add()` and has no corresponding `<Destroy>`/`dispose()` cleanup.

**Evidence / reproduction**

Using the real-Tk `DownloadTab` builder, the following right-panel variables retain traces after `tab.frame.destroy()`:

- `manifest_filter_var`: 1 remaining trace (2 before destroy; the outer DownloadTab-owned trace is removed).
- `bundle_filter_var`: 1.
- `file_filter_var`: 1.
- `except_filter_var`: 1.
- `cdb_export_scope_var`: 1.
- `cdb_local_input_var`: 1.

Changing those variables after the frame is destroyed still dispatches callbacks: the three manual filter traces call `on_manual_filter_edit`, and the exclusion trace calls `on_except_filter_edit`. The CDB traces also remain registered. `SpineTab` has the same ownership gap for its unit-ID variable if that tab frame is destroyed independently.

**Impact**

The extracted tabs are not self-contained with respect to trace ownership. A destroyed/rebuilt tab retains callback closures and can emit stale updates after its widgets are gone. This is mostly a lifecycle/reconstruction leak rather than an application-exit leak, so severity is Low.

**Minimal fix**

Have `DownloadRightPanelWidgets` own every `(variable, trace_id)` pair and expose an idempotent `dispose()`. Call it from `DownloadTab.dispose()`. Give `SpineTab` a matching `dispose()` and destroy binding. Add a teardown test that destroys each frame and verifies no trace remains and no callback fires.

### [Low] Explicit CLI `--workers 0` is silently ignored

**Locations**

- `src/cli.py:779` — `--workers` is parsed as an integer.
- `src/cli.py:1117-1120` — `args.workers` is tested by truthiness, unlike `args.convert_workers`, which is tested against `None`.

**Evidence / reproduction**

Run the noninteractive manifest path with `RuntimeSettings(max_workers=9)` and mocked Dataminer execution:

- `--workers 0` exits successfully but leaves `settings.max_workers == 9`.
- `--workers -1` applies the clamp and sets it to `1`.
- `--workers 1` sets it to `1`.
- `--workers 15` clamps to `12`.

Thus the explicit zero value is not clamped or rejected; it silently falls back to the existing setting. This is inconsistent with the adjacent `--convert-workers` branch, which applies its lower bound whenever the flag is supplied.

**Impact**

Automation or scripts that pass `--workers 0` expecting the documented minimum behavior do not get the requested worker setting and receive no warning.

**Minimal fix**

Use `if args.workers is not None:` and then clamp to `1..12`, or reject zero with a parser error and clarify the accepted range in `--help`. Add CLI tests for `0`, negative values, the upper bound, and omission (`None`).

## Verified non-findings

- **G-09:** AST scan of all 26 `src/ui/*.py` files found zero `src.gui` imports (including `from src import gui` and relative `gui` imports).
- **Import/build sanity:** `compileall` passed for the scoped GUI, UI, CLI, and launcher modules. The full `KyoukaAssetExplorerApp` constructed under Xvfb with 11 tabs.
- **Tk worker boundary / queue design:** `_run_in_background()` executes the task on a worker thread and publishes `done`/`error` through `_queue_ui_event()` (`src/gui.py:6476-6494`). The queue dispatcher applies events on the Tk thread (`src/gui.py:6509` onward; control events are drained at `6754-6771`), and reschedules polling in `finally` at `6788-6794`. No reproducible direct worker-thread Tk widget call or run-token race was found in the audited paths.
- **CLI settings isolation:** local Parser Lab/CDB/alias operations use a fresh `RuntimeSettings()` at `src/cli.py:1375-1380`; normal network/noninteractive commands load runtime settings at `1382`. No unintended settings write was identified in those paths.
- **CLI exit codes:** `_summary_exit_code()` maps cancellation to 130, failure to 1, and success to 0; targeted tests in `tests/test_cli_exit_codes.py` passed. No exit-code defect was established.
- **Explorer width assertion:** one narrow-geometry test measured a 943px parent request against a 940px internal target, but the actual container remained within the 980px viewport. I did not count that margin-only discrepancy as a user-visible clipping defect.

## Validation notes and limits

- `python -m compileall -q src/gui.py src/ui src/cli.py priconne_asset_extractor.py kyouka_asset_explorer.py pae_gui.py` — passed.
- Focused real-Tk GUI test selection under Xvfb: **122 passed, 47 subtests passed, 3 failed**. One failure is the reproduced Settings clipping. The Explorer narrow-geometry assertion is 3px above its 940px internal margin target while still inside the 980px viewport; the import-isolation failure observes `PIL` already present in `sys.modules` in this environment and is not a G-09 violation.
- Focused headless selection: **144 passed, 16 skipped, 83 subtests passed, 2 failed**. The settings worker-count expectation is affected by this host's CPU-affinity limit; the import-isolation failure is the preloaded-`PIL` condition described above.
- A full `xvfb-run -a python -m pytest -q` run was attempted but did not complete within the 120-second command limit (progress had reached approximately 37%). No full-suite pass claim is made.
- Real-Tk reproductions for menu state, Settings geometry, Metadata dialog traces, and DownloadTab trace teardown were run independently of the partial full-suite run.

## Recommended fix order

1. Fix the G-12 menu bypass (small, direct behavioral correction).
2. Fix Metadata inventory dialog trace teardown (normal repeated user action can retain large result sets).
3. Make Settings reachable at the minimum geometry/scaling target.
4. Complete extracted-tab trace ownership/teardown for DownloadRightPanel and SpineTab.
5. Correct `--workers` explicit-value handling and add CLI coverage.

---

**Audit conclusion:** M-09's G-09 import boundary and the principal worker-to-Tk queue marshalling look intact in the inspected baseline. The most actionable regressions are the Options-menu G-12 bypass, unowned `StringVar` traces, and Settings geometry clipping. The CLI parity issue is small but deterministic.