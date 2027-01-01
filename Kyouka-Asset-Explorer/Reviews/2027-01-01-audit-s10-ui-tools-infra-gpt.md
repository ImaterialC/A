# Kyouka Asset Explorer v1.1.6 — S10 UI Tools, Metadata, Settings & Shared UI Infrastructure Audit

**Audit date:** 2027-01-01  
**Audited revision:** \`81fcce33c4fa2f508e6f746d76a61c97ddfa2016\` (\`main\` at the requested audit point)  
**Repository:** \`ImaterialC/Kyouka-Asset-Explorer\`  
**Scope:** 17 requested files under \`src/ui/\`  
**Auditor stance:** Independent adversarial review; findings are limited to defects or risks supported by the pinned implementation and reproducible checks.

## 1. Executive summary

The S10 UI layer is generally more disciplined than a typical Tkinter application of this size. The recent Atlas and bundle-renamer work has explicit request snapshots, preview invalidation, cancellation paths, timer generations, and disposal guards. The Metadata footer's DB gating correctly leaves indexed-Unity-text export available when the Master DB is unavailable. The Quick Guide's built-in preset labels still match the current preset registry. No Critical or High issue was established.

Four actionable issues remain:

| ID | Severity | Finding | Evidence tag |
|---|---|---|---|
| S10-01 | Medium | Shared scroll-controller and Quick Guide class bindings leave Tkinter callback commands registered after cleanup. | [SANDBOX-PROVEN] |
| S10-02 | Low | A Glossary tooltip provider closes over the widget bundle containing its own WeakKeyDictionary key, defeating weak-key collection. | [SANDBOX-PROVEN] |
| S10-03 | Low | Restoring Master DB availability does not clear the unavailable count/detail text. | [SANDBOX-PROVEN] |
| S10-04 | Low | An unrelated app-wide busy interval disables the bundle-renamer dialog but preserves a preview that may become stale. | [STATIC-VERIFIED] |

There is also a Windows/Tk DPI verification gap for several fixed-size dialogs, but no clipping defect is asserted without a real display test.

**Overall assessment:** No release-blocking S10 issue found. Fix S10-01 first; it is a real, cumulative Tcl/Python callback-retention defect shared by Settings scrolling and repeated Quick Guide openings. The remaining issues are narrow UX/state hygiene improvements.

## 2. Scope and verification method

### 2.1 Pinned source

The 17 requested files were fetched directly from the pinned GitHub revision, not inferred from prior documentation. The current branch has subsequently advanced by three commits. A comparison of the pinned SHA against current \`main\` showed that none of those three commits changes any of the 17 S10 files. The report is therefore based on the requested immutable source point and was committed onto the then-current \`main\`.

### 2.2 G-09 / import-isolation review

**Result: static pass; runtime import not executed.**

A direct-import scan of all 17 scoped modules found no module-level imports of \`UnityPy\`, \`PIL\`, \`pystray\`, \`src.gui\`, \`src.config\`, or \`src.dataminer\`. I also inspected the eager import closure exposed by \`src/ui/__init__.py\`, including the Explorer, download-right-panel, progress telemetry, completion dialog, tray controller, intent resolver, alias catalog, and supporting pure modules. The inspected dependency closure did not introduce those dependencies at module import time.

Two optional-dependency imports are deliberately deferred inside callable paths rather than executed during package import: Pillow in \`src/ui/completion_dialog.py:503\`, and Pillow/pystray in \`src/ui/tray_controller.py:117,152\`. This is consistent with the intended isolation boundary.

The Python sandbox does **not** contain this repository checkout. Consequently, I could not execute \`import src.ui\` against the audited package in the sandbox. The result is a source-level pass, not a runtime proof. The presence of no UnityPy installation in the sandbox is therefore not itself a failing test; it is a reason the actual import smoke test could not be run.

### 2.3 Zero-JP hygiene

**Result: pass.**

A Unicode scan of every scoped file found zero Hiragana, Katakana, or CJK Unified Ideographs code points. This is a scan of the 17 requested source files at the pinned revision; it is not a claim about user data, external assets, or the entire repository.

### 2.4 Sandbox checks completed

Source-derived copies of the pure helper implementations were exercised in small Python harnesses. The checks covered:

- Bundle-renamer dialog geometry bounds and the small-screen fallback.
- Manifest inspection search, pagination, page clamping, and maximum page size.
- Glossary alias section filtering and all-sections deduplication of user event rows.
- Metadata category-dependent control visibility.
- Metadata availability transitions, including the DB-dependent export menu indices.
- Tkinter's standard class-binding unbind behavior and a WeakKeyDictionary value-to-key retention cycle.

These were **helper-level harnesses**, not imports or end-to-end tests of the missing project checkout. Windows-native Tk, actual widget event delivery, and per-monitor DPI behavior remain unverified.

## 3. Findings

### S10-01 — Scroll class callbacks are unbound but their Python Tcl commands are retained

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN]**

**Affected locations**

- \`src/ui/scroll_helper.py:151–190\` — six class-level wheel callbacks are registered.
- \`src/ui/scroll_helper.py:269–298\` — cleanup calls \`unbind_class\` and removes bindtags, but does not delete the callback command tokens.
- \`src/ui/settings_tab.py:564–567,605–616\` — Settings attaches the shared controller to a normal canvas and calls cleanup on disposal.
- \`src/ui/quick_guide_dialog.py:196–231\` — each Quick Guide window registers three class callbacks and later calls \`unbind_class\` without deleting their command tokens.
- Contrast: \`src/ui/atlas_tab.py:85–103\` — Atlas' \`_AtlasCanvas\` explicitly stores returned callback tokens and deletes them during \`unbind_class\`.

**Mechanism**

Tkinter's \`Misc.bind_class\` registers Python callbacks as Tcl commands on the interpreter's root. Calling \`Misc.unbind_class\` without a specific function ID clears the Tcl binding script; it does not remove the registered Python command. The shared controller discards the return tokens for its six lambdas, then calls \`unbind_class\` for each sequence during cleanup. The bindtag is detached correctly, but the Python callback command can remain registered and keep its closure/controller graph alive.

The Settings canvas is an ordinary Tk canvas, so it does not have Atlas' token-aware override. The Quick Guide independently repeats the same lifecycle pattern with three class bindings per window. Reopening and closing F1 can therefore accumulate orphaned callback commands in the long-lived application interpreter.

**Reproduction evidence**

The sandbox inspected Python 3.13's actual \`tkinter.Misc.unbind_class\` and \`_unbind\` implementations. A fake interpreter harness confirmed that \`unbind_class\` clears the binding script without calling \`deletecommand\`, while the token-specific unbind path deletes the registered command. This reproduces the lifecycle behavior that the source relies on; it does not require a Tk display.

**Impact**

This is not an input-routing failure after the tag has been detached. The issue is retained interpreter callback commands and their Python closures. It is bounded for a single Settings controller but cumulative for repeatedly opened Quick Guide windows. It also makes cleanup less complete than the API's docstring implies.

**Recommendation**

Give the shared controller ownership of every token returned by \`bind_class\`. On cleanup, clear each sequence and explicitly delete each registered command using the root widget's \`deletecommand(token)\`, guarding against Tcl errors and avoiding double deletion. Reuse the same lifecycle-safe registration helper in the Quick Guide instead of maintaining a second ad hoc class-bind implementation. Preserve the Atlas implementation's token-aware behavior, or move that behavior into the shared abstraction so individual canvases do not need private overrides.

### S10-02 — Glossary tooltip provider defeats WeakKeyDictionary collection

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN]**

**Affected locations**

- \`src/gui.py:837–855\` — explicit tooltip providers are stored as values in a \`weakref.WeakKeyDictionary\`.
- \`src/ui/glossary_aliases_panel.py:262–280\` — \`GlossaryAliasesPanelWidgets\` retains its \`status_label\` widget.
- \`src/ui/glossary_aliases_panel.py:567–572\` — the status-label tooltip provider closes over \`widgets\`.

**Mechanism**

A weak-key dictionary does not help if a strong value points back to its own key. The registered tooltip provider for the Search Aliases status label closes over the \`widgets\` dataclass. That dataclass includes \`status_label\`, the very widget used as the weak key. The retention path is:

\`WeakKeyDictionary value → provider closure → widgets bundle → status_label key\`.

That strong path prevents the key from becoming collectible, so the weak-key entry cannot disappear merely because the panel's external owner releases it.

**Impact**

The normal application constructs one Glossary panel, so this is not presently an unbounded per-open-dialog leak. It does, however, retain the panel widget bundle and associated objects for the application lifetime after destruction/rebuild scenarios, and it undermines the intended weak registry semantics.

**Recommendation**

Capture only the smallest independent object required by the provider (for example, the status StringVar) rather than the full widgets dataclass. Alternatively, add a tooltip-manager detach operation on widget destruction that removes the matching registry entry and clears the widget's tooltip attributes. Add a regression test where the widget and provider bundle are released and a weak reference becomes dead after garbage collection.

### S10-03 — Metadata DB recovery leaves the unavailable status text behind

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN]**

**Affected location**

- \`src/ui/metadata_tab.py:127–160\`, especially the available branch at \`:127–130\` and unavailable-only count/detail writes at \`:154–160\`.

**Mechanism**

When \`available\` becomes true, the helper hides the missing-DB notice and re-enables DB controls, category/query/unit selection, and the DB-dependent footer entries. However, \`count_var\` and \`detail_text\` are only updated in the \`if not available\` branch. If the UI previously displayed \`METADATA_DB_MISSING_COUNT\` and \`METADATA_DB_MISSING_DETAIL\`, those strings remain visible after the database has been restored until a subsequent search replaces them.

The sandbox executed a source-derived copy of this helper with fake widgets and reproduced the transition: controls were re-enabled while the unavailable count/detail text remained.

**Impact**

The UI simultaneously communicates that the DB is available (enabled controls and hidden warning) and unavailable (stale count/detail body). This is misleading but does not bypass the DB guard or expose stale database records as a successful query.

**Recommendation**

On the transition to available, reset the count to a neutral value and replace the detail text with a clear prompt such as “Database ready — choose a category and search.” If a previous result set is intentionally retained, explicitly revalidate it and show its actual state rather than leaving the unavailable placeholder. Cover both false→true and true→false transitions in a small helper test.

### S10-04 — A global busy interval leaves the bundle-renamer preview armed

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**

**Affected locations**

- \`src/ui/bundle_renamer_dialog.py:272–300\` — input edits invalidate the preview; \`set_app_busy\` only flips \`_app_busy\` and synchronizes control states.
- \`src/gui.py:7195–7214\` — global busy changes call \`renamer.set_app_busy(busy)\`.
- \`src/bundle_renamer.py:544–551\` — rename apply recomputes and compares the current plan against the preview.
- \`src/gui.py:9244–9252\` — revert similarly rechecks the revert plan before applying.

**Mechanism**

If an unrelated application task begins while the renamer holds a ready preview, \`set_app_busy(True)\` disables its controls but does not clear \`_ready_preview\` or invoke the dialog's invalidation callback. When the unrelated task finishes, the dialog can re-enable Apply with that same preview still displayed. A download or conversion may have changed files under the selected root during the busy interval.

**Safety qualification**

This is a stale-preview UX issue, not a demonstrated unsafe-rename defect. The rename engine recomputes the plan and rejects a plan that no longer equals the cached preview. The parent also re-plans a revert batch before execution. A stale apply therefore fails closed and asks for a new preview rather than blindly applying an outdated move list.

**Recommendation**

When app-wide work starts, either invalidate the ready preview and say why, or preserve it with an explicit “revalidation required” state and require a new preview before enabling Apply. The conservative option is preferable because a background download/conversion can mutate the target tree independently of the renamer's own root/mode traces.

## 4. Requested areas reviewed — confirmed passes and non-findings

### 4.1 AtlasTab (M-08B)

**No actionable invalidation/cancel/dispose defect established.**

- \`src/ui/atlas_tab.py:85–103\` tracks class callback tokens and explicitly deletes them. This is a positive contrast to S10-01.
- \`:126–132\` keeps disposal, trace, timer, and render-generation state.
- \`:174–182\` registers traces, attaches the scroll controller, and installs destroy cleanup.
- \`:411–457\` guards against disposed/disabled submissions and builds immutable request objects from the current inputs.
- \`:515–556\` bounds result rows, cancels filter/render timers, and uses generation checks to prevent obsolete batches from rendering.
- \`:575–593\` invalidates pending generations, cancels layout/filter/render work, cleans the scroll controller, removes traces, and clears retained rows.
- Parent orchestration in \`src/gui.py:9354–9430\` checks that the same tab remains active and undisposed before delivering results; cancellation and errors have explicit UI outcomes. Application close disposes the Atlas tab at \`src/gui.py:9732–9736\`.

The shared controller callback-token issue still applies to Settings and the Quick Guide; Atlas' private canvas override specifically addresses it. No additional Atlas-only bug was demonstrated.

### 4.2 BundleRenamerDialog (PR B)

**No High/Critical cancel, apply, or disposal defect established.**

- \`src/ui/bundle_renamer_dialog.py:272–280\` invalidates a preview when watched input fields change.
- \`:287–300\` derives control state from \`_running\`, \`_app_busy\`, and the ready-preview action.
- \`:316–340\` checks preview identity and running/disposed/busy state before and after the modal confirmation. The second check is important because Tk's modal confirmation runs a nested event loop.
- \`:341–367\` clears the ready preview on a new run and only accepts result state when the dialog is not disposed.
- \`:425–490\` cancels filter/render timers, increments render generation, removes traces, clears rows, hides tooltips, and notifies the parent when the window closes.
- Parent callbacks in \`src/gui.py:9157–9187\` invalidate the parent preview and advance a generation when the window closes. Late results are gated by dialog identity/disposal/generation at \`:9213–9217\`.
- Cancellation is converted into a typed outcome at \`src/gui.py:9257–9258\` and reflected in the dialog at \`:9282–9288\`.
- Apply is revalidated by the engine before execution (\`src/bundle_renamer.py:544–551\`); revert is also re-planned before execution (\`src/gui.py:9244–9252\`).

The one gap is S10-04: an unrelated busy interval does not stale the preview UI.

### 4.3 MetadataTab and MetadataFooter DB gating

**Footer gating is correctly indexed; only the recovery placeholder is stale (S10-03).**

- The DB-dependent export indices are \`(0, 1, 2, 3, 5, 6)\` in \`src/ui/metadata_footer.py:48\`. This matches the seven menu entries at \`:9–17\`.
- Index 4, “Export Indexed Unity Text,” is intentionally excluded and remains available when the Master DB is unavailable. This is the correct capability boundary because that export is derived from the local Unity index rather than the Master DB.
- \`src/ui/metadata_tab.py:477–487\` includes database-backed search, audit, inventory, comment discovery, and record-to-CDN/Unity actions in the DB control list.
- \`src/ui/metadata_tab.py:109–160\` disables DB-dependent widgets and the DB menu entries while retaining the independent Unity export.
- The Unity cross-reference and asset-match dialogs have ordinary close methods and their tooltip-install callbacks are scheduled once the widgets exist (\`src/ui/metadata_dialogs.py:159–165,496–498,534–540,905–907\`). I found no repeat timer, unremoved StringVar trace, or persistent auxiliary-window registry in these dialog classes that supports a dialog leak claim.
- \`MetadataTab.dispose()\` is currently a no-op at \`src/ui/metadata_tab.py:567–569\`, but the tab itself does not install trace/timer callbacks requiring disposal. A no-op hook is unnecessary surface area, not a proven leak.

### 4.4 SettingsTab: scroll, DPI, and codec persistence

**Codec persistence is intentional and internally consistent; no settings-data-loss bug established.**

- Settings registers codec StringVar traces and removes them on disposal (\`src/ui/settings_tab.py:605–628\`).
- The GUI distinguishes an auto-detected path from a user override. It populates blank settings with a resolved path and records that path in \`_auto_detected_codec_paths\` (\`src/gui.py:2386–2418\`). If the visible value still equals the auto-detected value, save writes an empty override (\`src/gui.py:5291–5300\`); a user-edited value no longer matches the auto map and is persisted. This means “shown in the entry” does not imply “saved as a hard-coded override.” It is deliberate behavior, not a persistence bug.
- The responsive two-column layout recalculates from requested widget widths and available canvas width (\`src/ui/settings_tab.py:573–594\`). Static review found a reasonable adaptive breakpoint; whether it behaves optimally under Windows per-monitor scaling requires runtime testing.
- Settings is one of the consumers affected by S10-01 because it attaches the shared controller to a regular canvas (\`:564–567\`) and later invokes controller cleanup (\`:605–616\`).

### 4.5 Scroll helper and tooltip lifetime

- The scroll helper correctly tracks affected widgets, removes its unique bindtag, clears accumulated state through object disposal, and makes cleanup idempotent (\`src/ui/scroll_helper.py:217–267,269–298\`). The defect is specifically the missing Tcl callback-command deletion, not a failure to detach bindtags.
- The direct \`HoverTooltip\` lifecycle is mostly sound: it stores active tooltips in a WeakSet, cancels delayed show callbacks, hides on leave/click/destroy, and destroys the popup (\`src/ui/tooltips.py:14–46,160–175\`). I did **not** find evidence for a general tooltip-popup leak. S10-02 is a separate strong-value/weak-key closure cycle in the GUI's provider registry, not a failure of \`HoverTooltip._hide\`.
- Tooltips are nevertheless installed through several overlapping APIs: explicit text registration, dynamic provider binding, whole-window after-idle installation, and direct construction fallback. That inconsistency makes cleanup behavior easy to get wrong.

### 4.6 Quick Guide v1.1.5 preset references

**No stale built-in preset label found.**

The guide's built-in preset labels at \`src/ui/quick_guide_dialog.py:22–64\` were compared with the current list in \`src/cli.py:42–190\`. The Delta label is also current: \`src/gui.py:353–357\`, assembled ahead of built-ins at \`:802–823\`. The names for Master Data, story scripts, subtitles, bond dialogue, UI atlases, Unit CG, backgrounds, Spine, audio, and movie targets all match this source revision. The requested stale-preset concern is a non-finding at the pinned commit.

There is, however, a separate scroll callback lifecycle issue in the Quick Guide, covered by S10-01 (\`src/ui/quick_guide_dialog.py:196–231\)).

### 4.7 Manifests, manifest inspection, Glossary, Converter, Spine, palette, package exports

No further correctness defect was sufficiently supported in these files.

- Manifest inspection's pure page-index helper clamps page size and page selection (\`src/ui/manifest_inspect_dialog.py:21–55\)); its query trace is removed in \`:279–287\`.
- Glossary alias filtering deduplicates duplicate user-event rows only in all-sections mode while preserving section-specific views (\`src/ui/glossary_aliases_panel.py:217–259\`). Its debounced search is cancelled and its trace removed on dispose (\`:292–334\`).
- Glossary's main search trace is removed on teardown (\`src/ui/glossary_tab.py:101–104,200–208\`).
- Local Converter emits a frozen request snapshot and validates a non-empty queue before dispatch (\`src/ui/local_converter_tab.py:45–58,215–236\`). I found no persistent timer or StringVar trace in this class needing a disposal hook.
- Spine removes its Unit ID trace when the frame is destroyed (\`src/ui/spine_tab.py:36–39,80–93\`).
- Palette is a compact shared constant/helper module; \`is_danger_tooltip\` has a single, clear responsibility (\`src/ui/palette.py:4–30\`).
- \`src/ui/__init__.py\` is an eager export facade. It increases import surface, but the inspected closure remains free of the forbidden heavyweight/runtime imports at module import time.

## 5. Runtime verification gaps (not confirmed bugs)

### R-01 — Windows Tk / DPI sizing and modal behavior

**Evidence: [UNVERIFIED-RUNTIME]**

Several dialogs use fixed geometry/minimums, for example \`src/ui/metadata_dialogs.py:162–165,537–540\` and \`src/ui/manifest_inspect_dialog.py:110–112\`. The bundle-renamer uses a screen-derived geometry helper (\`src/ui/bundle_renamer_dialog.py:58–63\`), while these other dialogs use fixed dimensions. The Settings tab itself adapts between one and two columns (\`src/ui/settings_tab.py:573–594\`).

I could not run a Windows Tk display or high-DPI monitor test. I therefore do not assert clipping, wrong scaling, focus loss, or modal stacking as current defects. Verify at 100%, 150%, and 200% scale, on a short laptop display, and with a non-primary monitor; include both initial centering and resize behavior. Consider a shared geometry helper if the tests expose inconsistent clipping.

## 6. Overengineered / impractical aspects

### 6.1 Fragmentation is not the main problem

The tiny modules are mostly reasonable. A 31-line palette, 116-line Spine tab, or 170-line metadata footer is easier to understand and test than folding each into a general-purpose mega-module. Avoid consolidating modules just to reduce file count.

The less practical split is between a widget module and a GUI-side lifecycle/behavior contract that is not explicit. Tooltips and scrolling are the clearest examples: a widget accepts one of multiple registration styles, while the parent may also walk the subtree and install more providers. The abstraction boundary is not consistent enough to make resource ownership obvious.

### 6.2 Metadata dialogs are too concentrated

\`src/ui/metadata_dialogs.py\` is 908 lines and contains two substantial, distinct windows: DB-to-Unity evidence inspection and supporting asset matches. They have different content, action callbacks, tree interactions, and status lifecycles. Keeping both in one file makes changes harder to review and encourages unrelated regressions.

Split the two dialog classes into focused modules, while keeping shared row formatting, evidence labels, and small presentation helpers in a common module. Do not extract every helper into a new file; split at the dialog/lifecycle boundary.

### 6.3 Glossary alias panel mixes model preparation and view state

\`src/ui/glossary_aliases_panel.py\` is 596 lines and includes row construction from resolver/catalog data, pure filtering/deduplication, the widget dataclass, debounced rendering, and the view builder. The pure parts are already testable, but physically separating row-model construction/filtering from Tk view code would make the import contract and unit-test boundary more explicit.

### 6.4 Scroll and tooltip ownership should be one contract

There are at least three scroll implementations/patterns in this scope: the shared subtree controller, the Quick Guide's bespoke class bindtag, and the Atlas custom canvas override required to repair callback registration cleanup. The Quick Guide recreates logic that should be lifecycle-safe and reusable.

Likewise, tooltip installation can happen through:
- \`register_tooltip(widget, text)\`;
- \`bind_tooltip(widget, provider)\`;
- a whole-window after-idle installer;
- direct \`HoverTooltip\` construction as fallback.

A single manager should own registrations, callback tokens, tooltip popup cleanup, provider replacement, and widget destruction. It should support static and dynamic content without requiring each tab/dialog to know whether another tree walk already attached a tooltip.

### 6.5 Busy state has two overlapping models

The renamer owns \`_running\` and \`_app_busy\`, while most application controls rely on the GUI's recursive widget-state snapshot/restore. This is defensible because the renamer has its own Cancel button and preview/apply state machine, but the contract should be explicit: app busy must invalidate or mark any preview whose backing files might change. Otherwise, UI-enabled state and preview-validity state can drift apart as in S10-04.

## 7. Candid UX critique and practical polish

### Atlas

The operation forms and bounded result rendering are technically sound. The main UX improvement would be clearer provenance on retained results: identify the metadata file/page and compare target/page used to create the current table. When an input changes after a completed operation, show a “results are from the previous inputs” hint or clear the result summary. This should not be conflated with a mandatory destructive invalidation; it is a clarity improvement.

### Bundle Renamer

The preview-before-apply model and explicit revert batch are good safety choices. The UX should make preview validity a first-class visible state: “Preview valid for this folder/mode,” “Preview invalidated by input change,” and “Preview expired while another task changed files.” That would reduce uncertainty without weakening revalidation. The 20,000-row cap and asynchronous rendering are reasonable; users should always see that the display is truncated while the full plan remains authoritative.

### Metadata

The export menu is a useful reduction in footer clutter, and the separate indexed Unity export remaining available without the Master DB is the right behavior. Make DB loss/recovery a state transition with explicit wording and reset stale status values. For dialogs with large tables, keep the current paginated/bounded approach, but provide a clear current-record identity in the title/header and a consistent close/escape affordance.

### Settings

The codec auto-detection behavior is technically correct but could be clearer to users. Mark the field as “Auto-detected (not saved as override)” when it matches the resolver output, and switch the label to “Custom path” when edited. This would explain why a visible executable path may still serialize as an empty setting. Keep the adaptive one-column fallback; verify that at narrow widths the order remains logical and that the primary Save/Reset actions remain reachable without excessive scrolling.

### Glossary and guide

Search Aliases is a useful transparency feature because it shows provenance/evidence rather than presenting candidate DB-derived mappings as authoritative. The guide has current preset names. Its main improvement opportunity is maintenance: reference preset labels from a single stable ID/catalog, or have a test compare guide references against live built-ins. That prevents a future content change from silently leaving the guide behind.

## 8. Prioritized remediation plan

1. **Fix S10-01:** add token ownership/deletion to the shared scroll controller and reuse it in Quick Guide. Add a lifecycle regression that opens/closes a controller/window repeatedly and checks that the Tcl command registry does not grow.
2. **Fix S10-02:** avoid tooltip provider closures that capture a widget bundle containing the provider's own key; add a weakref/GC regression.
3. **Fix S10-03:** reset Metadata count/detail state on DB restoration; test both availability transitions and menu states.
4. **Fix S10-04:** invalidate or explicitly stale a bundle-renamer preview across unrelated app busy intervals; keep engine-side plan revalidation as the final safety authority.
5. **Improve test coverage:** introduce a small headless Tk test suite for trace/timer/bindtag disposal and helper tests for DB-gating state. Keep Windows-only layout checks in a separate GUI smoke suite.
6. **Refactor selectively:** split the two Metadata dialogs and separate the Glossary pure row model from its Tk view. Consolidate scroll and tooltip lifecycle APIs before extracting more small modules.

## 9. Final verdict

**S10 status: acceptable with follow-up fixes; no Critical/High findings.**

The strongest issue is not a visible rendering bug but incomplete Tk callback teardown. The Atlas-specific implementation demonstrates the right cleanup direction; the shared scroll helper and Quick Guide should adopt the same principle. Metadata recovery messaging, tooltip registry ownership, and renamer preview validity are smaller quality issues. G-09 and zero-JP source hygiene pass static review, the requested Quick Guide preset labels are current, and the central Atlas/Renamer cancellation and disposal paths are substantially well guarded.

**Verification boundary:** conclusions above apply to the pinned source revision. No actual project checkout was mounted in the Python sandbox, UnityPy is unavailable there, and no Windows Tk/DPI session was available. Pure helper logic and relevant standard-library lifetime behavior were tested through source-derived/fake-widget harnesses; the project package itself was not imported or launched.
