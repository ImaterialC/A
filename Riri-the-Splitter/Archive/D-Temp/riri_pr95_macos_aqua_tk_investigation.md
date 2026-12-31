# Independent macOS Aqua Tk Investigation --- Riri-the-splitter PR #95

**Repository:** `ImaterialC/Riri-the-splitter`\
**Comparison:** `main` at `831c3d87` vs Draft PR #95 at `3050f7a3`\
**Audit mode:** Read-only source comparison; no repository, Git, PR, or
CI changes made.

## Executive summary

The most important difference is in the **test harness**, not a
statically proven production defect.

The `main` GUI tests primarily construct `RiriDashboard` against fake Tk
objects. PR #95 adds real-Tk integration tests, a helper that creates a
fresh `tk.Tk()` for each invocation, and a manual event-loop pump for
deferred dashboard startup. This introduces repeated creation and
destruction of Tcl/Tk interpreters in one Python process on macOS.

That is a credible explanation for the observed Aqua Tk 8.6 hang, but
static source inspection cannot prove that it is the cause. The logs
stopping after `GuiHardeningTests` are consistent with the first real-Tk
test in the next class, but do not distinguish a hang in `tk.Tk()`,
modal-sheet setup, dashboard construction, or event-loop/geometry
processing.

**Recommended smallest next step:** use one hidden shared `tk.Tk()`
interpreter with a separate `tk.Toplevel` per real-GUI test, and retain
a dedicated production-root integration test in an isolated subprocess
with a hard timeout. If that does not resolve the hang, instrument the
dashboard startup stages before changing production widgets.

## 1. Compared sources and baseline

-   `main` mirror map:
    <https://github.com/ImaterialC/Riri-the-splitter/blob/ai-slices/ai-code-slices/00_MAP.md>
-   PR #95 mirror map:
    <https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/00_MAP.md>
-   Main GUI tests:
    <https://github.com/ImaterialC/Riri-the-splitter/blob/ai-slices/tests/test_riri_gui.py>
-   PR GUI tests:
    <https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/tests/test_riri_gui.py>
-   Main GUI implementation:
    <https://github.com/ImaterialC/Riri-the-splitter/blob/ai-slices/src/riri_splitter/gui.py>
-   PR GUI implementation:
    <https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py>

The comparison is against the supplied exact abbreviated SHAs. The
published mirrors were used to inspect the large files without relying
on truncated monolithic-file output.

## 2. Did `main` already exercise multiple real Tk roots and dashboards?

**No, not in the relevant GUI test coverage inspected.**

In `main`:

-   `tests/test_riri_gui.py`, **Orig Lines 1440--1539**, contains
    `_build_headless_dashboard`.
-   It supplies `FakeRoot`, `FakeWidget`, `FakeVar`, and `FakeStyle`.
-   It patches `riri_gui.tk` and `riri_gui.ttk` while constructing
    `RiriDashboard`.
-   This exercises Python-side dashboard setup but does not create a
    real Tcl interpreter, Aqua window, native Tk geometry negotiation,
    or native widget teardown.
-   The main production entry point at `src/riri_splitter/gui.py`,
    **Orig Lines 4094--4098**, creates one `tk.Tk()`, one dashboard, and
    enters `mainloop()`.

Sources:

-   [Main headless dashboard tests, Orig Lines
    1440--1539](https://github.com/ImaterialC/Riri-the-splitter/blob/ai-slices/tests/test_riri_gui.py#L1440-L1539)
-   [Main GUI entry point, Orig Lines
    4094--4098](https://github.com/ImaterialC/Riri-the-splitter/blob/ai-slices/src/riri_splitter/gui.py#L4094-L4098)

### What PR #95 adds

PR #95 introduces these test helpers:

  ------------------------------------------------------------------------------
  PR source                                     Orig Lines Behavior
  --------------------------- ---------------------------- ---------------------
  `_teardown_tk_root`                               59--64 Destroys a test's Tk
                                                           root

  `_try_tk_root`                                    67--80 Calls `tk.Tk()` on
                                                           every invocation

  `_pump_dashboard_startup`                         83--94 Manually pumps Tk
                                                           events until startup
                                                           is marked complete
  ------------------------------------------------------------------------------

Sources:

-   [PR root helpers and startup pump, Orig Lines
    59--94](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/tests/test_riri_gui.py#L59-L94)

The real-Tk test flow is significant:

1.  `DestructiveSafetyGuiTests.test_uninstall_sheet_mapped_modal_refresh_lock_and_transition`,
    **Orig Lines 897--941**, creates a real root with
    `_try_tk_root(mapped=True)` and exercises `UninstallPlanSheet`.
2.  The first real dashboard is then created by
    `RealTkPersistenceAndLayoutTests._launch_with_temp_appdata`, **Orig
    Lines 582--593**.
3.  That helper calls `_try_tk_root()`, constructs
    `RiriDashboard(root, ...)`, registers dashboard cleanup, and calls
    `_pump_dashboard_startup()`.
4.  The first dashboard test later calls `dash1._on_close()`.
5.  The next persistence case creates another root at **Orig Lines 638
    onward**.

Sources:

-   [PR real-Tk dashboard helper and tests, Orig Lines
    581--681](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/tests/test_riri_gui.py#L581-L681)
-   [PR mapped uninstall-sheet test, Orig Lines
    897--941](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/tests/test_riri_gui.py#L897-L941)
-   [PR dashboard teardown, Orig Lines
    4095--4197](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L4095-L4197)
-   [PR close path, Orig Lines
    6322--6354](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L6322-L6354)

This means PR #95 does not necessarily keep multiple Tk roots alive
simultaneously. It **destroys and recreates independent Tk roots in the
same process**. That lifecycle was not exercised by the inspected `main`
GUI tests.

## 3. PR dashboard startup changes

The PR's `RiriDashboard.__init__` is at **Orig Lines 2263--2448**.
Compared with the main constructor at **Orig Lines 1021--1137**, the PR
adds substantial application state and a staged, deferred dashboard
build, including:

-   CI workspace and operation state;
-   tracked `after` callbacks and cancellation;
-   `StatusToast`;
-   separate Local and CI workspace initialization;
-   new scrolling, wrapping-action-bar, and log-drawer components;
-   deferred startup completion and responsive geometry handling.

The relevant PR startup path is:

  Method                                  PR `gui.py` Orig Lines
  ------------------------------------- ------------------------
  `RiriDashboard.__init__`                            2263--2448
  `_build`                                            2543--2644
  `_build_local_basics`                               2706--2712
  `_build_local_settings_and_preview`                 2714--2730
  `_build_ci_and_finish_startup`                      2732--2753
  `_apply_responsive_window_geometry`                 2755--2788

Sources:

-   [PR
    constructor](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L2263-L2448)
-   [PR build and startup
    sequence](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L2543-L2788)

The dashboard no longer constructs its complete UI synchronously.
`_build()` creates the initial shell and schedules
`_build_local_basics()`. Further `after` callbacks build the remaining
workspaces, and `_build_ci_and_finish_startup()` applies responsive
geometry and relayouts both action bars.

Therefore, there are at least two broad candidate failure locations:

1.  creation/destruction of the next Aqua Tk root; or
2.  construction and deferred startup of `RiriDashboard` on that root.

The supplied logs do not identify which one is hanging.

## 4. Widget-level assessment

### 4.1 `WrappingButtonBar` --- highest-priority widget to isolate

**PR `gui.py`, Orig Lines 1497--1622.**

Its `_perform_relayout()`:

1.  measures action buttons;
2.  calculates rows;
3.  calls `pack_forget()` and `grid_forget()` on existing buttons;
4.  destroys old row frames;
5.  creates replacement row frames;
6.  places buttons using `child.pack(in_=row_frame, ...)`;
7.  may invoke a callback that schedules a geometry-floor update.

Relevant methods:

  Method                  Orig Lines
  --------------------- ------------
  `__init__`              1500--1511
  `_on_configure`         1522--1538
  `_perform_relayout`     1540--1610
  `_on_destroy`           1612--1622

Source:
<https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L1497-L1622>

**Assessment:** This is the strongest widget-level suspect because it
performs repeated geometry-manager changes and destroys/recreates child
frames during Configure/`after_idle` processing.

However, the implementation uses `grid()` for row frames inside the bar
and `pack()` for buttons inside each separate row frame. It is not, on
the inspected code, an obvious violation of Tk's rule against mixing
pack and grid for children of the same container. Do not label it a
confirmed pack/grid deadlock without a reproducer.

### 4.2 `ScrollableFrame` --- investigate event-loop and destruction interactions

**PR `gui.py`, Orig Lines 1318--1494.**

It adds:

-   Canvas and scrollbar creation;
-   dynamically named `bind_class()` wheel bindings;
-   recursive descendant traversal in `bind_wheel_scope()`;
-   `after_idle()` callbacks for scroll-region and canvas-width
    synchronization;
-   cancellation of pending callbacks and removal of class bindings
    during destruction.

Relevant methods:

  Method                     Orig Lines
  ------------------------ ------------
  `__init__`                 1323--1351
  `_attach_wheel_tag`        1353--1365
  `bind_wheel_scope`         1367--1380
  `_on_inner_configure`      1382--1393
  `_sync_scrollregion`       1395--1408
  `_on_canvas_configure`     1410--1424
  `_sync_canvas_width`       1426--1438
  `_on_destroy`              1478--1494

Source:
<https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L1318-L1494>

The code includes safeguards against redundant callbacks and cancels
pending work during destruction. Static inspection does not reveal an
unconditional callback loop. Nevertheless, Aqua Tk 8.6 testing should
specifically cover `bind_class`, `after_idle`, Canvas configuration, and
destruction.

### 4.3 `LogDrawer` --- lower priority

**PR `gui.py`, Orig Lines 1625--1723.**

It creates a header, toggle and save buttons, a `ScrolledText`, text
tags, and a collapsible body using `grid_remove()`.

Its record-appending path inserts and trims text, but the component does
not introduce its own recurring Configure/`after_idle` geometry loop.

Source:
<https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/src/riri_splitter/gui.py#L1625-L1723>

**Assessment:** Do not modify `LogDrawer` without evidence that
construction, text initialization, or destruction is the failing stage.

### 4.4 `_pump_dashboard_startup` --- unbounded individual event-loop call

**PR `tests/test_riri_gui.py`, Orig Lines 83--94.**

The helper has a bounded 80-iteration Python loop, but each
`root.update()` call can itself block. The iteration limit is therefore
not a hard timeout. The helper also performs `update_idletasks()` and
another `update()` after startup completion.

Source:
<https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/tests/test_riri_gui.py#L83-L94>

This makes the helper a plausible location where a native event-loop or
geometry-manager hang becomes visible. Use an external subprocess
timeout for diagnosis; a Python loop counter cannot bound a blocked Tcl
call.

## 5. Would one shared hidden `Tk()` plus per-test `Toplevel` work?

**Yes, it is compatible with the window-manager operations used by the
current dashboard, with explicit fixture and lifecycle qualifications.**

A `Toplevel` is a separate top-level window using the same Tcl
interpreter as its master. It inherits Tk window-manager operations.

  ---------------------------------------------------------------------------------
  Dashboard operation               Toplevel compatibility  Notes
  --------------------------------- ----------------------- -----------------------
  `iconphoto()`                     Supported               Inherited
                                                            window-manager
                                                            operation

  `title()`                         Supported               Per-window title

  `minsize()`                       Supported               Per-window minimum size

  `geometry()`                      Supported               Per-window geometry

  `protocol()`                      Supported               Per-window WM protocol
                                                            callback

  `destroy()`                       Supported               Destroys the Toplevel
                                                            and its descendants,
                                                            not the hidden master

  `winfo_children()`                Supported               Returns that Toplevel's
                                                            children

  `winfo_toplevel()`                Supported               Descendants resolve to
                                                            their containing
                                                            Toplevel

  `after()` / `after_cancel()`      Supported               Operate through the
                                                            shared Tcl
                                                            interpreter/event queue

  `root.tk.call("tk", "scaling")`   Supported, but          All Toplevels sharing
                                    interpreter-wide        the interpreter share
                                                            scaling
  ---------------------------------------------------------------------------------

The dashboard's current use of these operations is therefore compatible
with a Toplevel at runtime. Its annotation `root: tk.Tk` should be
widened to `tk.Tk | tk.Toplevel` if this is adopted as a supported
arrangement.

Important qualifications:

1.  The hidden root must be created once, withdrawn, and kept alive for
    the entire test module/process.
2.  Each test receives a new `tk.Toplevel(shared_root)`.
3.  Each dashboard must cancel its callbacks and destroy its own
    Toplevel during cleanup.
4.  The hidden root must be destroyed exactly once, after all test
    Toplevels have been cleaned up.
5.  The mapped uninstall-sheet test must also use a Toplevel; leaving
    that first test on a standalone `Tk()` would preserve the
    repeated-root lifecycle being investigated.
6.  `tk scaling` is interpreter-wide, not per-Toplevel. This is normally
    appropriate for windows on the same display, but it means the
    fixture does not test independent interpreter scaling.
7.  A Toplevel fixture does not prove that the production application
    can initialize a standalone `Tk()` root. Keep a separate
    production-root integration test in an isolated subprocess.

Python Tkinter references:
<https://docs.python.org/3/library/tkinter.html#the-window-manager>

### What the shared-root change would and would not test

  -----------------------------------------------------------------------
  Candidate cause                     Shared root + Toplevel
  ----------------------------------- -----------------------------------
  Repeated standalone `tk.Tk()`       Removes that repeated-interpreter
  initialization/destruction          condition

  `RiriDashboard` widget construction Still exercises it

  `ScrollableFrame` callbacks         Still exercises them

  `WrappingButtonBar` geometry        Still exercises it
  negotiation                         

  `LogDrawer` initialization          Still exercises it

  Root-specific behavior in           May mask it; retain a separate
  production                          standalone-root test
  -----------------------------------------------------------------------

Thus, the shared-root fixture is a reasonable targeted correction, not
proof that the dashboard or Aqua widget lifecycle is defect-free.

## 6. Smallest evidence-backed diagnostic and fix

### Step 1 --- Run a standalone root-lifecycle reproducer

Run in a separate process on macOS Python 3.10, 3.12, and 3.13, with an
external hard timeout:

``` python
root1 = tk.Tk()
root1.withdraw()
root1.update()
root1.destroy()

print("FIRST ROOT DESTROYED", flush=True)

root2 = tk.Tk()
print("SECOND ROOT CREATED", flush=True)

root2.withdraw()
root2.destroy()
```

Interpretation:

-   If it hangs before `SECOND ROOT CREATED`, the problem is
    reproducible without RiriDashboard or its new widgets.
-   If it passes, repeated root creation alone is not sufficient to
    reproduce the failure.

### Step 2 --- Run a standalone dashboard-startup reproducer

Use a separate subprocess with a hard timeout and flushed markers:

``` python
root = tk.Tk()
root.withdraw()
print("ROOT CREATED", flush=True)

dashboard = RiriDashboard(root)
print("DASHBOARD CONSTRUCTED", flush=True)

_pump_dashboard_startup(root, dashboard)
print("DASHBOARD STARTED", flush=True)

dashboard._destroy_window()
print("DASHBOARD DESTROYED", flush=True)
```

If construction succeeds but startup hangs, add markers around:

-   `ScrollableFrame` construction;
-   `WrappingButtonBar` construction;
-   `LogDrawer` construction;
-   `_build_local_basics`;
-   `_build_local_settings_and_preview`;
-   `_build_ci_and_finish_startup`;
-   `_apply_responsive_window_geometry`;
-   each `relayout()` call.

### Step 3 --- Adopt the shared-root fixture if the root lifecycle is implicated

Change `_try_tk_root()` centrally so it creates a per-test `Toplevel`
under one shared, withdrawn root. Ensure every real-Tk test uses it,
including the mapped uninstall-sheet test. Add one module-level cleanup
for the shared root.

Do not remove the real production-root test. Run it in a separate
process so it cannot poison or indefinitely block the main unittest
process.

### Diagnostic decision table

  -----------------------------------------------------------------------
  Result                              Action
  ----------------------------------- -----------------------------------
  Second standalone `Tk()` hangs      Use shared-root fixture for
                                      ordinary integration tests;
                                      preserve isolated production-root
                                      test

  Standalone roots pass, dashboard    Instrument constructor/widget
  constructor hangs                   creation

  Constructor succeeds, startup pump  Instrument deferred callbacks and
  hangs                               responsive geometry

  Only `WrappingButtonBar.relayout()` Correct its layout lifecycle with a
  hangs                               minimal reproducer

  Only `ScrollableFrame`              Correct its bindings/callback
  construction/destruction hangs      teardown

  Isolated experiments pass           Investigate interaction between
                                      tests and cleanup ordering
  -----------------------------------------------------------------------

## 7. Final verdict

  -----------------------------------------------------------------------
  Question                            Finding
  ----------------------------------- -----------------------------------
  Did main exercise multiple          **No**, not in the inspected GUI
  sequential real Tk roots and        test coverage; its dashboard test
  dashboards?                         is headless/fake-Tk.

  What changed in PR #95?             Real-Tk fixtures, repeated
                                      `tk.Tk()` creation/destruction, a
                                      deferred startup pump, and
                                      substantial new dashboard/widget
                                      construction.

  Is repeated Aqua root lifecycle a   **Yes, a strong hypothesis; not
  credible cause?                     proven statically.**

  Strongest widget-level suspect?     `WrappingButtonBar` geometry
                                      relayout; investigate only after
                                      separating root creation from
                                      dashboard startup.

  Is shared hidden Tk + per-test      **Yes** for the current
  Toplevel compatible?                window-manager calls; interpreter
                                      scaling remains shared.

  Smallest recommended action?        Add a shared-root fixture for
                                      real-GUI integration tests, plus
                                      isolated standalone-root and
                                      dashboard-startup subprocess
                                      diagnostics.

  Should production widgets be        **No.** The evidence does not yet
  changed now?                        justify speculative changes to
                                      `ScrollableFrame`,
                                      `WrappingButtonBar`, or
                                      `LogDrawer`.
  -----------------------------------------------------------------------

### Acceptance criteria

Do not mark the macOS issue fixed until:

-   macOS Python 3.10, 3.12, and 3.13 complete the native real-Tk tests
    without hangs;
-   the standalone production-root integration test completes under a
    hard timeout;
-   the real mapped modal/uninstall-sheet test still passes;
-   the dashboard startup and teardown tests pass;
-   Windows and macOS Python 3.15 regressions remain absent;
-   the full required CI matrix is green, with no Aqua/Tk skips
    introduced to hide the failure.

**Final recommendation:** Fix or isolate the test harness first; retain
native production-root coverage; modify production widget code only when
a targeted reproducer identifies the failing component. This is the
smallest evidence-led path that distinguishes an Aqua
interpreter-lifecycle problem from a genuine dashboard geometry or
widget teardown defect.

------------------------------------------------------------------------

*Report prepared from the published `ai-slices` and `pr95-ai-slices`
source mirrors. This was a read-only comparison; no code, Git state, PR
status, or CI configuration was changed.*
