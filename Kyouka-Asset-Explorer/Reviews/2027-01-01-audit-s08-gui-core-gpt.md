# S08 Audit — GUI Core Orchestrator & App Lifecycle

**Date:** 2027-01-01  
**Project under audit:** `ImaterialC/Kyouka-Asset-Explorer`  
**Audited ref:** `main` at `81fcce33c4fa2f508e6f746d76a61c97ddfa2016`  
**Version:** 1.1.6  
**Scope files:** `src/gui.py`, `assets/splash.py`, `assets/support.py`, `assets/icon.py`  
**Auditor:** Independent adversarial review

## Executive summary

The GUI's central thread-safety boundary is mostly sound: background work emits events rather than directly touching Tk widgets; the TruthVersion startup probe is isolated from Tk; tray callbacks enqueue commands; and both the telemetry state and transfer mailbox use locks. I found no Critical or High issue in this scope.

The clearest user-visible defect is an event-ordering race: the bounded activity queue is drained only 80 items per poll, but a completion event in the separate control queue is processed even when older activity events remain. An old stage/progress update can therefore overwrite the completed state on the next poll. A second, smaller issue is that the overflow policy drops the oldest activity item without preserving log events. There is also a weak-key registry whose tooltip-provider value captures its own widget key, defeating weak-key collection, and the busy-state traversal reaches into unrelated Toplevel windows.

The v1.1.6 TruthVersion/preview-key change is materially better than a simple filter-only cache key. I did not find a deterministic cross-version preview/download mismatch in the inspected paths. The automatic probe uses generation and host checks, and the resolved version is carried through `DataminePreview` into `_last_preview_key`. I also found no static frozen-asset path break: the Windows release builder explicitly adds the assets directory and the runtime uses module-relative paths. These conclusions are static only; no Windows executable or live Tk display was available here.

**Findings summary:** 0 Critical · 0 High · 1 Medium · 4 Low  
**Runtime validation:** not performed for native Windows Tkinter, DPI, window-manager, PyInstaller executable startup, or UnityPy-backed tasks.

## Audit method and evidence boundary

I inspected the four named files at the pinned commit, not a moving branch tip. I also inspected narrowly relevant call paths in `src/version_finder.py`, `src/dataminer.py`, `src/progress_telemetry.py`, `src/downloader.py`, `src/ui/metadata_dialogs.py`, `src/ui/tooltips.py`, `src/ui/tray_controller.py`, `src/config.py`, and `.github/release/build.py` to verify contracts at the boundaries used by the scope files.

The Python sandbox did not have UnityPy. I did not run a Tk mainloop or native Windows/Tk/DPI code under a display. The two sandbox checks below are deliberately pure-Python reproductions of the exact queue and weak-reference patterns in the source; they are not an end-to-end GUI test.

### Sandbox checks

1. **Queue ordering reproduction — [SANDBOX-PROVEN].** With 81 activity events queued and one completion event on the control queue, a pump that drains 80 activity items then reads the control queue applies completion while one old activity event remains. The next pump can still apply that old event.
2. **Weak-key retention reproduction — [SANDBOX-PROVEN].** A `WeakKeyDictionary` entry whose value is `lambda ..., target=widget: ...` keeps the key alive after all other widget references are deleted. This reproduces the closure shape in `_register_widget_tooltip`.

## 1. Real bugs

### R-01 — Medium — completion can overtake queued stage/progress events

**Tag:** [SANDBOX-PROVEN]  
**Locations:** `src/gui.py:7390-7405`, `7444-7455`, `7457-7464`, `7603-7652`, `7686-7716`

`_queue_ui_event` puts `done` and `error` into `_ui_control_queue`, while stage/progress events enter `_ui_queue`. In `_drain_queue`, the activity queue is drained for at most 80 items, then up to 20 control events are applied. The comment says the control signal is applied last so completion wins, but it is only last relative to the first 80 activity items in that pump.

A worker can enqueue more than 80 activity events before its completion event. In that case the GUI applies `done` and calls `_set_busy(False)`, but one or more old stage/progress items remain in `_ui_queue`. The next 60 ms poll applies them after completion. `_handle_ui_event` does not validate a run token for `stage` or `progress`; the producer-side token check in `_on_stage`/`_on_progress` only prevents newly generated stale events, not already-queued ones. The result is a progress bar or stage label that regresses after the run has finished, potentially leaving an idle app looking active.

The sandbox reproduction used 81 old activity events: 80 were processed before the control event, completion was applied, and the 81st old stage event remained for the next poll.

**Fix:** include the run token (and ideally a monotonically increasing sequence) in every stage/progress payload and discard an event at apply time unless it matches the active/completed run policy. Alternatively, use a single ordered event stream with a terminal barrier that cannot overtake prior activity events. Preserve logs separately if they must survive progress coalescing.

### R-02 — Low — queue overflow can discard logs, not just stale telemetry

**Tag:** [STATIC-VERIFIED]  
**Locations:** `src/gui.py:7306-7323`, `7437-7455`, `7727-7736`

The overflow path retries four times and calls `get_nowait()` on the activity queue without checking the discarded event kind. A `log` item is therefore just as likely to be evicted as an obsolete progress update. This conflicts with `_purge_stale_ui_progress_events`, which explicitly preserves log events, and the drain warning describes the count as “stale UI update(s)” rather than acknowledging log loss.

The 5,000-item bound is a reasonable protection against a slow UI, but the eviction contract is misleading: a burst of progress/log activity can discard diagnostic records. This is low likelihood under ordinary use, but it matters precisely during noisy or pathological runs when logs are most valuable.

**Fix:** coalesce/drop only replaceable stage/progress/telemetry events; put logs in a bounded-but-separate channel or give them a deliberate retention policy. Report dropped logs separately from dropped progress.

### R-03 — Low — weak-key tooltip registry retains its own keys through provider closures

**Tag:** [SANDBOX-PROVEN]  
**Locations:** `src/gui.py:743-744`, `837-855`, `857-866`

The explicit tooltip registry is a `weakref.WeakKeyDictionary`, but `_register_widget_tooltip` stores a value closure with `target=widget` as a default argument. The registry owns the closure; the closure owns the widget; the key therefore cannot become unreachable and the weak-key entry cannot be removed. The weak-key container does not provide the intended cleanup for this registration path.

The sandbox reproduced this exact retention pattern: after dropping the last ordinary reference and forcing collection, the weak reference still resolved and the registry still had one entry. The issue matters when registered widgets are destroyed/rebuilt while the app remains alive; the registry can retain the old Tkinter Python wrapper and its references.

The other tooltip path, `_bind_tooltip_provider`, also accepts arbitrary callbacks, so callers should avoid provider closures that capture their key widget strongly.

**Fix:** make the provider resolve the widget from the event argument, store a `weakref.ref(widget)` inside any callback that needs the widget, or store plain tooltip text instead of a widget-capturing closure. Add explicit registry removal on widget destruction as a second line of defense.

### R-04 — Low — `_set_busy()` crosses Toplevel ownership boundaries and has timing-dependent coverage

**Tag:** [STATIC-VERIFIED]  
**Locations:** `src/gui.py:7195-7220`, `7225-7260`, `7283-7288`; example independent window: `src/ui/metadata_dialogs.py:159-166`, `329-352`, `407-418`

When entering busy state, `_set_busy(True)` recursively traverses every child of the root and collects interactive controls. It descends into child trees before checking widget class, and it does not check whether a widget's toplevel is the main application window. Thus existing auxiliary Toplevels are swept into the main window's busy snapshot. For example, a DB↔Unity evidence report is a separately owned Toplevel and can itself launch a background inspection; its tree, export button, and other controls are nevertheless disabled by the root-wide walk.

The reverse edge is also inconsistent: the walk is a one-time snapshot. Help-menu commands remain available, and a Toplevel created after the busy sweep is not part of `_busy_widget_states`, so its controls are not disabled by the same policy. The bundle renamer and DB Browser popups already need explicit exceptions/cleanup, which is a sign that a recursive root-wide lock is the wrong abstraction.

This is not a deadlock: window-manager close and Escape bindings may still work. It is an ownership and behavior inconsistency, especially for independent dialogs whose own controller should decide which actions remain available while a task runs.

**Fix:** maintain an explicit registry of active dialogs with per-dialog `set_app_busy`/dispose contracts. Preserve Close, Escape, and Cancel actions, and do not recursively mutate controls owned by unrelated Toplevels. New dialogs should register against the current busy state when created.

### R-05 — Low — metadata inventory filtering performs a synchronous full Treeview rebuild per keystroke

**Tag:** [STATIC-VERIFIED]  
**Locations:** `src/gui.py:563-591`, `5130-5149`, `5166-5170`, `5228-5251`

`_bind_inventory_filter` attaches a `StringVar.trace_add("write", ...)` callback that immediately invokes `refill()`. The comment-field inventory is requested with a limit of 5,000, and its refill deletes the current Treeview children and reinserts every matching row synchronously. Each character typed into the filter can therefore trigger another full delete/insert pass on the Tk thread. The table inventory uses the same helper.

This is bounded work, not an unbounded algorithm, but it can visibly stall the window when filtering a large inventory. The trace itself is correctly removed when the Toplevel is destroyed; the problem is the synchronous refresh policy, not a missing trace cleanup.

**Fix:** debounce the trace with a short `after` delay, cancel the prior timer, and populate in bounded batches using a generation token (as the preview tree already does).

## 2. Overengineered / unpractical

### `src/gui.py` is still the application in all but widget construction

At the pinned commit, `src/gui.py` is **448,499 bytes / 9,828 lines**. A direct source scan finds **252 methods**, **107 assignments flattening child UI/controller attributes back onto `self`**, **77 `hasattr(self, ...)` checks**, and **222 `getattr(self, ...)` reads.** It builds 10 tab areas and retains much of the workflow, settings, task coordination, dialog construction, cross-tab routing, persistence, and shutdown logic.

M-09 extraction moved substantial widget construction into `src/ui`, but the main file remains a large facade that owns nearly every workflow. This is why the extraction did not proportionally reduce the orchestrator's responsibility or size.

### The alias layer is a compatibility tax

Patterns such as `self.stage_var = self._telemetry_footer.stage_var`, `self.log_text = self._log_tab_ui.text`, and the many `self.set_*` / `self.btn_*` assignments flatten UI objects into one shared namespace. This preserves old method call sites, but erases ownership: a reader cannot tell whether a widget belongs to a tab, a footer controller, or the app itself without chasing the assignment.

The large number of `hasattr`/`getattr` guards then makes partial initialization, legacy test instances, and optional widgets indistinguishable. A missing attribute can mean “not built yet,” “not supported in this run,” “disposed,” or “compatibility fallback.” Those are different states and should not share one dynamic lookup convention.

### State flags overlap rather than define explicit state machines

The constructor initializes separate flags/references for `_busy`, `_closing`, `_close_when_idle`, `_in_tray`, `_automatic_probe`, `_automatic_thread`, `_pending_probe`, `_refresh_requested`, `_adoption_scheduled`, `_version_guard_depth`, `_last_preview`, and `_last_preview_key`. Some are legitimate independent dimensions, but their interactions are spread through callback closures and guard clauses across thousands of lines.

The download tab already demonstrates a healthier direction with `DownloadTabState` and `reduce_download_tab_state`. Apply that discipline to job lifecycle, version discovery, and dialog management. Derive secondary booleans from one state object rather than allowing separate flags to drift.

### Too much glue remains in the orchestrator

The app coordinates tabs through lambdas, callback bundles, generic `(kind, payload)` tuples, compatibility facades, broad exception guards, and manual state mirroring. This is understandable as a migration strategy, but it is not a stable long-term architecture. It increases the number of implicit contracts and makes a change to one tab ripple through the main controller.

## 3. Opinions, criticisms, and suggestions

### What is working

- The basic “Tk owns widgets; workers publish events” boundary is correct.
- `_StartupProbe` avoids Tk references, and its result is adopted on the Tk thread after generation/host checks.
- `PipelineTelemetryState` and `TransferTelemetryMailbox` are lock-protected, so worker telemetry does not mutate the view directly.
- `DataminePreview.resolved_version` plus the v1.1.6 preview-key update closes the important cold-preview key gap: the key can move from an unknown version to the resolved version without throwing away a valid preview.
- `_bind_inventory_filter` removes its trace on window destruction; `SupportAuthorDialog.close()` cancels its GIF timer; and `HoverTooltip._hide()` cancels pending display work and destroys its popup.
- The close path is bounded rather than waiting forever: it polls cancellation and explicitly warns/forces exit after `CLOSE_DRAIN_TIMEOUT_SECONDS`. I did not find an unbounded drain loop in the inspected code.

### What still makes responsiveness fragile

The queue is the right direction, but it has two delivery policies (lossy activity and reliable control) without a shared ordering/sequence contract. That is the source of R-01. It should be one typed event protocol with explicit replaceability and per-run identity, not a pair of queues whose ordering is only locally documented.

The preview tree already populates in batches, but not all views follow that model. The 5,000-row inventory filter rebuild is synchronous, and the main window is still assembled before `mainloop()` begins. The splash is therefore a static prelude to synchronous construction rather than a true asynchronous startup screen. Keep expensive data preparation in workers and large Treeview population in bounded Tk batches.

### Highest-impact architecture changes

1. **Extract workflow coordinators, not just more widgets.** Start with `RunCoordinator` (task identity, cancellation, busy transitions, completion), `VersionCoordinator` (probe generations, pending/adoption), and `WindowRegistry` (dialog lifecycle/busy policy). They should be Tk-independent except for explicit view callbacks.
2. **Replace event strings and tuple payloads with typed events.** Every event should carry a run token; stage/progress events may be coalesced, logs need an explicit retention policy, and terminal events must not overtake older events silently.
3. **Stop flattening widget bundles.** Keep `self._settings_tab_ui`, `self._telemetry_footer`, `self._metadata_tab_ui`, etc. as the public ownership boundaries. Add thin, typed app methods where cross-tab coordination is necessary. Deprecate aliases in groups instead of adding more fallback guards.
4. **Make lifecycle state explicit.** Use one `RunState` and one `VersionProbeState` with transition functions. Keep tray/visibility as a separate concern. Add assertions for impossible combinations, such as closed + busy or pending probe + pinned version.
5. **Write deterministic state tests before adding more orchestration.** The queue-ordering and widget-registry cases in this report are small pure-Python tests. Add them to the project suite, then cover busy-dialog policy, cancellation completion, and preview-key transitions with fake workers and no Tk display.

My candid view: the GUI is not failing because it lacks another extraction pass over widget code. It is hard to change because it combines application workflow policy, UI ownership, and compatibility surface in one controller. The next major reduction should be a responsibility reduction: make `src/gui.py` a thin Tk composition root and move stateful coordination into small, testable services.

## 4. Requested area checklist

| Area | Result |
|---|---|
| Worker/UI thread boundary | Generally sound; queue terminal-order defect R-01 |
| Queue overflow and event ordering | R-01 and R-02 |
| `_set_busy()` / Toplevel ownership | R-04 |
| TruthVersion startup races | No deterministic defect found in the inspected generation/host checks; runtime race testing remains outstanding |
| v1.1.6 preview-key edge cases | No deterministic mismatch found; resolved-version key handoff is present |
| Shutdown / drain | Bounded 15-second wait; no unbounded hang found, but force-exit can truncate a slow cleanup |
| `StringVar` / `after()` cleanup | Inventory trace and explicit GIF/tooltip timer cleanup are present; synchronous 5k-row refresh R-05 |
| Tooltip memory | Weak-key closure retention R-03 |
| Frozen PyInstaller asset paths | Static packaging configuration includes `assets`, `config`, and the ICO; see runtime caveat below |
| Windows Tk / DPI | [UNVERIFIED-RUNTIME] no native Windows display or multi-monitor DPI run was performed |

### Frozen-build assessment

**[STATIC-VERIFIED]** The pinned `.github/release/build.py` uses PyInstaller `--onefile`, adds `assets:assets` and `config:config`, and includes `assets/kyouka.ico` as the executable icon. The assets directory at the audited commit contains the splash images, `Service.gif`, completion WebP files, and `kyouka.ico`. Runtime paths in `assets/splash.py`, `assets/support.py`, and `assets/icon.py` are module-relative, while `src/config.py` separates bundled `RESOURCE_ROOT` from writable frozen `APP_ROOT` (`KyoukaData`). This is a coherent one-file layout; no hard-coded executable-CWD dependency was found in these four asset helpers.

**[UNVERIFIED-RUNTIME]** I did not execute the packaged EXE, inspect its extracted `_MEIPASS` tree, or open its Tk windows on Windows. High-DPI behavior, taskbar/notification-area icon rendering, monitor transitions, and whether every bundled asset decodes correctly still require a Windows smoke test.

## 5. Prioritized remediation

1. Fix the event ordering/run-token bug (R-01); it is the only Medium finding.
2. Fix the weak-key callback retention and add a regression test (R-03).
3. Replace root-wide busy traversal with per-Toplevel busy ownership (R-04).
4. Debounce and batch large inventory filter updates (R-05); define log retention for overflow (R-02).
5. Use the next GUI refactor to extract workflow coordinators and remove flattened aliases rather than moving more widget factories.

## Source references

All source references below are pinned to the audited commit:

- [`src/gui.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/gui.py)
- [`assets/splash.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/assets/splash.py)
- [`assets/support.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/assets/support.py)
- [`assets/icon.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/assets/icon.py)
- [`.github/release/build.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/.github/release/build.py)
- [`src/config.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/config.py)
- [PyInstaller 6.16.0 command-line reference](https://pyinstaller.org/en/v6.16.0/man/pyinstaller.html)

---

**Audit disposition:** findings are review recommendations against the pinned source. No application source was modified. Native Windows Tkinter/DPI and UnityPy-dependent behavior remain unverified.
