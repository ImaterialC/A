# Kyouka M-09 · Incremental decomposition proposal

**Start with the tooltip popup. Then move the offline Converter tab.** The first PR gives every later tab a shared UI primitive. The second tests whether a tab can own local state without borrowing the whole application. Review the pattern after those two merges before repeating it.

## Evidence and scope

[Main at 266ad448](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/266ad448a62965ab39aa3a31ab85f1730578c20d) is v1.0.122. [PR 177](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/177) merged there. At inspection no PRs were open and both [Windows](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50597406689/job/156124474344) and [Ubuntu](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50597406689/job/156124474533) validation passed. The checked-out UX-04 branch was still at `42358231`. Its separate publish failure is outside the main validation result. This is a source and test review. No local suite, Tk session or real CDB export ran for this proposal.

The [roadmap](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/ROADMAP.md) correctly puts GUI work first. Its exit condition needs a sharper definition. The [ten-tab shell](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L1919-L1933) already delegates Explorer, the Download right panel, Metadata footer, telemetry, tray and completion UI to [existing components](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/ui/__init__.py). Reuse them. A smaller file that still passes the app to every builder leaves the hard dependency intact.

## Agreed exit condition before M-08

**Clear responsibility boundaries.** The owner chose this criterion for completing M-09. The PR order below remains a proposal. Review the following evidence before clearing the gate.

| Area | What a reviewer should be able to verify |
|---|---|
| GUI | Each tab has a named owner for widgets and local interaction. Exercise local actions with callbacks without constructing the application. No UI module imports `src.gui`. The app retains cross-tab state, job dispatch and lifecycle controls. |
| CDB | Both registries live outside resolution and export. Compare ordered specifications and verify that the existing imports, resolution results and export behavior still hold. |
| Dataminer | Local job preparation, retry planning and worker execution have distinct owners. Verify cancellation under load, failure retention, raw file safety and parent-only commits. The scheduler can stay in place when it keeps these operations coordinated. |

At closeout, name the modules and tests that support each row. Explain any shared functions left in the original files. Mark an untested case explicitly and keep the gate open if a required behavior still lacks evidence. No file length or PR count determines completion. Keep new major tabs, behavior fixes and speculative frameworks outside these moves.

## First two PRs

### 1 · Extract the popup and shared colors

Move [the existing palette and popup](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L454-L649) to flat `src/ui/palette.py` and `src/ui/tooltips.py`. Have `src.gui` import the same `COLORS`, `DANGER_TOOLTIP_COLORS`, `is_danger_tooltip` and `HoverTooltip` objects. Keep signatures, widget attributes, timers and bindings unchanged. Leave the [per-app provider registry](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L939-L970), text selection, styles and all 24 constructor sites in place.

**The failure to prevent** is a popup appearing after its row has scrolled away. Motion registers a pending timer in a class-wide weak set. [Download scroll](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L2221-L2225) calls `hide_all`. Two classes or two registries would let one set of popups escape.

- Before moving code, cover a pending timer cancelled by scroll or destruction. Invoke the stale callback and check that no popup appears. After the move assert old and new imports share one class and palette. Check provider rebinding stays idempotent.
- Keep [danger marker, contrast and reuse tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_gui_settings_and_presets.py#L89-L116), [real scroll coverage](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_scroll_helper.py#L344-L353) and the [G-09 import guard](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_preset_capabilities_and_ui.py#L623-L650). Patch Tk where the popup looks it up. On Windows hover, scroll, close and reopen with a pending and a visible tip. Record display skips separately.

### 2 · Prove one controller with Converter

Move [widgets](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L2845-L2933), path list, add/clear actions and option collection into `src/ui/local_converter_tab.py`. Pass parent, tooltip registration and a submit callback. [Dispatch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L11026-L11058) stays in the app. On submit, copy paths, trimmed filter, six toggles and overwrite into plain values. The app still copies settings, forces conversion, maps overwrite to the existing mode and passes `literal=False` to the offline job.

Characterize defaults, duplicate paths, empty submission and clearing the list after dispatch. The running job must retain its original inputs. Check skip, failure, cancellation and completion through the existing background runner. Leave `dataminer.py` untouched in this PR.

**Checkpoint.** A reviewer should be able to exercise Converter with callbacks and no app instance. Reject a controller that needs an app proxy, shared mutable settings or worker access to Tk. If this fails, narrow the interface before extracting more tabs.

## Subsequent sequence

Each numbered item is one proposed PR. Treat the later numbers as a menu of review boundaries and reassess them at the checkpoint. Split further at the named control or dialog if a move also needs a change to state ownership. The numbers give review order, not release numbers.

| PR | Boundary | What must still work |
|---|---|---|
| 3 | [F1 Quick Guide](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L1382-L1545) and its section data. Keep the existing entry point. | Preset labels, idle tooltip install, wheel scope, Escape, reopen and teardown in `test_quick_guide_dialog.py`. |
| 4 | [Spine](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L3107-L3166) local input and validation. | Six-digit trace, separate jobs and completion paths. |
| 5 | [Failed](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L3050-L3106) list and count. Keep queue persistence and retry outside. | Startup and post-job refresh, partial retry and unrelated failures. |
| 6 | [Log](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L1954-L2015) rendering, tags and trim. | Preserve 5,000-line bound, Save while busy, Clear lockout and event order. |
| 7 | [Glossary](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L2938-L3049) decoder and filters. Reuse the alias panel. | Lazy loading and shared resolver invalidation. |
| 8 | [Manifests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L10551-L10633) table and filtering. | Original row IDs after filtering and stale version rejection. |
| 9 | Manifest inspection window. | Closing the dialog or changing selection cannot dispatch another target. |

Keep cross-tab jobs, persisted settings, global busy controls, tray, startup adoption and the event queue in the app. Pass explicit actions and results into flat UI modules. G-09 currently scans only direct `*.py` children. Extend it recursively before introducing subpackages. Keep type-only imports free of `src.gui` too.

### CDB interlude after the first GUI pattern is stable

This work has no UI dependency. It can follow PR 2 if Tk verification is delayed. The [default registry](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L1244-L1268) combines the base and Option A. The [adapter](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L3443-L3452) enriches the base alone. Building both from the default would silently change the adapter.

| PR | Boundary | Review evidence |
|---|---|---|
| 10 | Move the three frozen spec types and uniqueness validation to a shared leaf. Re-export existing names from `cdb_anchor_map`. | Same class objects, constructor defaults, duplicate errors and stages. No reverse imports. |
| 11 | Move the base tuple verbatim. | Compare all ordered fields, flags, key tuples and digest values before and after. |
| 12 | Move Option A and default assembly. Keep category order and enrichment treatment. | [39 default specs and 12 export categories](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_anchor_map.py#L383-L407), including the distinction between specs and exported tables. |
| 13 | Move the adapter registry and builder with its own additional anchors. | Compare both registries independently. Run adapter, composite key, ambiguity, custom category and full export cases. |

Keep the resolver, digest operations, staging, CLI surface and export paths in place. In each move extend [the scan of the original file](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_anchor_map.py#L383-L388) and [the explicit file list](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_master_adapter.py#L546-L565) to include every new owner. Otherwise green tests can miss Japanese text in the moved data. Compare ordered data against the parent revision, since syntactically valid digests can still be wrong.

### Finish the coupled GUI surfaces

| PR | Boundary | Review evidence |
|---|---|---|
| 14 | Settings media and TypeTree controls. | Browse, reset, validation and continuous tooltip updates. |
| 15 | Remaining Settings form, with save/apply effects in the app. | Round-trip settings, cache invalidation and trace suppression. |
| 16 | Metadata query and result controls using the existing footer. | Category changes, original row identity and export selection. |
| 17 | [Unity cross-reference](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L5303) view. | Preserve bounded results, source evidence and cancellation. |
| 18 | [Asset matches](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L5906) view. | An explicit selection alone can enqueue the exact targets and version. |
| 19 | Download preset and filter controls using existing reducers and panels. | Highlight versus Apply, filter edits and no accidental scope widening. |
| 20 | Preview table and queue presentation. Leave request identity and consent in the app. | Cold preview survives summary, changed filter invalidates it, partial runs retain unresolved targets. |
| 21 | [Delta review](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L8498-L8529) view, with one app-owned guarded confirmation action. | A startup result arriving during modal confirmation, window destruction or dispatch cannot change the reviewed version. |

Use [the UX-04 contract](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/docs/ledger/DELTA_AND_GUI.md#L64-L80), [preview key](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L3875-L3905), `test_startup_probe.py`, `test_download_handoff.py` and `test_delta_update.py`. Move [localization coverage](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_gui_localization.py#L9-L42) with each label, keeping positive and negative assertions. Recheck Explorer handoff, exact queue targets, cancel and close on native Tk. Leave small app-specific dialogs in the shell when extraction would just forward every action.

### Dataminer last

Keep the [public imports](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/__init__.py#L1-L19), method signatures and summary semantics. The [pipeline](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L3311-L3343) coordinates three stages with shared cancellation, parent writes and cleanup. Its nested functions are a poor first move.

| PR | Boundary | Review evidence |
|---|---|---|
| 22 | [Local discovery](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L808-L827) and [job construction](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L2858-L2907). Keep dispatch and progress in place. | Deterministic deduplication, supported suffixes, empty input, exact filters/profile, offline cancellation and untouched originals. |
| 23 | Retry grouping and target validation. Keep execution and persistence separate. | [Retry keys](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L2326-L2347) differ from [persisted failure identity](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L282-L299). Preserve both, including distinct defaults. Test paired stages, invalid CDB, disabled conversions, literal flag and unrelated success. |
| 24 | Extract the failure store with both locks and atomic replacement. Keep public wrappers. | Concurrent merge, exact resolution, malformed records and flush on cancellation. |
| 25 | Move top-level inspection and conversion workers with their cancellation context. | Preserve plain payloads, output capture, spawn importability, thread fallback and one UnityPy lock. |
| 26 | Move [pool lifecycle](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L655-L713) behind submit, signal and shutdown. Keep routing, parent digest checks, DB commits, failure flush and terminal cleanup together. | Real child process, bounded overlap, saturation, broken pools, cancellation and no leaked resources. |

[Worker identity affects locking](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L683-L707) and [patching the iterator changes the pipeline path](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L3499-L3512). A re-export alone may leave tests patching an unused name. Inspect actual lookup sites and require both patched fault cases and unpatched streaming coverage in `test_pipelined_dataminer.py`. Include `test_download_reliability.py`, `test_progress_telemetry.py` and `test_cdb_acquisition.py`. Raw success must survive conversion failure. Preserve existing profile exclusions and explicit cleanup eligibility exactly.

## Review and stopping rule

- **Alternatives.** Quick Guide first gives the safest dialog rehearsal but exercises little shared state. Converter first tests the tab contract sooner but has less direct UI coverage. CDB first is mechanically attractive but bypasses the agreed GUI start. Download first entangles startup, filters, queue and consent in the first review.
- **Per PR.** Establish the behavior on its parent. Separate characterization and mechanical movement into reviewable commits. Compare the same cases on the PR head, then run the full suite and compile/import checks. Report skips, including display and optional real-file cases. Keep fixture inputs unchanged. Stop and isolate any behavioral difference. Revert the affected slice independently if needed.
- **Promotion.** Recalculate one patch increment from live main in `src/__init__.py`, README and LEDGER per merged PR. Update only the relevant owning contract. Require Windows and Ubuntu checks on each exact head and verify merged main. No versions are reserved here.
- **Reassess after each group.** Twenty-six potential merges carry real release overhead. Combine adjacent moves only when they share one owner and the same failure cases. Drop a proposed move when the existing boundary already meets the agreed criteria. Keep the evidence for that decision in the review.
