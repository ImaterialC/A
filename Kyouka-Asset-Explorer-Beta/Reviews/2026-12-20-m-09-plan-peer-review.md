# Kyouka Asset Explorer Beta — M-09 plan peer review

**Review date:** 2026-12-20
**Reviewed plan:** [2026-12-20-m-09-decomposition-plan.md](https://github.com/ImaterialC/A/blob/9abf6cb6e353cc4c8cc1dc1d9e52c0fb69bd4162/Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md) at `9abf6cb6`
**Code baseline:** [Kyouka-Asset-Explorer-Beta@266ad448](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/266ad448a62965ab39aa3a31ab85f1730578c20d) (`v1.0.122`, UX-04 / PR 177)
**Method:** Direct read of that tree (`src/gui.py`, `src/ui/`, `src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`, `src/dataminer.py`, the cited tests, `ROADMAP.md`, `LEDGER.md`). No suite, native Tk session, or real CDB export was run. This revision supersedes the shorter draft committed as `c25f04e2`.

## Verdict

**Approve the M-09 kickoff with conditions. Do not pre-approve slices 3–26.**

| Question | Second opinion |
| --- | --- |
| Are the GUI / CDB / Dataminer exits sharp enough to gate M-08? | **Sharp enough to start, not sharp enough to close.** The three-way split matches the roadmap and the real dependency direction. The plan already names the right failure modes, but several of them are mechanisms, not just file boundaries. Closeout stays open until those mechanisms have named modules and tests. |
| PR 1 → PR 2 → Checkpoint? | **Keep that order for GUI.** Do not merge those two PRs. Do not start further tab extractions until the checkpoint rejects an app-proxy controller. Allow only the CDB type/base move to overlap, and only after the two `caravan_navi_comment` specs are snapshotted. Keep Dataminer last, and do not split its cancel context across PR 25 and PR 26. |
| Version per refactor PR? | **No. Hold `1.0.122` on mechanical merges.** Disagree with the plan's Promotion bullet. Bump **once** at M-09 closeout, because export provenance embeds `application_version`. Do not reserve numbers. A behavior change or a hotfix cut from live main bumps immediately and the refactor rebases. |

**Approval status:** `APPROVE WITH CONDITIONS` for PR 1, and for PR 2 as the contract experiment. Blanket approval of the later menu is withheld.

## 1. Exit boundaries

The agreed exit — clear responsibility boundaries, not a line count or a PR count — is the right gate before M-08. It is practical only if "named owner" means: a tab's widgets and purely local actions can be exercised with callbacks and no `KyoukaAssetExplorerApp`, while the app keeps cross-tab state, job dispatch, busy/lifecycle, and parent-side commits.

That reading is already met for several surfaces. `src/ui/explorer_tab.py`, `download_right_panel.py`, `glossary_aliases_panel.py`, `metadata_footer.py`, `progress_telemetry.py`, `tray_controller.py`, and `completion_dialog.py` take parents, colors, and callbacks. None of them import `src.gui`. Credit them at the checkpoint. Do not re-extract them. The residue that still fails the test is the tab bodies left in `src/gui.py` (about 11,500 lines), especially Settings, Download orchestration, Delta confirmation, and Metadata query/export.

A smaller `gui.py` that still passes the app into every builder does **not** meet the exit. The plan says this. Keep that sentence as an acceptance rule.

### GUI — one tooltip class, and the scroll hook is narrower than the plan sounds

`HoverTooltip` (`src/gui.py` 483–647) is the right first extract, and the failure mode the plan names is real:

- `_active_tooltips` is one class-level `weakref.WeakSet`.
- `_on_motion` inserts `self` before `widget.after(...)`.
- `_hide` discards, `after_cancel`s, and clears `_pending_text`.
- `_show` returns immediately when `content != self._pending_text`, and again when `winfo_exists()` is false.
- The only production scroll hook is Download's right canvas: `attach_subtree_mousewheel(..., on_scroll=HoverTooltip.hide_all)` at `src/gui.py` 2221–2225. Explorer, the Quick Guide canvas, listboxes, and treeviews do not call `hide_all`.

So PR 1 prevents a **split registry** from letting Download popups escape. It does not, and should not pretend to, fix every scroll-away tooltip. Do not widen PR 1 into wiring `hide_all` onto every scroller.

Other traps the plan understates:

1. **Patch Tk where the class looks it up.** `tests/test_gui_settings_and_presets.py` 93 patches `src.gui.tk.Toplevel` and `src.gui.tk.Label` around a `HoverTooltip` constructed from `src.gui`. After the move, `_show` uses the `tk` binding in `src/ui/tooltips.py`. Re-exporting the class from `src.gui` does not redirect that patch. Update the test. The real-Tk scroll test in `tests/test_scroll_helper.py` 344–353 imports `HoverTooltip` from `src.gui` and calls `_show` directly; a re-export keeps it working, but it never fires a stale `after` callback. Add that test **before** the move: schedule the pending callback, call `hide_all` (and a `<Destroy>` path), invoke the captured lambda, assert no `Toplevel` remains.
2. **Two registries, on purpose.** The class `WeakSet` is not the per-app `WeakKeyDictionary` in `_ensure_tooltip_registry` / `_bind_tooltip_provider` (`src/gui.py` 939–970). Rebinding mutates `existing.text_provider` and returns the same instance. The idempotency check is `tests/test_preset_capabilities_and_ui.py` 3007–3022. Leave the provider registry in the app. Do not "unify" it with the weak set.
3. **The strong reference is the widget attribute.** `__init__` sets `_kyouka_tooltip_instance` on the widget. The class set is weak. Dropping that attribute lets a pending tip vanish from `hide_all` if the `after` callback is the only other strong ref — or, worse, lets a copied class and the original class each believe they own it. Preserve the attribute and assert `src.gui.HoverTooltip is src.ui.tooltips.HoverTooltip` (same for `COLORS`, `DANGER_TOOLTIP_COLORS`, and `is_danger_tooltip`).
4. **G-09 is a flat AST scan, not a closure.** `test_ui_modules_do_not_import_gui_and_no_tuple_pady_on_tk_label` walks `src/ui/*.glob("*.py")` only (`tests/test_preset_capabilities_and_ui.py` 623–650). It sees `Import` / `ImportFrom`, including `TYPE_CHECKING` imports, and rejects a module segment exactly equal to `gui`. It does not recurse, and it does not see `importlib.import_module("src.gui")`. Stay flat for PR 1 and PR 2. Extend the scan before any `src/ui/` subpackage. Import `palette` / `tooltips` as sibling modules (`from .palette import COLORS`). Do not have them import the `src.ui` package, or `__init__.py` will cycle the moment it re-exports them. `src/ui/__init__.py` may re-export them after that, matching the existing panels. The string scan in `tests/test_completion_popup_and_tray.py` covers only the completion dialog and tray; it is not the G-09 guard.
5. **Do not boil the palette.** `explorer_tab.py` still has its own hex defaults (`DEFAULT_EXPLORER_BORDER_COLOR = "#D8CDE9"`, and so on). Callers pass `colors=COLORS`. Moving the dict and sharing the object is the PR. Repainting every literal is a drive-by.

`src.gui` should keep importing the same objects so the 24 constructor sites, and every `from src.gui import HoverTooltip`, stay valid. No wrapper class.

### Converter — right second slice, and the tests do not exist yet

`_build_tab_local_converter` (2845–2933) and `_add_local_files` / `_add_local_folder` / `_clear_local_files` / `_start_local_convert` (10997–11058) are a real local-state boundary:

- `_local_paths` stores `Path` objects. The listbox shows `str(path)` for files and `"[FOLDER] {path}"` for folders. Dedup is `p not in self._local_paths` (path equality, not a normalized key).
- Submit copies `targets = list(self._local_paths)` and `flt = self.local_filter_var.get().strip()`, then `replace()`s `self.settings` with `enable_convert=True`, overwrite mapped to `DownloadMode.REDOWNLOAD` vs `SKIP`, and the six toggles. `literal=False` is hardcoded. Defaults are images/story/text/audio true, spine/video/overwrite false.
- Empty submit is a `messagebox.showinfo` and return. Busy rejection ("Task in Progress") lives in `_run_in_background` (9066), not in the converter. Leave it there.
- There is no GUI test for this tab. `Dataminer.convert_local_files` is covered elsewhere. PR 2's characterization tests are new work, not a net that already holds the behavior.

The controller should return a plain snapshot: ordered paths, trimmed filter, six booleans, overwrite. It may call `filedialog` itself or take injected pickers. It must not receive the app, `RuntimeSettings`, `Dataminer`, or a Tk variable that the worker closes over. The app callback copies settings and dispatches. Clearing the list or flipping a checkbox after submit must not change the in-flight job.

If the pickers move, tests that patch `src.gui.filedialog` or `src.gui.messagebox` will miss them. Patch the module that now calls them. `dataminer.py` stays untouched in this PR.

**Checkpoint, as a stop/go, not a status meeting.** Continue GUI extraction only if all of these are true:

1. The controller is constructed with a parent and callbacks and no `KyoukaAssetExplorerApp`.
2. The submit value contains no Tk objects and no live settings object.
3. `hide_all` on the re-exported class still sees tips created through `src.gui`.
4. G-09 still passes, modules stayed flat, and Windows + Ubuntu ran on the exact head. Display skips are reported, not counted as coverage.

If the controller needs an app proxy, stop and narrow the interface. Do not "just pass `self`" to get PR 3 unblocked.

### Later GUI slices — menu, not a commitment

| Slice | Adjustment |
| --- | --- |
| 3 Quick Guide | The dialog is `src/gui.py` 1382–1545, but `QUICK_GUIDE_SECTIONS` is the tuple at **line 312**, not inside that range. Re-export it from `src.gui` (`tests/test_quick_guide_dialog.py` and `test_gui_localization.py` import it there). The dialog also does `win.after_idle(... _install_control_tooltips ...)`. That callback stays an app hook. Same Tk-patch trap as PR 1 if construction moves to a module with its own `tk` binding. |
| 4 Spine | Not a local form. Step 1 and Step 2 call `_start_download_spine_deps` and `_start_build_skel`. Extract the 6-digit field and hint only if the buttons stay app-owned. Otherwise this smuggles job dispatch into the controller. Demote it. |
| 5 Failed | List and count only. `Dataminer.load_failed_records` and retry stay outside. Good boundary. |
| 6 Log | The 5,000-line trim is inside `_append_log` (11363), which the main-thread queue drain calls. Worker threads must not start touching the widget. Clear's `_busy` lockout and Save stay app policy. Moving "rendering" without the trim, or moving the trim off the drain path, splits the bound. |
| 7–9 Glossary, Manifests, inspect window | Reasonable after the checkpoint. PR 9's "closing or reselecting cannot dispatch another target" is a behavior lock. Confirm a test exists before calling the move mechanical. |
| 14–21 Settings, Metadata, Unity xref, matches, Download controls, preview, Delta | Highest coupling. Download's right panel is already a callback owner; the left side, queue, consent, and Delta modal are not. Leave a dialog in the shell when extraction would only forward every action. Be ready to drop these rather than invent an app proxy to satisfy "each tab". |

### CDB — the plan's warning is right, the silent path is more specific

`DEFAULT_ANCHOR_SPECS` (`src/cdb_anchor_map.py` 1265) is `_PHASE_C2_C3_ANCHOR_SPECS + OPTION_A_ANCHOR_SPECS` (39 = 21 + 18). `_build_master_adapter_anchor_specs` (3177) enriches **only** the phase base, then appends its own `additional` tuple, and validates to the 34-spec adapter registry (`MASTER_ADAPTER_ANCHOR_SPECS`, asserted at `tests/test_cdb_master_adapter.py` 1008). `EXPORT_CATEGORIES` (67–80) is a handwritten 12-tuple. It is not derived from spec order. Category order and "39 specs vs 12 exported categories vs 34 adapter tables" are three different contracts. The plan's review row is the right one.

"Building both from the default would silently change the adapter" is only half the mechanism:

- Naive concatenation of `DEFAULT_ANCHOR_SPECS` with the adapter's `additional` tuple **fails closed**. Both contain `caravan_navi_comment`, and `_validate_unique_anchor_specs` raises `CdbError` at stage `anchor_resolution`.
- The silent change is a merge-by-name, or "enrich `DEFAULT` and drop duplicate names", which keeps the Option A spec and drops the adapter spec.

Those two specs are not interchangeable (`src/cdb_anchor_map.py` 1174 vs 3758):

| Field | Option A (inside the default registry) | Adapter `additional` |
| --- | --- | --- |
| `primary_anchor_text` | `character_name` | `description` |
| `optional` | `True` | default `False` |
| `export_fields` | `("character_name", "description")` | `()` |
| `character_name` anchor keys | 10001, 10003, 10005 | 10001, 10002, 10003 |
| `value_column_anchors` | absent | includes `character_id` |

Before any assembly move, snapshot both objects field-by-field and assert the Option A logical names are absent from `MASTER_ADAPTER_ANCHOR_SPECS` except this intentional second `caravan_navi_comment`. Compare ordered fields against the parent revision. A fresh digest helper can agree with itself and still be wrong.

Further coupling the plan mentions but should be explicit in the PR checklist:

- `src/cdb_master_adapter.py` 38–44 imports `MASTER_ADAPTER_ANCHOR_SPECS`, `TableAnchorSpec`, and the **private** `_canonical_pk_columns` and `_validate_unique_anchor_specs`. Re-export those private names from `cdb_anchor_map` or update the adapter in the same commit. Tests `patch.object(cma, "MASTER_ADAPTER_ANCHOR_SPECS", ...)`. That patch hits the adapter module global. Looking the tuple up through `cdb_anchor_map` at call time makes those patches miss. `alias_catalog.py` lazily imports `DEFAULT_ANCHOR_SPECS` from `cdb_anchor_map`; keep that name.
- The zero-Japanese scan in `tests/test_cdb_anchor_map.py` 383 reads `cam.__file__` only. `tests/test_cdb_master_adapter.py` 550–572 is an explicit path tuple. Neither grows when a new module appears. Extend both in the same PR as the move or green tests miss Japanese text in the new owner.
- The frozen dataclasses are shallow (`column_anchors` is still a mapping). Do not deep-freeze or rebuild mappings as a drive-by. Moving the class changes `__module__`. Re-export the same class object so `isinstance` and `cam.TableAnchorSpec is leaf.TableAnchorSpec` hold. Keep the `CdbError` stage string.
- Resolver, digest, staging, CLI, and export stay put, as the plan says.

### Dataminer — last, and PR 25 must not move workers away from the cancel global

Doing this last is correct. The pipeline function (3311 onward, with the patch check at 3499) coordinates three stages, parent writes, and cleanup. Its nested functions are a bad first cut. Public imports in `src/__init__.py` and `convert_local_files` / retry signatures stay.

The plan's patch warning is accurate and should be treated as a blocking checklist, not a note. Production behavior is `is` identity, not the function's name:

- `_ORIG_INSPECT_BUNDLE_CONTENT_WORKER` / `_ORIG_CONVERT_TARGET_WORKER` are assigned once at import (`src/dataminer.py` 516–517). `_run_thread_convert_worker` (532–537) and the single-worker branch of `_iter_worker_results` (568–574) pass `cancel_event` only when the callable **is** one of those objects. A test double is called as `worker_fn(payload)` without the keyword. Preserving that split is required.
- `_StreamingStagePool.submit` (683–707) takes the in-process UnityPy lock only when `self._worker_fn is` the current global worker or the `_ORIG_*` object, and only for asset-bundle convert payloads. A wrapper with the same `__name__` skips the lock.
- `use_patched_iter = _iter_worker_results is not _DEFAULT_ITER_WORKER_RESULTS` (3499, sentinel at 627) decides whether the streaming path is the one tests fault-inject. Call sites that still look up the **dataminer global** — 2747, 2928, 3236, 3502, 3508, 4284, 4323 — are why `patch("src.dataminer._iter_worker_results")` and `patch("src.dataminer._convert_target_worker")` work today. A re-export that production no longer reads is a false green. The spawn test (`tests/test_pipelined_dataminer.py` 413–438) replaces `src.dataminer._convert_target_worker` with a top-level pickleable function. The pool must still submit that global.

Safe shape when bodies move: module-level names in `src.dataminer` remain what the pipeline reads; `_ORIG_*` and `_DEFAULT_ITER_WORKER_RESULTS` are rebound to those same objects in the same assignment; no default-argument capture; no `from .workers import convert` inside the function that ignores the dataminer global.

**PR 25 vs PR 26 is the split the plan underestimates.** Spawn cancellation is one object, not two:

- `_initialize_process_pool_cancel_event` (234) writes `src.dataminer._PROCESS_POOL_CANCEL_EVENT`.
- Workers call `_get_process_pool_cancel_event` (240, used at 353 and 449), which reads that same global (thread-local override first).
- `ProcessPoolExecutor` pickles the initializer by qualified name. The child imports that module and runs it.

If PR 25 moves the workers into a new module whose getter reads the new module's global, while PR 26 still registers `src.dataminer._initialize_process_pool_cancel_event`, child cancellation becomes a silent no-op. Move the initializer, the global, the getter, and both workers in **one** slice. Pool `submit` / `signal_cancel` / `shutdown` can follow. Until that slice, require the patched fault cases **and** the unpatched streaming test in `test_pipelined_dataminer.py`, plus `test_download_reliability.py`, `test_progress_telemetry.py`, and `test_cdb_acquisition.py`, as the plan says.

**Retry key vs persisted identity is not a cleanup opportunity.** The plan says they differ. The actual difference is easy to "normalize" by mistake:

- `_failed_record_identity` (282–299) prefers `local_path` **or** `raw_path`, and defaults a missing profile to `BundleContentProfile.ALL`. It also includes source, `content_md5`, `manifest_name`, `truth_version`, and `failure_stage`.
- `retry_task_key` (2333–2341) prefers `raw_path` **or** `local_path`, and defaults a missing profile to `active.asset_content_profile`. It does not include those extra identity fields.

Same record, both paths set and different: the queue identity and the retry group key disagree on purpose. Distinct defaults too. Do not fold them into one helper.

Raw success must still survive conversion failure. Profile exclusions and cleanup eligibility stay exact. Workers keep plain payloads and must not grow a Tk or app import; `dataminer.py` itself does not import `src.gui` today, and a worker module that imports the package would break spawn.

## 2. Ordering

**Keep PR 1 (palette + `HoverTooltip`) → PR 2 (Converter snapshot) → GUI checkpoint.**

- PR 1 is the shared primitive every later tab already reaches through `bind_tooltip`. Its bug is class identity, which a tab extraction would not catch.
- Quick Guide first is a safer dialog and a worse experiment: little shared mutable state, and the section data is not even in the cited line range.
- Converter first, without the tooltip move, leaves the new module either importing `src.gui` (G-09 violation) or constructing a second tooltip type.
- Download or Delta first entangles startup, consent, queue, and filters. Correctly rejected.
- CDB first would match the roadmap's "GUI work first" less well. I would still let the **type leaf and the verbatim base tuple** proceed beside PR 2, because they do not touch Tk and the adapter builder stays where it is. I would not let Option A / default assembly or the adapter builder start until the `caravan_navi_comment` snapshot above is in the tree. That is the one change I would make to "no CDB before the checkpoint".
- Dataminer stays last. Fold the cancel-context move into a single worker slice instead of PR 25 then PR 26.

Do not merge PR 1 and PR 2. Different reviewers can hold them, and their revert units differ. After the checkpoint, prefer Failed, Glossary, and Log over Spine. Treat 14–21 as optional. Drop a slice when the existing `src/ui/` owner already meets the exit, and write that down in the review so the gate does not grow back.

Twenty-six merges is real overhead. Combining is allowed only when two moves share one owner and the same failure cases (for example the frozen spec types plus their uniqueness helper). Combining a UI move with a behavior fix is not.

## 3. Version policy

The plan's Promotion section says to recalculate one patch from live main in `src/__init__.py`, README, and `LEDGER.md` on every merged PR, and that no versions are reserved. The lead's preference is to hold `1.0.122` until closeout.

**Hold `1.0.122` for pure internal moves. Disagree with a bump per PR.**

`__version__` in `src/__init__.py` is what README, the CLI, and provenance reports embed (`application_version` in the CDB, unity-text, and parser-lab writers). A patch per mechanical merge would stamp every export from an intermediate refactor as a distinct product release while behavior is supposed to be identical, and it would make the ledger revision a merge counter. The historical 1.0.99–1.0.122 bumps each shipped a user-visible contract. M-09 is explicitly not that. I did not find a separate written rule that every main commit must bump; the per-PR increment is a choice in this plan, and it should be dropped.

**Do bump once, at closeout, when the decomposition is the tree you are willing to call done.** Not "only if a GitHub Release is cut". Anyone running main, and any provenance JSON they export, should be able to tell UX-04's monolith from the post-M-09 module map. One patch (the next number on live main that day — do not reserve it now) plus one ledger paragraph naming the modules that satisfy each exit row. If M-09 is abandoned, do not bump.

Exceptions, no reserved numbers:

- A slice that changes observable behavior, a public signature, or a provenance field is not a refactor PR. Split it or version it on purpose.
- A hotfix from live main during the series takes the next patch immediately. In-flight refactor branches rebase. They do not keep a private version.
- Windows and Ubuntu still run on every exact head. Holding the version is not a reason to skip CI.
- Owning contract pages (the ledger subsystem that gained a module) may be edited in the PR that moves the code. Do not roll the ledger **revision** number until the closeout bump, or `LEDGER.md`'s "current revision" stops meaning a behavior baseline. The roadmap header is still stamped "reviewed baseline 1.0.121 / proposed 1.0.122" while the body says complete through 1.0.122. Fix that at closeout, not in PR 1.

## What PR 1 and PR 2 must show before merge

**PR 1**

- Pending-timer and destroy tests exist on the parent and still pass after the move.
- Old and new imports are the same class and the same palette objects, and `hide_all` from either path clears a tip created from the other.
- Provider rebinding stays idempotent; the per-app weak-key registry stays in the app.
- Danger, contrast, scroll, and G-09 tests patched at the new Tk lookup site.
- No `src.ui` subpackage. No second `HoverTooltip`.

**PR 2**

- Controller tests construct no app and submit a plain snapshot.
- Defaults, duplicate `Path`s, folder label vs stored path, empty submit, filter trim, overwrite mapping, and "clear after dispatch keeps the running inputs".
- `literal=False`, settings copy, and `_run_in_background` remain in the app.
- `dataminer.py` unchanged. G-09 clean.

**Checkpoint record**

Name the modules and tests for the GUI row, including the owners already in `src/ui/` that are accepted as done. Anything still only true because a test patches `src.gui` and would miss a moved call site is an open gate, not a pass.

## Validation limit

This is a source review of the pinned plan and `266ad448`. The plan's claim that Windows and Ubuntu validation passed on that baseline was not re-run here. No native Tk, real game CDB, or full-suite result is claimed.
