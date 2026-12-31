# Riri-the-splitter --- PR #95 Focused Tk/GUI Review

**Audit date:** 2026-12-15\
**Mode:** Read-only, source-based code and Tk layout review\
**Repository:** `ImaterialC/Riri-the-splitter`\
**PR:** [#95 --- feat(gui): introduce Local Split and GitHub CI Mirror
workspaces](https://github.com/ImaterialC/Riri-the-splitter/pull/95)\
**Audited HEAD:** `31702161b53e4d5ee248d63892e54f7d02ee292c`\
**Base:** `main` at `831c3d87683a829404791e4dfbf9c84654531ae9`\
**Mirror:** [`pr95-ai-slices`
map](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/00_MAP.md)

> This review inspected the canonical `gui.py` and `test_riri_gui.py` at
> the exact HEAD above. The mirror map reports the same
> `Source Base HEAD`, `Dirty: false`. No repository files, Git state, or
> PR metadata were changed. I did not execute the GUI on Windows or
> reproduce the screenshots; conclusions about the two reported visual
> failures are based on source plus the documented Tk geometry/stacking
> rules.

## Executive verdict

  --------------------------------------------------------------------------
  Item                  Verdict                                     Priority
  --------------------- ----------------------- ----------------------------
  `WrappingButtonBar`   **Diagnosis                 **P0 / release blocker**
  blank controls        confirmed.** The        
                        `pack(in_=row_frame)`   
                        use is legal, but the   
                        newly created row frame 
                        is above the older      
                        button widgets in Tk    
                        stacking order and      
                        therefore obscures      
                        them.                   

  `InlineNotice`        **Diagnosis                                   **P1**
  right-edge clipping   confirmed.** The helper 
                        subtracts a fixed 190   
                        pixels from the notice  
                        width, although the     
                        label shares a grid row 
                        with a variable-width   
                        action frame. The       
                        two-button action case  
                        can consume more than   
                        that reserve.           

  Proposed              Sound if it asserts                 Test improvement
  `winfo_children()`    *relative stacking      
  test                  order*                  
                        (lowest-to-highest),    
                        but it should be paired 
                        with a real             
                        hit-test/visibility     
                        assertion.              

  Proposed `wraplength` Sound if it compares                Test improvement
  test                  the effective wrap      
                        distance with the       
                        label's actual text     
                        area after layout and   
                        after action-width      
                        changes. A fixed        
                        expected pixel value    
                        would be brittle.       
  --------------------------------------------------------------------------

The Tk manual explicitly documents this exact failure mode: when
`pack -in` uses a container other than the content's parent, the content
must be higher in stacking order than the container or the container
obscures it. It also documents raising the content as the remedy. This
applies to both Tk 8.6 and Tk 9.0. See [Tk 8.6
`pack`](https://manpages.debian.org/unstable/tk8.6-doc/pack.3tk.en.html),
[Tk 9.0 `pack`](https://www.tcl-lang.org/man/tcl9.0.4/TkCmd/pack.html),
and [Tk 9.0
`raise`](https://www.tcl-lang.org/man/tcl9.0/TkCmd/raise.html).

**Recommended immediate repair:** retain the existing independent-row
design for the smallest change, but create all row frames first, pack
the controls into them second, and raise *all* controls only after every
new row frame exists. Do not raise each row's controls inside the same
loop that continues creating later row frames. For a longer-term layout
refactor, a single actual parent with direct `place()` positioning
avoids `-in` and stacking-order management entirely.

------------------------------------------------------------------------

## F-01 --- `WrappingButtonBar` row frames obscure their controls

**Priority: P0 / release blocker**\
**Status: Confirmed from source and Tk's documented geometry rules.**

### Evidence

-   [`WrappingButtonBar`, `gui.py`
    L1497--L1622](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L1497-L1622)
-   [`_build_profiles`, `gui.py`
    L2800--L2825](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L2800-L2825)
-   [`_build_local_actions` / `_build_ci_actions`, `gui.py`
    L2646--L2695](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L2646-L2695)
-   [`_build_ci_workspace`, `gui.py`
    L3050--L3289](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L3050-L3289)

The bar's buttons and composite controls are constructed with `bar` as
their actual Tk parent. `_perform_relayout()` then:

1.  calls `child.pack_forget()` / `child.grid_forget()`;
2.  destroys the previous row frames;
3.  creates new `ttk.Frame(self)` row frames;
4.  grids those frames into `self`;
5.  packs the older controls with `child.pack(in_=row_frame, ...)`.

The `-in` container is a descendant of the content widget's parent, so
this is a permitted Tk arrangement. The issue is stacking, not a
`pack`/`grid` manager conflict: the new row frames are created *after*
the controls and are therefore above them. Tk's pack manual says the
content must be higher than a non-parent container; otherwise the
container obscures the content. The row frames' themed backgrounds
consequently appear as blank gray rectangles.

This explains why the problem appears across all `WrappingButtonBar`
instances: profile presets, the CI settings top row, CI utility
controls, secret controls, and the two workspace action bars all use
this class. The `try/except tk.TclError: pass` around `pack(in_=...)`
does not catch the problem because Tk can successfully manage the
widgets while drawing them behind their containers.

### Minimal repair --- keep independent row frames

The safe ordering is:

``` python
new_frames = []
for row_idx, row_widgets in enumerate(rows):
    row_frame = ttk.Frame(self)
    row_frame.grid(row=row_idx, column=0, sticky="ew", pady=(0, 3))
    new_frames.append(row_frame)

for row_frame, row_widgets in zip(new_frames, rows):
    for child in row_widgets:
        child.pack(in_=row_frame, side="left", padx=(0, pad))

# All containers now exist. Put every content window above every row frame.
for child in live:
    child.tkraise()
```

Adapt the code to the class's existing cleanup and exception handling.
The important invariant is **raise after all row frames have been
created**. Raising each control immediately after packing it in the
row-creation loop is insufficient: a later row frame would be created
above controls from earlier rows and cover them again.

`tkraise()`/`lift()` is the documented Tk operation for this exact
arrangement. Since the controls and row frames are siblings under `bar`,
raising a control above its siblings is valid. On every relayout, repeat
the ordering after the new frames are created.

### Cleaner alternative --- eliminate `-in`

A cleaner structural option is to remove row frames and position all
controls directly inside one actual geometry parent:

-   Keep all controls as direct children of `WrappingButtonBar`.
-   Compute each row's `x`, `y`, and maximum row height from
    `winfo_reqwidth()` / `winfo_reqheight()`.
-   Use `child.place(x=..., y=..., anchor="nw")` directly on the bar.
-   Set the bar's requested `height` explicitly to the sum of row
    heights and row gaps, because `place` does not make the parent
    request the placed children's combined height.

A single content frame can also be used as the actual parent, but then
the control-construction call sites must create their widgets under that
frame. Tk widgets cannot be reparented after creation, so merely adding
a content frame while continuing to construct controls with `parent=bar`
does not solve the issue.

Direct `grid()` placement of every control in the bar is not a good
substitute: grid column widths are shared across rows, which can
reintroduce the cross-row width coupling that the independent row frames
were introduced to avoid.

**Recommendation:** use the minimal raise-after-all-frames repair for
this coding pass. Consider direct `place()` only if the team wants to
refactor the bar and is prepared to explicitly manage its requested
height.

------------------------------------------------------------------------

## F-02 --- `InlineNotice` computes wrapping from the wrong width

**Priority: P1**\
**Status: Confirmed from source.**

### Evidence

-   [`_bind_coalesced_wraplength`, `gui.py`
    L1036--L1109](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L1036-L1109)
-   [`InlineNotice`, `gui.py`
    L1187--L1259](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L1187-L1259)
-   [`_maybe_show_legacy_repo_notice`, `gui.py`
    L3473--L3489](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L3473-L3489)

`InlineNotice` lays out `_label` in grid column 0 and `_actions` in grid
column 1 of `_container`. The action frame is in the same row as the
text and can contain both `Open GitHub CI Mirror` and `Dismiss`.
`_container` also has horizontal padding, and the grid cell for
`_actions` has a left pad.

However, the wrap helper is bound to `self` (the outer notice) and
calculates:

``` python
max(220, notice_width - 190)
```

That is not the width available to `_label`. The actual label width is
approximately:

``` text
notice width
- outer/container horizontal padding
- action-frame requested width
- grid gap before the action frame
- container border/insets
```

The action-frame requested width is variable. The two-button case can
exceed the fixed 190-pixel reserve, so the computed `wraplength` can be
wider than the label's actual text area. This is exactly the condition
that lets text draw underneath or clip against the action buttons.

There is a second, independent trigger gap: changing `action_text`
changes the action button's requested width and therefore the label's
allocated width, but the helper listens to `<Configure>` on the outer
notice. If the notice itself stays the same width, it may receive no
Configure event even though the label became narrower.

At 125%/150% Windows scaling, the action button text metrics can grow
while `pad=190` remains a fixed numeric reserve. That makes a guessed
reserve less reliable, not more reliable.

### Recommended repair

Bind the calculation to the **label's own width**, not the outer
notice's width. The label receives `<Configure>` when grid reallocates
its column after the action frame changes size or the notice is resized.
Compute the wrap distance from the label's current text area, accounting
for its `padx`, border, and highlight inset, with a small safety margin.

For this `tk.Label`, the calculation can use `label.winfo_width()` and
`label.winfo_pixels(label.cget("padx"))` (plus the applicable
border/highlight insets). Clamp the result so it can never exceed the
available text area. Do not use `max(min_wrap, available_width)` when
`min_wrap` can be larger than the actual label width; on a narrow window
that recreates the same clipping condition.

A dedicated label-width helper is clearer than passing the outer notice
to the generic helper. If retaining the generic helper, bind it to
`_label` and use a minimal inset, with a lower bound that is clamped to
the actual available width.

Also remove or reconsider the helper's width-change deadband (discussed
in F-04): a small width shrink must not leave an old wraplength that is
now too large.

------------------------------------------------------------------------

## F-03 --- Dynamic control text can invalidate a button bar without relayout

**Priority: P2**\
**Status: Confirmed missing invalidation path; visual impact depends on
the resulting text width.**

### Evidence

-   [`_update_profile_buttons`, `gui.py`
    L3524--L3531](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L3524-L3531)
-   [`_refresh_ci_capabilities`, `gui.py`
    L5124--L5175](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L5124-L5175)
-   [`WrappingButtonBar._on_configure`, `gui.py`
    L1522--L1538](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L1522-L1538)

`WrappingButtonBar` schedules a relayout when the bar itself receives a
width Configure event. It does not subscribe to child requested-size
changes. There are live controls whose text changes after initial
layout:

-   Profile buttons change text to the saved profile name (truncated to
    ten characters) and change between normal/bold styles.
-   The CI primary action changes among labels such as Install, Update,
    and Migrate.
-   The CI secondary trigger changes between Pause and Resume labels.

Those changes can alter `winfo_reqwidth()` without changing the bar's
width. No explicit `profile_preset_bar.relayout()` or
`ci_actions_bar.relayout()` follows those text updates. The current row
assignment can therefore remain based on stale requested widths.

**Recommendation:** explicitly invalidate the owning bar after changing
text/style in `_update_profile_buttons()` and
`_refresh_ci_capabilities()`, using a non-forced/coalesced relayout path
where possible. Alternatively, bind child Configure events and schedule
a relayout only when a child's requested width/height changes; guard
against loops caused by Configure events that are merely consequences of
placement.

Add a real-Tk test that changes a profile/button label from short to
long while the bar width remains fixed, then verifies row assignment and
bounds without manually resizing the parent.

------------------------------------------------------------------------

## F-04 --- Configure deadbands can leave stale wrapping/layout after small resizes

**Priority: P2**\
**Status: Confirmed from source; edge-case impact depends on proximity
to a wrap boundary.**

### `WrappingButtonBar`

`_on_configure()` ignores width changes smaller than 6 pixels:

``` python
if self._last_width and abs(avail - self._last_width) < 6:
    return
```

A 1--5 pixel shrink can be enough to make the last button in a row no
longer fit. Because the callback returns before recalculating row
membership, the row can overflow until a larger resize occurs. The
algorithm already coalesces events with `after_idle`, and
`_perform_relayout()` already compares row membership, so the 6-pixel
deadband is not needed for correctness. Prefer scheduling the coalesced
check for every meaningful width change.

`_perform_relayout()` also substitutes `740` whenever
`winfo_width() <= 40`. That is useful as a provisional pre-map fallback,
but it is wrong if the bar is genuinely mapped at a width of 40 pixels
or less: it will lay out as though it had 740 pixels. Prefer
distinguishing an unmapped/initial widget from a mapped narrow widget;
do not silently replace a real width with 740.

### `_bind_coalesced_wraplength`

The same 6-pixel deadband appears in its Configure handler. A 1--5 pixel
shrink can leave `wraplength` slightly wider than the label's available
text area. The helper also skips updates when `width <= min_width`, and
uses `max(min_wrap, width - pad)`. If a container shrinks below the
threshold or below `min_wrap + pad`, an old or oversized wraplength can
remain.

**Recommendation:** coalesce events, but compare the newly computed
target to the last applied target rather than skipping based on a
6-pixel width difference. Always clamp the target to the actual
available label text width. A tiny width should result in a tiny
wraplength, not an over-wide one.

------------------------------------------------------------------------

## F-05 --- Other `wraplength` and Configure-layout risks

**Priority: P2--P3**\
**Status: Source-identified; not all have been reproduced visually.**

### A. CI status labels use a fixed-width estimate

[`_build_ci_workspace`, `gui.py`
L3085--L3115](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L3085-L3115)

The status card computes one shared wraplength for all value labels
using:

``` python
max(140, (status_box_width - 220) // 2)
```

The `220` is a hard-coded estimate for the two fixed label columns and
their padding. It is not derived from the actual width of columns 0 and
2. If those columns consume more than 220 pixels (for example, because
font metrics or theme measurements differ), the computed wraplength can
exceed the actual value-column width. The 140-pixel floor can also
exceed the available width in a sufficiently narrow window.

Use each value label's own Configure width, or derive the actual grid
cell widths after geometry settles. Do not apply one approximate width
to every label.

`_wrap_ci_status_labels()` at L3291--L3296 appears to be dead code: it
is defined but no call/binding was found in `gui.py`. It should either
be removed or be made the single authoritative status-label sizing path;
keeping two competing approaches invites drift.

### B. Uninstall sheet has fixed 640-pixel wrapping in a resizable Toplevel

[`UninstallPlanSheet`, `gui.py`
L2046--L2160](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L2046-L2160)

The warning, mirror-status label, and target-path label use
`wraplength=640`. The Toplevel is not made non-resizable and no minimum
width is set. Its initial width is at least 660, but users can resize it
narrower. The warning label also has its own horizontal `padx=8`, plus
the outer frame padding and border, so a 640-pixel wrap target is
already close to or slightly wider than its actual text area at the
initial width.

Bind these labels to their own allocated widths, or enforce a minimum
window width that preserves their text area. The mirror-status label is
dynamic, so it should not rely on a one-time initial width.

### C. Clean sheet header has no wrapping

[`CleanPlanSheet`, `gui.py`
L1898--L1948](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py#L1898-L1948)

The header includes the full target root path but has no `wraplength`.
The sheet caps its initial width to the available screen width. A
sufficiently long path can therefore keep a large requested width or be
clipped when the screen cap is reached. Give the header a dynamic
wraplength (or shorten the displayed path while retaining the full path
in the body).

### D. Resizable dialogs contain static wraplength labels

These are lower-priority but share the same general risk if the user
resizes the dialog narrower than its initial requested width:

-   `ExtensionsDialog`: `wraplength=520`, L1726--L1763.
-   Selectable-copy dialog: `wraplength=560`, L5199--L5226.
-   Legacy-clean chooser: `wraplength=460`, L5839--L5872.

Either make those dialogs non-resizable with a suitable minimum size, or
bind the label to its actual width. The existing-output confirmation
window is explicitly non-resizable and is less exposed to this
particular issue.

### E. ToolTip width is fixed and its Toplevel is not screen-clamped

`ToolTip.show()` uses `wraplength=440` and positions the Toplevel at a
fixed offset from the widget (L981--L1033). The label will wrap at its
configured width, but the tooltip window can extend past the right or
bottom edge of the screen. This is not the reported InlineNotice
clipping bug; it is a separate low-priority placement concern.

### F. Geometry-floor callback only fires when row count changes

`WrappingButtonBar` invokes `on_layout_change` only when `len(rows)`
changes. If the number of rows stays the same but a row's requested
height changes (for example, after a font/style/DPI change), the parent
geometry floor may not be recalculated. This is mainly relevant to
runtime scaling/theme changes; the current bootstrap applies its initial
scale before dashboard construction, so it is not the primary cause of
the reported startup regressions.

------------------------------------------------------------------------

## F-06 --- Other `in_`, Z-order, and Configure scan results

The full `gui.py` at the audited HEAD contains **one** `in_=`
geometry-manager use: `child.pack(in_=row_frame, ...)` at L1603. I found
no other `pack(in_=...)`, `grid(in_=...)`, `place(in_=...)`,
`tkraise()`, `lift()`, or `lower()` calls in this file.

The other `<Configure>` handlers are:

-   `_bind_coalesced_wraplength()` on a supplied container;
-   `ScrollableFrame.inner` and `ScrollableFrame.canvas`;
-   `WrappingButtonBar` itself.

`ScrollableFrame`'s Configure flow is structurally reasonable: it
coalesces inner-frame scrollregion updates and canvas-width
synchronization with `after_idle`, compares the last scrollregion/width,
and cancels pending callbacks on destroy. I did not find a comparable
stacking-order defect there.

------------------------------------------------------------------------

## Regression-test review

### Existing test coverage is not sufficient for the P0

[`test_wrapping_button_bar_independent_rows_and_scoped_wheel_bindings`,
`test_riri_gui.py`
L1340--L1372](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/tests/test_riri_gui.py#L1340-L1372)

The existing test verifies that at least two row frames exist and that
button geometry stays within a nominal width. It does **not** check
stacking order, whether the button is the topmost window at its screen
coordinates, or whether the user can actually see/interact with it.

It also calls `_perform_relayout(force=True)` directly. That bypasses
the normal `<Configure>` → `after_idle` path. The broader layout sanity
test at L739--L778 also calls `relayout()` explicitly before checking
bounds, so neither test proves the real Configure-triggered path works
after a resize.

### Recommended `WrappingButtonBar` assertions

If the fix retains row frames and uses `tkraise()`:

1.  Create a mapped root (`_try_tk_root(..., mapped=True)` is
    appropriate).
2.  Add enough controls to force at least two rows.
3.  Let the real event loop process the initial Configure and
    `after_idle` callback; do not call `_perform_relayout(force=True)`
    as the only layout trigger.
4.  Assert the row frames are below the controls in
    `bar.winfo_children()`.

Python documents `winfo_children()` as returning children in stacking
order **from lowest to highest**. Thus, for the current
sibling-container design, a useful relative assertion is:

``` python
stack = bar.winfo_children()
frame_positions = [stack.index(frame) for frame in bar._row_frames]
item_positions = [stack.index(item) for item in bar._items if item.winfo_exists()]
self.assertLess(max(frame_positions), min(item_positions))
```

This should be a relative-order assertion, not an exact comparison
against the whole child list. It is valid only if all controls and row
frames remain direct children of the bar. If the implementation switches
to direct `place()` with no row frames, use a hit-test instead.

5.  Supplement the order assertion with a hit-test at the center of each
    real button:

``` python
x = button.winfo_rootx() + button.winfo_width() // 2
y = button.winfo_rooty() + button.winfo_height() // 2
self.assertIs(root.winfo_containing(x, y), button)
```

`winfo_ismapped()` alone is insufficient: a widget can be mapped and
still be obscured by a sibling. `winfo_containing()` checks which Tk
window is actually on top at the chosen screen point. Use a point well
inside the button, not on its border.

6.  Repeat both checks after changing the root geometry enough to cause
    a different row assignment. Let the real Configure/idle processing
    finish before asserting.
7.  Add a small 1--5 pixel shrink case near a row-fit boundary to catch
    the current 6-pixel deadband.
8.  Change a button's text to a longer label while keeping the bar width
    fixed; verify the bar reflows or explicitly call the documented
    invalidation path.

### Recommended `InlineNotice` assertions

Add a real-Tk test that:

1.  Creates a mapped root with a constrained width and grids an
    `InlineNotice` with `sticky="ew"`.
2.  Calls `set()` with a long message,
    `action_text="Open GitHub CI Mirror"`, and a non-`None` callback,
    using `dismissible=True` so both action buttons are present.
3.  Processes geometry and idle callbacks.
4.  Asserts the label's right edge is before the actions frame's left
    edge.
5.  Converts `label.cget("wraplength")` to pixels with
    `label.winfo_pixels(...)` and asserts it does not exceed the label's
    actual text area. For the `tk.Label`, account for `padx`,
    `borderwidth`, and `highlightthickness`:

``` python
def px(widget, option):
    return widget.winfo_pixels(widget.cget(option))

text_area = (
    label.winfo_width()
    - 2 * px(label, "padx")
    - 2 * px(label, "borderwidth")
    - 2 * px(label, "highlightthickness")
)
wrap_px = label.winfo_pixels(label.cget("wraplength"))
self.assertLessEqual(wrap_px, max(1, text_area))
```

6.  Calls `set()` again with a longer action label while leaving the
    outer notice width unchanged. After idle processing, assert the
    wraplength tracks the label's new width. This catches the current
    missed-Configure case.
7.  Repeat after shrinking the parent. Do not accept a stale wraplength
    just because the label is narrower than the helper's current
    `min_width`.

The assertion should be a **bound against actual widget geometry**, not
`wraplength == 400` or another hard-coded pixel value. `wraplength` is a
screen-distance option; Tk 8.6 and Tk 9.0 document it in
screen-distance/pixel terms. `winfo_pixels()` is the appropriate
conversion helper when comparing the option with `winfo_width()`.

------------------------------------------------------------------------

## Tk 8.6 / Tk 9.0 and Windows DPI assessment

### Stacking-order assertions

-   The `pack -in` restriction and the requirement to stack content
    above a non-parent container are documented in both Tk 8.6 and Tk
    9.0 manuals.
-   `winfo_children()` stacking order is documented by Python's Tkinter
    API as lowest-to-highest. The ordering is not a DPI-dependent
    measurement.
-   Tk 9.0's `raise` documentation includes the exact sibling-frame
    pattern: create a button, create a later frame, pack the button into
    that frame, then raise the button.
-   Therefore, a relative `winfo_children()` assertion is appropriate
    across Tk 8.6/9.0. Pairing it with `winfo_containing()` makes the
    test more user-visible and less dependent on implementation details.

### `wraplength` assertions

-   Do not compare a fixed wraplength with a fixed expected number of
    pixels.
-   Compare the effective wraplength, converted through
    `winfo_pixels()`, against the current label text area measured in Tk
    pixels.
-   Include the label's own padding/border insets. `winfo_width()` is
    the widget width, not necessarily the width available for glyphs.
-   Run the assertion after `update_idletasks()` / `update()` has
    processed geometry and the scheduled idle callback.
-   Test both action-width changes and parent-width changes. The action
    frame can narrow the label without changing the outer notice width.

### 100% / 125% / 150% Windows scaling

The bootstrap explicitly opts into Windows per-monitor-v2 DPI awareness
before creating the Tk root, then reads effective DPI and adjusts Tk
scaling. The dashboard scales its initial/minimum geometry using the
resulting scale. The real-Tk tests that call `tk.Tk()` directly do
**not** exercise the bootstrap's DPI-awareness setup.

The current GitHub Actions matrix covers Ubuntu and Windows across
Python 3.10, 3.12, 3.13, and 3.15, but it does not vary Windows display
scaling. The test helper also skips when Tk cannot create a root, so a
green headless Linux job is not evidence that its real-Tk assertions
ran. The Windows job is the important real-Tk CI gate; inspect its
verbose test output for skips.

For the manual QA pass:

-   Launch a fresh process at each Windows scale (100%, 125%, 150%); do
    not assume changing the display scale after launch re-exercises
    startup DPI setup.
-   Record `root.tk.call("info", "patchlevel")`,
    `root.tk.call("tk", "scaling")`, `root.winfo_fpixels("1i")`, and the
    actual window/widget widths for each run.
-   Verify both workspaces, profile preset buttons, CI settings row, CI
    utility row, secret controls, and bottom action bars.
-   Trigger the two-button `InlineNotice`, resize the window narrower
    and wider, and verify the text never crosses the action frame.
-   Capture a screenshot at each scale and note the Python/Tcl-Tk
    versions alongside it.

The stacking-order fix should behave the same at all three scales. The
current fixed `pad=190` and the status-card fixed `220` estimate are the
DPI-sensitive parts: their relationship to actual font/button/column
metrics can change as the display scale changes.

I found no explicit Riri-side runtime monitor-change handler in this GUI
code. The safe QA claim is therefore about fresh launches at each target
scale; monitor migration during an already-running session should be
tested separately if it is a supported scenario.

------------------------------------------------------------------------

## Suggested repair order

1.  **P0:** Fix `WrappingButtonBar` stacking. Prefer
    raise-after-all-frames as the minimal patch; keep the direct-hit
    visibility test.
2.  **P1:** Rework `InlineNotice` wrapping around `_label`'s actual
    width. Add the two-button and dynamic-action-width tests.
3.  **P2:** Remove the 6-pixel Configure deadbands where they can leave
    overflow; clamp wraplength to actual text width.
4.  **P2:** Add relayout invalidation after dynamic profile/CI button
    text changes.
5.  **P2:** Replace the CI status card's `220`/`140` approximation with
    per-label width calculations; make UninstallPlanSheet labels
    resize-aware.
6.  **P3:** Address the other resizable-dialog static wraplengths,
    CleanPlanSheet's long header, the `<=40 -> 740` fallback, and
    geometry-floor updates when row heights change.

## Final assessment

The two reported regressions have credible, source-level root causes.
The P0 diagnosis is not merely plausible: it matches the explicit Tk
packer stacking rule and the creation order in `_perform_relayout()`.
The P1 diagnosis is also supported: `InlineNotice` reserves a fixed
amount from the outer frame even though its action controls occupy a
variable-width sibling grid column, and it listens to the wrong widget's
Configure event.

The proposed regression tests are directionally correct, but should
verify real visibility/hit-testing and compare `wraplength` with the
label's actual text area. Add coverage for small width changes and
dynamic button/action text so the immediate fixes do not leave adjacent
layout regressions behind.

------------------------------------------------------------------------

## Sources

### Repository source at the audited HEAD

-   [PR #95](https://github.com/ImaterialC/Riri-the-splitter/pull/95)
-   [PR #95 AI Code Slices
    Map](https://github.com/ImaterialC/Riri-the-splitter/blob/pr95-ai-slices/ai-code-slices/00_MAP.md)
-   [`src/riri_splitter/gui.py` at
    `31702161`](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/gui.py)
-   [`tests/test_riri_gui.py` at
    `31702161`](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/tests/test_riri_gui.py)
-   [`src/riri_splitter/bootstrap.py` at
    `31702161`](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/src/riri_splitter/bootstrap.py)
-   [`.github/workflows/tests.yml` at
    `31702161`](https://github.com/ImaterialC/Riri-the-splitter/blob/31702161b53e4d5ee248d63892e54f7d02ee292c/.github/workflows/tests.yml)

### Tk / Python documentation

-   [Tk 8.6 `pack` manual --- container restrictions and packing
    order](https://manpages.debian.org/unstable/tk8.6-doc/pack.3tk.en.html)
-   [Tk 9.0 `pack` manual --- container restrictions and packing
    order](https://www.tcl-lang.org/man/tcl9.0.4/TkCmd/pack.html)
-   [Tk 9.0 `raise` manual --- stacking order and sibling-frame
    example](https://www.tcl-lang.org/man/tcl9.0/TkCmd/raise.html)
-   [Tk 8.6 `label` manual ---
    `-wraplength`](https://www.tcl-lang.org/man/tcl8.6.13/TkCmd/label.htm)
-   [Tk 9.0 `label` manual ---
    `-wraplength`](https://www.tcl-lang.org/man/tcl9.0.4/TkCmd/label.html)
-   [Python Tkinter documentation --- `winfo_children`,
    `winfo_containing`,
    `winfo_pixels`](https://docs.python.org/3/library/tkinter.html)
