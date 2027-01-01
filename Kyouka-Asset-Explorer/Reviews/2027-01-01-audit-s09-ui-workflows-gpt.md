# Kyouka Asset Explorer v1.1.6 — S09 UI Workflows Adversarial Audit

**Audit date:** 2027-01-01  
**Auditor:** Independent senior adversarial review  
**Source:** ImaterialC/Kyouka-Asset-Explorer, main pinned at `81fcce33c4fa2f508e6f746d76a61c97ddfa2016`  
**Destination requested:** ImaterialC/A, main, `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s09-ui-workflows-gpt.md`  
**Scope:** Explorer, download, preview, Delta review, progress telemetry, completion dialog, tray, Failed and Log UI modules listed below.

## Executive summary

No Critical or High correctness defect was confirmed in the reviewed UI workflows. The implementation has unusually careful lifecycle handling: pending Tk callbacks are generally cancelled, StringVar traces are retained and removed, delayed preview rendering is generation-guarded, Explorer selection is model-owned rather than limited to visible rows, and completion animation references are released on close.

Two issues deserve engineering attention:

1. **Medium — G-09 import-boundary leakage.** The direct import lists in the UI modules are largely clean, and UnityPy/Pillow/pystray are not eagerly imported by the reviewed UI code. However, the stated no-src.config contract is not upheld transitively: importing DownloadTab can load src.config through the UI package's eager exports and model/helper dependencies.
2. **Medium — Delta review search is synchronous and whole-set.** Every StringVar change immediately filters the entire target sequence on the Tk thread. The page limits Treeview rendering, but does not limit search work.

There are also low-priority DPI/layout risks requiring a real Windows/Tk run. No concrete selection loss, stale Explorer callback, DownloadRightPanel preset/capability corruption, completion-image leak, or tray state-machine failure was established from the pinned source.

**Severity convention:** Critical = data loss/security boundary failure; High = major workflow break; Medium = material reliability, responsiveness, or stated architecture-contract failure; Low = limited UX/performance/maintenance issue. Tags describe evidence, not severity.

## 1. Findings

### S09-01 — G-09 isolation is clean for heavy optional imports, but not for transitive src.config imports

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**

The target modules do not directly import src.gui, src.dataminer, UnityPy, Pillow or pystray at module scope. Optional dependencies are deliberately deferred:
- completion_dialog imports Pillow inside DownloadCompleteDialog._try_gif (completion_dialog.py:499–503);
- tray_controller imports Pillow in _load_tray_image (tray_controller.py:117) and pystray in TrayController._load_pystray (tray_controller.py:147–153);
- download_handoff imports DatamineSummary only under TYPE_CHECKING (download_handoff.py:17).

UnityPy is not imported by config.py during ordinary module import. config.py checks package presence with importlib.util.find_spec at line 25; the actual import UnityPy.config is inside configure_unitypy() at approximately lines 77–99. This is a good lazy-loading boundary.

There is, however, a transitive src.config edge that conflicts with the explicit DownloadTab module contract if G-09 means import-graph isolation rather than merely “no direct import”:

- src/ui/download_tab.py:15 imports DownloadRightPanelWidgets/build_download_right_panel.
- src/ui/download_right_panel.py:10 imports format_bytes from src.cdn_explorer_tree.
- src/cdn_explorer_tree.py:29 imports src.intent_resolver.
- src/intent_resolver.py:53 imports RESOURCE_ROOT from src.config.

There is also a package-level route: src/ui/__init__.py eagerly re-exports explorer_tab at line 29; explorer_tab imports intent_resolver at explorer_tab.py:28, which also imports src.config. Python executes the package initializer before importing a submodule, so importing a nominally isolated src.ui submodule can load this broader dependency graph.

The config import does not itself import UnityPy, and I found no eager UnityPy or Dataminer import in this chain. The issue is the narrower architectural contract: download_tab.py's module header explicitly says it must remain free of src.config imports, while that guarantee is not true transitively.

**Recommendation:** Move generic byte formatting out of cdn_explorer_tree.py into a dependency-light formatting module, and make src/ui/__init__.py lazy (or keep it as a minimal package marker rather than eagerly importing every UI module). Add a subprocess import-guard test that imports each isolated UI module and asserts the forbidden modules are absent from sys.modules. Treat this as a contract failure only if G-09 is defined over transitive imports; a direct-import grep alone will miss it.

### S09-02 — Delta review rescans all targets synchronously on every search edit

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN]**

DeltaReviewDialog registers a StringVar write trace at delta_review_dialog.py:213. The callback _on_search_changed at line 327 resets the page and immediately calls render_page(). render_page() at lines 282–286 calls delta_review_page_indices() before it deletes/inserts the visible page.

The helper in manifest_inspect_dialog.py:20–44 loops over every target, constructs searchable text and a complete matches list, then slices out the requested page. The dialog's bounded page size therefore bounds Treeview insertion, not the cost or allocation of filtering. There is no debounce, cancellation token or background search in this path.

I reproduced the helper logic in the sandbox against synthetic targets: 10,000 records took approximately 8.75 ms; 50,000 took approximately 43.65 ms on this environment. That excludes the additional 250 Treeview row insertions, Tk variable callbacks and slower Windows hardware. This is not a correctness failure, but it can make typing visibly sticky on a large Delta plan.

**Recommendation:** Debounce search (for example, 120–180 ms), keep only the latest scheduled query, and precompute normalized searchable strings once per dialog. Preserve the current full-set selection model while optimizing the visible match index. A background worker is also reasonable for very large plans, provided publication is generation-guarded and all Tk work stays on the UI thread.

### S09-03 — Explorer icon and row metrics are sampled only at construction

**Severity: Low**  
**Evidence: [UNVERIFIED-RUNTIME]**

build_explorer_tab reads tk scaling once at explorer_tab.py:2343–2346, derives icon_px and rowheight_px, and configures the Explorer.Treeview style. Pane minimums, sash width and column widths are also scaled from that initial value (explorer_tab.py:2410–2412 and 2647–2696). explorer_icons.py:106–123 contains deterministic icon/row-height helpers.

The container Configure path recalculates chip wrapping and banner width, but I found no corresponding routine that recalculates PhotoImage dimensions, Treeview rowheight or the scaled column/pane metrics after a monitor-DPI change.

This is a source-level startup-only sizing policy. Whether it visibly clips or merely looks slightly undersized after moving between mixed-DPI Windows monitors depends on the deployed Tk version and Windows DPI-awareness mode; that visual effect was not tested here.

**Recommendation:** Centralize Explorer DPI metrics in an apply_metrics() method and invoke it when the application detects a monitor/DPI change. Rebuild icon images and reapply rowheight/column widths as one operation. At minimum, document that DPI changes require a restart until multi-monitor support is tested.

### S09-04 — Delta review's fixed geometry is not constrained to the available screen

**Severity: Low**  
**Evidence: [UNVERIFIED-RUNTIME]**

DeltaReviewDialog requests 1240×700 and a minimum of 900×520 (delta_review_dialog.py:93–94). It centers relative to the parent (lines 224–231), but does not reduce the requested width/height to the screen work area. Its multi-column table is also naturally wider than a compact window.

On a high-DPI laptop with a modest effective desktop size, the requested dialog may exceed the available area or make the controls difficult to reach. The source behavior is clear; the actual clipping/visibility outcome under Windows DPI virtualization and decoration metrics remains unverified.

**Recommendation:** Apply the same screen-aware clamping principle used by the completion dialog's positioning logic. Keep horizontal scrolling for data columns, but ensure the dialog itself, search field, pager and confirmation controls remain inside the usable work area.

## 2. Area-by-area audit

### ExplorerTab and explorer_icons

**Paging and selection**

- ExplorerTabWidgets clamps page_size to MAX_ITEM_PAGE_SIZE (explorer_tab.py:348–353); the model caps an item page at 250 rows (cdn_explorer_tree.py:2335–2348).
- _render_item_page() clears only the visible Treeview rows and asks the model for a page (explorer_tab.py:1024–1068). The model owns selected leaf IDs separately from the materialized page.
- send_selection() obtains model.get_selected_targets(), not the current Treeview page (explorer_tab.py:2221–2228; cdn_explorer_tree.py:2185–2201). This is the correct design for selecting across pages.
- Folder toggles are scoped through active visible leaf IDs (cdn_explorer_tree.py:2102–2136), which avoids allocating a returned ID list for every descendant during large folder toggles.
- Same-TruthVersion refresh restores prior checked leaf IDs when the replacement tree is initially unselected, preserves folder paths where possible, and prunes navigation history (explorer_tab.py:1425–1517). A changed TruthVersion increments model_generation and clears selection/state.
- Debounced search is 150 ms and captures model_generation; the delayed callback refuses to apply against a different model generation (explorer_tab.py:1728–1778). The GUI load completion also checks the independent _explorer_load_token before installing a model (gui.py:2006–2058).

**Lifecycle**

dispose() cancels search, sash and chip-reflow after handles, removes the search StringVar trace and drops PhotoImage references (explorer_tab.py:2302–2318). Container destruction calls dispose() (explorer_tab.py:2963–2965). The chip reflow callback checks widget existence (explorer_tab.py:517–542). I found no convincing stale-callback or cross-page selection defect.

One performance caveat is structural rather than a paging correctness bug: get_item_page() calls _ordered_folder_leaf_ids() before slicing (cdn_explorer_tree.py:2335–2394). Non-path sorts require ordering the full folder/scope leaf sequence on first access; the page-order cache is bounded to four entries. Very large folders can therefore incur full-set sort work even though only 250 rows are materialized. Consider background sorting or a stronger cache policy if profiling shows this is a practical bottleneck.

**Icons and ergonomics**

explorer_icons.py is pleasantly isolated from Pillow and src.gui. Its six icon images are generated with Tk PhotoImage, and the helpers clamp geometry to a valid pixel range (explorer_icons.py:152–187). The sandbox checks found the scaled sizes and rectangle bounds internally consistent. The weakness is the startup-only DPI policy noted in S09-03.

### DownloadTab and DownloadRightPanel

The view/controller split is directionally sound: DownloadTab owns the outer split, preset list, scrolling and persistent actions; DownloadRightPanelWidgets owns the capability-specific controls and Tk variables. DownloadRightPanelWidgets._watch() retains each trace token and dispose() removes all registered traces (download_right_panel.py:271–283). DownloadTab.dispose() marks itself disposed, disposes the right panel, cancels refresh/scroll callbacks, removes its own traces and cleans the scroll controller (download_tab.py:455–486).

Capability transitions are centralized in apply_capability() (download_right_panel.py:460–558). It selects Delta/CDB/standard panels, removes unsupported controls, respects queue mode, clears raw-delete consent when unavailable, and filters conversion checkboxes from the active profile. CDB-dependent controls are synchronized by sync_cdb_option_states() (download_right_panel.py:417–458); the builder wires the relevant checkbox commands, combobox selection and variable traces (lines 1654–1669).

The GUI reducer is the source of applied/highlighted preset state. _dispatch_download_event() updates DownloadTabState and then renders the workspace (gui.py:5682–5710); _render_download_workspace() computes the active CapabilityProfile and applies it to the panel (gui.py:5761–5845). The code deliberately distinguishes a highlighted standard preset from an applied preset. _active_capability_profile() does not let a speculative standard highlight sanitize active filters (gui.py:5644–5662). _on_preset_selected() communicates selected-but-not-applied state; standard shortcuts are verified/applied separately (gui.py:5893–6002).

I did not confirm a preset/capability synchronization defect. The main risk is maintainability: many individual Tk variables and widget handles cross the GUI/view boundary, making it easy for a future callback to bypass the reducer or forget a settings synchronization path.

### PreviewTab

Preview insertion is batched in groups of 500 with an after(1) continuation (preview_tab.py:18–44). Each batch checks is_current() and winfo_exists(). PreviewTab increments render_generation, cancels pending work on clear/populate, and checks _disposed plus the captured generation in the callback (preview_tab.py:121–183). The frame's Destroy handler invokes dispose(). This is a good, explicit stale-render defence.

The preview table uses a wide fixed path column (620 px) and a horizontal scrollbar (preview_tab.py:42–108). Functionally appropriate for exact resolved paths, but it makes the table harder to scan at narrow effective desktop sizes.

### DeltaReviewDialog

The selection model is correctly independent of the current search page: selection is held as a set of original target indexes, and Select All / Select None intentionally operate on the full target set rather than only the visible matches (delta_review_dialog.py:72–85 and 335–365). That behavior should remain explicit in the UI. The search performance issue is S09-02.

The dialog installs and removes its query trace, cancels its tooltip installation callback, and cleans up on close/destroy (delta_review_dialog.py:81–83 and 401–418). No selection-accounting corruption was identified. For workflow clarity, consider making the default-all-selected state more conspicuous before enabling “Download Selected,” especially for unusually large deltas; the selected/total summary helps but should be visually hard to miss.

### Progress telemetry

ProgressTelemetryFooter cancels its animation timer when paused or destroyed, checks the destroyed/paused state on each tick, and only schedules animation while HTTP activity or indeterminate progress is active (progress_telemetry.py:437–704). GradientProgressBar cancels its resize after_idle on Canvas destruction (lines 78–220). The compatibility facade maintains a bounded normalized fraction and notifies its observer when state changes (lines 342–435).

The custom 48-segment gradient Canvas is more implementation than a standard ttk.Progressbar, but the update path is bounded and uses mask coordinates rather than reallocating Canvas objects. I found no timer-teardown defect. The sandbox verified palette endpoints and representative state-helper outputs; live Tk redraw and unmap/map behavior remain unverified.

### CompletionDialog and the five Done WebP assets

The pinned source names all five assets in DONE_GIF_PATHS (completion_dialog.py:15–18). The loader tries the chosen asset first and falls through the remaining candidates before showing a static text banner (lines 487–497). The decode path is guarded by a broad exception handler (lines 499–573).

The memory/lifecycle design is sound:
- at most MAX_GIF_FRAMES (70) PhotoImage frames are retained;
- each generated RGB frame is thumbnailed to a budget derived from the screen/DPI context;
- PhotoImage is explicitly mastered by the dialog's Toplevel;
- the frame timer is cancelled on close/destroy;
- the displayed image is cleared and frame/duration references are dropped by _cleanup_animation() (completion_dialog.py:575–627).

This bounds retained animation memory, although 70 images at the maximum 420×240 budget are still a non-trivial transient allocation. The frame-stride loop limits retained PhotoImages, not necessarily decode work: ImageSequence.Iterator is still traversed to reach sampled frames. If the packaged animations become much longer, profile decode time as well as retained memory.

**DPI caution:** _dpi_scale() is defined at completion_dialog.py:416–421. _try_gif() combines winfo_screenheight()/winfo_screenwidth() with a budget that divides height by dpi_scale and scales some margins (lines 499–528). Whether those values are in consistent coordinate spaces on supported Windows/Tk combinations cannot be concluded from a headless inspection. The dialog does have a static banner fallback and screen-aware positioning (lines 630–668), so failure to decode does not remove the completion summary/actions.

**Decode validation limitation:** The five assets exist at the pinned commit, but their actual binary payloads were not available in the Python sandbox. I therefore did not certify that those exact five WebPs decode. Pillow's WebP codec and an equivalent generated animated-WebP fixture were tested; details are in section 5.

### TrayController and app lifecycle

TrayController has no Tkinter import. pystray and Pillow are lazy imports, and tray callbacks only enqueue restore/quit tokens (tray_controller.py:117–120 and 147–206). The GUI drains those tokens on its Tk polling loop (gui.py:7686–7725). This avoids calling Tk from the pystray thread.

The pure close/completion policies are straightforward: force quit while busy resolves to cancel-and-exit; configured minimize-on-close resolves to minimize-to-tray; completion attention distinguishes visible, tray-hidden and taskbar-minimized states (tray_controller.py:21–69). The GUI's _minimize_to_tray() falls back to taskbar iconification if tray support fails; restore stops the tray icon and consumes deferred completion UI (gui.py:9632–9692). stop() clears the shared icon under a lock before hiding/stopping it (tray_controller.py:215–220).

No reproducible state-machine defect was found statically. Actual notification delivery, pystray run_detached behavior and taskbar flashing are Windows runtime matters and remain unverified.

### FailedTab and LogTab

FailedTab.show_records() appends rows rather than clearing them itself (failed_tab.py:79–91). The current GUI caller explicitly calls clear_rows() first in _refresh_failed_table() (gui.py:9435–9444), so the current refresh workflow does not duplicate rows. The implicit caller contract is easy to break; making show_records() replace rows by default or naming it append_records() would be clearer.

LogTab caps visible text to MAX_LOG_LINES (5,000) by deleting the oldest overflow lines after append (log_tab.py:13 and 90–105). This provides a sensible upper bound for long sessions. Clear and save are separate operations, and the UI's copy accurately describes clear as affecting visible history rather than failure records.

## 3. Overengineered / impractical areas

These are engineering and usability criticisms, not correctness findings.

1. **ExplorerTab is too monolithic for routine maintenance.** At roughly 3,185 lines / 129 KB, ExplorerTabWidgets owns two panes, navigation, model synchronization, filters, facets, variant chips, tooltips, paging, image lifetime and multiple after-callback families. The model extraction is good, but the Tk controller remains a large multipurpose object. Split toolbar/facets, folder navigation, item paging/selection and layout into smaller view/controller modules, keeping the existing model as the selection authority.

2. **DownloadRightPanel is a large form disguised as a workspace.** It is roughly 1,673 lines and creates standard filters, quick conversion toggles, CDB options, Delta controls, queue status, advanced drawers, path hints, and many tooltips. The persistent action strip is useful, but the right-hand column becomes a dense settings surface. Make the default path show only the decisions most users need; move expert CDB/export and conversion detail behind context-aware expansion.

3. **GUI/view state ownership is blurred.** gui.py keeps a large alias surface for child widgets and Tk variables (for example, gui.py:1800–1886) while also maintaining DownloadTabState, RuntimeSettings, queued items and preview identity. Most aliases point to the same widget/Variable objects rather than independent copies, so this is not proof of duplicated state corruption. It is nevertheless an API smell: the main controller can reach deep into panel internals and directly mutate view variables. Prefer a typed DownloadWorkspace facade with read-only state snapshots and explicit commands.

4. **The package initializer eagerly imports the whole UI surface.** src/ui/__init__.py re-exports completion, download, Explorer, telemetry and tray modules (lines 8–87). This is convenient for imports but weakens module-level isolation and contributes to the transitive import behavior in S09-01. Prefer module-local imports or lazy exports.

5. **Custom telemetry and icon rendering have ongoing cost.** The gradient progress bar, signal canvas, custom icon rasterization and tooltip system are visually consistent, but they add lifecycle paths to maintain. Keep them only while they provide demonstrable UX value; avoid adding more bespoke Canvas animations where native ttk controls would be sufficient.

## 4. Daily-workflow and UX critique

**Download workflow:** The intended sequence is preset selection, preset verification/application where relevant, Preview, then Download. That is safe, but the distinction between a selected preset and an applied preset is subtle. The explicit “Selected (not applied)” notice is good; make the state even more direct with separate labels/actions such as “Select preset” and “Apply filters,” and keep Preview and Start Download as clearly distinct primary actions. Tooltips are useful but should not be the only explanation of double-click behavior.

**Explorer workflow:** The two-pane model, raw-path toggle, tri-state folder selection, page controls and full-model selection count are strong choices for large manifests. The density of What/Who/variant chips plus toolbar and two tables can still compete for space. Keep the current page and total count visible, and consider a more explicit selection summary that says “selected across all pages,” so users do not assume only the visible page will be handed off.

**Delta workflow:** The review table is information-rich but horizontally wide. Surface the selected count and target bytes adjacent to the confirmation action, retain a clear “Select None” escape hatch, and avoid letting a filtered search visually imply that Select All only affects matching rows.

**High-DPI and small screens:** Explorer's startup metrics and Delta's fixed geometry are the two most obvious areas to test first. Also test the wide Preview path column, CDB category grid, and Download's persistent action strip at 100%, 125%, 150% and 200% Windows scaling, including moving the app between monitors while open. I did not run these live visual tests.

## 5. Sandbox checks and audit limitations

**Environment**
- Python 3.13.5.
- UnityPy is absent from the sandbox (importlib.util.find_spec("UnityPy") returned None).
- Pillow 12.3.0; Pillow reports WebP support enabled.

**Executed checks**
- Generated a local three-frame animated WebP fixture with Pillow and decoded it through Image.open() and ImageSequence.Iterator. All three 24×16 frames decoded and their 80/120/160 ms durations were visible.
- Reproduced the pure Explorer icon sizing/row-height/rectangle helpers: scale examples yielded 16, 20, 24 and 32 px at 100%, 125%, 150% and 200%; representative scaled rectangles stayed within the canvas; row height remained at least icon height + 6.
- Reproduced the completion GIF budget helper and checked representative 1080p and 720p+CDB budgets.
- Reproduced the pure progress-gradient and tray close/completion policy helpers; palette endpoints and representative busy/hidden state outcomes matched expectations.
- Reproduced the Delta page-index helper against synthetic 10k and 50k record sets; timings are recorded in S09-02.

These helper checks were run in isolation from the application package; they are not a claim that the Tk application was imported or driven in the sandbox. The source checkout was not mounted into the Python sandbox, so a live import-guard test against the actual modules could not be run. The G-09 assessment above is a static import-graph audit of the pinned source.

**Not verified at runtime**
- Actual decoding/rendering of the five packaged Done_*.webp files. Their presence in the pinned repository was confirmed, but the binary files were not materialized into the Python sandbox.
- Live Windows Tk rendering, callback ordering under real widget destruction, Toplevel geometry, per-monitor DPI changes, pystray integration, notification delivery and taskbar flashing.
- Unity bundle operations; UnityPy is not installed in this sandbox and no extraction test was attempted.

## 6. Recommended priority order

1. **P1:** Decide whether G-09 means transitive import isolation. If yes, remove the src.config import path from DownloadTab's dependency graph and enforce it with a subprocess test.
2. **P1:** Debounce and pre-index Delta search; preserve the existing selection-index semantics.
3. **P2:** Run a small Windows DPI matrix for Explorer, Delta review, Preview and completion windows, then add runtime metric refresh or screen-aware clamping where necessary.
4. **P2:** Reduce gui.py's direct access to panel internals through a typed DownloadWorkspace facade.
5. **P3:** Break ExplorerTab and DownloadRightPanel builders into smaller cohesive units; retain the current explicit dispose/generation guards.

---

**Overall assessment:** The S09 UI code is much more lifecycle-conscious than its size suggests. The highest-value improvements are tightening the transitive import boundary, preventing Delta search from doing full-set work on each keystroke, and validating mixed-DPI layouts on real Windows hardware. No evidence in the inspected source justifies a Critical or High severity rating.
