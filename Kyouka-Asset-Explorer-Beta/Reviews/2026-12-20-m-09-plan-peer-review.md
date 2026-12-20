# Kyouka Asset Explorer Beta — M-09 Plan Peer Review

**Review date:** 2026-12-20  
**Reviewed plan:** [`2026-12-20-m-09-decomposition-plan.md`](https://github.com/ImaterialC/A/blob/9abf6cb6e353cc4c8cc1dc1d9e52c0fb69bd4162/Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md)  
**Code baseline:** [`ImaterialC/Kyouka-Asset-Explorer-Beta@266ad448a62965ab39aa3a31ab85f1730578c20d`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/266ad448a62965ab39aa3a31ab85f1730578c20d) — `v1.0.122`  
**Review mode:** Read-only source and test inspection through GitHub. No repository files were changed and no local test suite, native Tk session, or real CDB export was executed.

## Executive decision

**Recommendation: approve M-09 as an incremental refactor, with explicit conditions on PR 1 and PR 2; do not treat the remaining 24 proposed slices as pre-approved implementation tasks.** The proposed GUI → CDB → Dataminer boundaries are broadly practical and correctly preserve the application as the owner of cross-tab state, job dispatch, lifecycle, and parent-side pipeline commits.

The proposed opening sequence—**PR 1 (palette + `HoverTooltip`) → PR 2 (Converter controller) → Checkpoint Review**—is the right order. PR 1 validates extraction of a shared UI primitive with global lifecycle behavior; PR 2 tests the harder boundary: local widget/state ownership without borrowing the application object. The checkpoint should be a real stop/go gate, not a ceremonial review.

Three conditions should be treated as non-negotiable:

1. PR 1 must preserve one `HoverTooltip` class object and one class-wide weak set across old and new import paths.
2. PR 2 must emit a plain immutable request snapshot; the app, not the controller, must continue to own settings composition and background dispatch.
3. CDB and Dataminer extractions must preserve their existing registry/worker identities and test patch seams, not merely preserve function names.

For versioning, **hold `1.0.122` throughout behavior-preserving M-09 PRs**. Do not increment the public patch version for every mechanical merge. At M-09 closeout, make one version change only if the project intends to publish a distinct release/checkpoint. Otherwise retain the version until the next user-visible release.

## 1. Are the M-09 exit boundaries sharp and practical?

### GUI: practical boundary, but the tooltip singleton identity must be explicit

The GUI boundary is well chosen: each tab/controller should own its widgets and local interaction; the app should own cross-tab state, background job dispatch, global busy/lifecycle controls, and coordination. Existing modules under `src/ui/` already demonstrate the right pattern: they export explicit widget structures/builders and are aggregated through `src/ui/__init__.py`, while `gui.py` imports those capabilities rather than having them depend back on the app.

The key risk in PR 1 is not palette correctness. It is the **class-wide lifecycle registry** inside `HoverTooltip`:

- `HoverTooltip._active_tooltips` is a `weakref.WeakSet` shared by every tooltip instance.
- `_on_motion`, `_show`, and `_hide` refer directly to `HoverTooltip._active_tooltips`.
- The Download scroll controller receives `on_scroll=HoverTooltip.hide_all`; that callback must hide both pending and visible tooltips.
- `_bind_tooltip_provider` relies on widget attributes (`_kyouka_tooltip_attached`, `_kyouka_tooltip_instance`) and mutates the existing instance's `text_provider` when rebinding. It also maintains a per-app `WeakKeyDictionary`.

If the move leaves a second class definition, creates a wrapper class, or otherwise loads a second module copy, the old and new tooltips can live in different weak sets. Scrolling through one callback will then fail to hide tips registered by the other class. An equal-looking palette copy is also weaker than preserving the same imported object.

**PR 1 acceptance additions:**

- `src.gui.HoverTooltip is src.ui.tooltips.HoverTooltip` and `src.gui.COLORS is src.ui.palette.COLORS`; preserve the existing `DANGER_TOOLTIP_COLORS` and `is_danger_tooltip` imports as aliases too.
- A tooltip created through the old import path is hidden by the `hide_all` callback imported from the new module, and vice versa.
- Test pending timer cancellation on scroll and widget destruction; manually invoke the captured stale callback after `_hide()` and prove it cannot create a popup.
- Verify provider rebinding updates the same widget-attached tooltip instance and remains idempotent.
- Update or retain test patching so Tk is patched where the moved class resolves `tk.Toplevel`/`tk.Label`. Existing tests import the names from `src.gui`, so keep that compatibility surface.
- Perform the planned native Windows hover → scroll → close/reopen smoke test; report display-dependent skips separately.

One additional nuance: the current G-09 test scans `src/ui/*.py` via `glob("*.py")`, not recursively. That is adequate for the proposed **flat** `src/ui/` modules, but it will silently miss any future nested package. Keep the M-09 UI layout flat, or make the guard recursive before adding subpackages. The guard should continue to reject normal and type-only `src.gui` imports.

Relevant evidence: [`HoverTooltip` and palette](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L454-L649), [provider registry and rebinding](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L939-L970), [scroll callback](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L2218-L2225), [G-09 guard](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_preset_capabilities_and_ui.py#L623-L650), [existing tooltip tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_gui_settings_and_presets.py#L89-L116), and [scroll regression coverage](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_scroll_helper.py#L344-L353).

### Converter: a good second slice, provided the controller returns data rather than owning the job

The current Converter is not just a group of widgets. Its state is spread across:

- `self._local_paths`;
- the listbox and Add Files / Add Folder / Clear callbacks;
- the filter `StringVar`;
- six conversion `BooleanVar`s and the overwrite `BooleanVar`;
- `_start_local_convert`, which checks for an empty list, builds a copied `RuntimeSettings`, copies the target list, trims the filter, and only then creates the background task.

That last snapshot boundary is important. The worker closure currently receives a stable `targets` list, a plain filter string, a copied settings object, and `literal=False`. Clearing or changing the GUI after dispatch must not change an already-running job.

I support extracting the widgets, list, and local interaction into `src/ui/local_converter_tab.py`, but I would make the controller's output contract explicit: a **frozen request/snapshot value** containing an ordered tuple of paths, the trimmed filter, the six conversion choices, and overwrite. The controller should not receive or retain `KyoukaAssetExplorerApp`, `RuntimeSettings`, a `Dataminer`, or a worker callback. The app's submit callback should receive only that request, create the effective settings copy, map overwrite to the existing `DownloadMode`, and dispatch `Dataminer.convert_local_files` through `_run_in_background`.

File/folder picker functions can be injected for headless tests, or the component can use `tkinter.filedialog` directly. In either case, do not make the controller call app methods. Preserve current path de-duplication semantics and ordering; resolving paths or normalizing case would be a behavioral change, not a mechanical extraction.

**PR 2 acceptance additions:**

- Instantiate and exercise the controller using a fake parent and callbacks without constructing `KyoukaAssetExplorerApp`.
- Cover defaults, duplicate selection, empty submit, clear, filter trimming, and overwrite mapping.
- Verify that the request captures a tuple/snapshot: clearing the list or changing a checkbox after submit does not mutate the in-flight request.
- Verify that the callback contains no Tk variables/widgets and no application reference.
- Keep the current `Dataminer.convert_local_files(..., literal=False, ...)` contract and leave `src/dataminer.py` untouched in PR 2, as the plan proposes.

Relevant evidence: [Converter widget construction](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L2845-L2933) and [local file/folder/clear/dispatch actions](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/gui.py#L10995-L11058).

### CDB: boundaries are correct; default and adapter registries must remain separate contracts

The plan correctly calls out the highest-risk CDB trap. `DEFAULT_ANCHOR_SPECS` is built from `_PHASE_C2_C3_ANCHOR_SPECS + OPTION_A_ANCHOR_SPECS`. By contrast, the master adapter builder starts from `_PHASE_C2_C3_ANCHOR_SPECS`, enriches/replaces selected base specs, and appends adapter-specific specs. Building the adapter registry from `DEFAULT_ANCHOR_SPECS` would silently pull Option A entries into a different contract.

This separation is observable, not an internal naming preference:

- `tests/test_cdb_anchor_map.py` asserts the default registry's size (39), Option A's size (18), category ordering, and ordered logical names.
- `src/cdb_master_adapter.py` imports `MASTER_ADAPTER_ANCHOR_SPECS`, `TableAnchorSpec`, `_canonical_pk_columns`, `_validate_unique_anchor_specs`, and `resolve_cdb_anchor_map` from `cdb_anchor_map.py`.
- Adapter tests patch `cma.MASTER_ADAPTER_ANCHOR_SPECS` directly. Moving the builder must preserve that patch point or update the test and all real lookup sites together.
- The adapter's anchor specs feed its deterministic contract digest and the derived DB builder, so order and all nested anchor mappings matter.

I agree with the proposed sequence: move the frozen value types first, then the base tuple, then Option A/default assembly, then the adapter builder/registry. Keep the old names re-exported from `cdb_anchor_map.py` as the compatibility surface. The model/validator extraction needs special care: `_validate_unique_anchor_specs` currently raises `CdbError` with a stage value. Do not replace that with a generic `ValueError` or alter the stage/message contract merely to make the new module look more standalone. Also note that `frozen=True` on these dataclasses is shallow; their mapping fields are still mappings. Do not introduce deep-freezing or mapping conversion as part of a no-behavior-change move.

**CDB acceptance additions:**

- Snapshot both registries independently before and after each extraction: ordered logical names, categories, scalar constraints, key columns, export fields, all anchor key tuples/digests, and optionality. Do not compare only `len()` or a digest generated from a newly changed helper.
- Assert `DEFAULT_ANCHOR_SPECS` and `MASTER_ADAPTER_ANCHOR_SPECS` are constructed from their distinct sources and retain their current order/count.
- Preserve compatibility imports from `cdb_anchor_map` and the patch point `cdb_master_adapter.MASTER_ADAPTER_ANCHOR_SPECS`.
- Extend both zero-Japanese-source scans to include every new module that contains anchor data. Otherwise tests can remain green while moved anchor data escapes the scan.
- Keep the existing synthetic decoded-SQLite adapter integration test. No claim of real game-CDB compatibility should be made from that synthetic fixture alone.

Relevant evidence: [spec dataclasses and category definitions](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L75-L165), [default registry assembly](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L1238-L1280), [adapter registry construction](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L3425-L3465), [adapter imports](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_master_adapter.py#L25-L42), [default registry tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_anchor_map.py#L383-L407), and [adapter source scan / adapter contract tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_master_adapter.py#L546-L565).

### Dataminer: correct to do last; the current plan should elevate lookup identity and monkeypatch seams

The three broad responsibilities are sensible: local preparation, retry/failure handling, and worker/pool execution. The plan is also right to keep `_run_pipeline` coordination, target routing, parent-side persistence/commits, and terminal cleanup together until the helper boundaries are proven.

The main underestimation is that the current pipeline has **identity-based runtime behavior** and tests which patch names in `src.dataminer`:

- `_ORIG_INSPECT_BUNDLE_CONTENT_WORKER` and `_ORIG_CONVERT_TARGET_WORKER` are captured object references. `_run_thread_convert_worker` and `_iter_worker_results` compare workers with those sentinels to decide whether to pass cancellation context.
- `_StreamingStagePool.submit` compares worker objects by identity to decide whether it must acquire the in-process UnityPy lock. Re-exporting a wrapper with the same name is not equivalent.
- `_run_pipeline` detects a patched iterator using `_iter_worker_results is not _DEFAULT_ITER_WORKER_RESULTS`.
- The pipeline resolves `_StreamingStagePool`, `_inspect_bundle_content_worker`, and `_convert_target_worker` through `src.dataminer` module globals. Tests patch those names, including a fake inspection pool that classifies a submitted worker with `worker_fn is _inspect_bundle_content_worker`.
- Spawn-based workers must remain top-level and importable by a child interpreter. Moving a worker changes its `__module__`/pickle import path even when `src.dataminer` continues to re-export the name.

Consequently, the Dataminer extraction cannot be reviewed as a set of file moves alone. It needs a lookup-site map: for each worker, iterator, pool, persistence helper, and runtime-state path, record (a) where production code looks it up, (b) where tests patch it, and (c) what a spawned process imports. Keep `src.dataminer` as the compatibility façade. Either preserve the exact lookup aliases and their identity semantics or move the lookup and patch sites together in the same PR. A stale compatibility alias that tests patch but production code no longer reads is a false-green trap.

**Dataminer acceptance additions:**

- Add a compact audit table of all identity sentinels and monkeypatch seams before PR 22; update it per extracted module.
- Keep worker callables top-level and prove a real `spawn` child can import and execute them after the move.
- Preserve cancellation propagation, UnityPy locking, bounded submission/backpressure, thread fallback, broken-pool degradation, and pool shutdown semantics.
- Keep DB writes, failure-store flushes, cache/index commits, and terminal cleanup in the parent/coordinator. Workers receive plain/pickleable payloads and return plain results; they do not gain Tk or app access.
- Retain fault-injection tests for both patched and unpatched execution paths. A green test that patches an unused alias is not sufficient.
- Keep raw files when conversion/inspection fails, and preserve the existing distinct retry key versus persisted failure identity contracts.

Relevant evidence: [original worker sentinels and iterator behavior](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L500-L585), [pool spawn/identity/lock lifecycle](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L655-L716), [iterator identity check and pool creation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/dataminer.py#L3478-L3508), [test patching the pool and inspecting worker identity](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_pipelined_dataminer.py#L970-L1010), [worker pickle/pipeline test](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_pipelined_dataminer.py#L1030-L1120), and [public package exports](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/__init__.py#L1-L19).

## 2. Is PR 1 → PR 2 → Checkpoint the right ordering?

**Yes. Keep it.**

PR 1 is a focused extraction with a high-value shared behavior test. It exercises imports, widget-attached state, cancellation, and scroll lifecycle without changing tab ownership. PR 2 is the first meaningful proof that the project can create a useful UI controller without making it a disguised application proxy. It is therefore a better second slice than starting with a larger tab or another dialog.

At the checkpoint, require all of the following before approving further GUI extraction:

1. A tab controller can be built and exercised with parent + explicit callbacks only; it has no `app`/`controller` back-reference to `KyoukaAssetExplorerApp`.
2. Local UI state stays in the component; cross-tab state, settings authority, jobs, event queues, busy state, and shutdown remain app-owned.
3. The boundary API has an explicit input/output value contract. UI callbacks do not pass Tk objects or mutable app settings to workers.
4. The G-09 import guard covers every new module and all direct/type-only imports. Keep flat modules until the guard is recursive.
5. Focused tests, full suite, compile/import checks, and exact-head Windows + Ubuntu CI are reported for the candidate commits. Native Tk display skips must be visible rather than silently counted as coverage.

I would not move CDB ahead of the checkpoint. CDB is independent and could technically be done at any point, but keeping the first two GUI PRs together gives reviewers one coherent architecture experiment before a separate registry-only effort. After the checkpoint, the CDB interlude is a reasonable next workstream. Dataminer should remain last.

For the later proposed PRs, treat the 26 numbered slices as **candidate review boundaries**, not a commitment to 26 merges. The plan's own rule—combine adjacent moves only when they share an owner and the same failure cases—is sound. Reassess after PR 2 and again after the CDB registry snapshots. Do not combine a UI extraction with a behavior change merely to reduce PR count; conversely, do not force a micro-PR when two adjacent declarative data moves have identical validation and rollback boundaries.

## 3. Version policy

The application version is currently authoritative in `src/__init__.py` (`1.0.122`); README and the root technical ledger are aligned to that value. The M-09 roadmap describes behavior-preserving decomposition and an exit condition based on boundaries, not a sequence of public releases.

Bumping `1.0.123`, `1.0.124`, and so on for every pure extraction would imply a succession of patch releases despite no intended user-visible behavior change. It also increases the chance that `src/__init__.py`, README, and ledger revision drift apart, while making the patch number a count of merge activity rather than a product compatibility marker.

Recommendation:

- Keep `__version__`, README, and ledger at `1.0.122` for all M-09 refactor-only PRs.
- At M-09 closeout, make **one** coordinated bump (for example, `1.0.123`) only if the owner intends to publish/tag the completed milestone as a distinct release.
- If closeout is only an internal architecture checkpoint and no release artifact is published, do not bump at closeout either; carry `1.0.122` until the next user-visible release.
- Any PR that includes an intentional behavior fix or feature should be split from the mechanical refactor, or explicitly reclassified and versioned according to the project's release policy.

This recommendation is consistent with treating `src/__init__.py` as authoritative and with the roadmap's explicit M-09 goal of preserving established behavior. I did not find a documented rule requiring one public patch increment for every merged PR; the proposed per-PR increment should therefore be treated as a plan choice, not an existing locked policy.

Relevant evidence: [`__version__`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/__init__.py#L1-L3), [README version](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/README.md#L1-L8), [ledger authority/revision](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/LEDGER.md#L1-L26), [M-09/M-08 ordering and exit](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/ROADMAP.md).

## Final verdict / decision record

| Question | Second opinion |
|---|---|
| Are GUI / CDB / Dataminer boundaries practical? | **Yes, with clarifications.** Make identity, callback/value contracts, registry provenance, and process lookup sites explicit acceptance criteria. |
| Is PR 1 → PR 2 → Checkpoint correct? | **Yes. Keep the order.** Do not start the remaining GUI slices until the Converter controller proves it does not need an app proxy. |
| Should the whole 26-PR sequence be locked now? | **No.** Keep later slices provisional and reassess at checkpoints; preserve separate review boundaries for high-risk CDB and Dataminer contracts. |
| Version policy? | **Freeze `1.0.122` during pure refactors.** One closeout bump only if publishing a distinct milestone release; otherwise defer. |

**Approval status:** `APPROVE WITH CONDITIONS` for M-09 kickoff and PR 1. PR 2 is approved as the next experiment subject to the immutable request boundary above. Do not grant blanket approval to later Dataminer extractions until the worker identity / patch lookup / spawn import map is documented.

**Validation limitation:** This is a pinned-source review, not a test execution report. The plan states that Windows and Ubuntu validation passed on the baseline, but those Actions runs were not independently rerun as part of this review. No native Tk, real game CDB, or full test-suite result is claimed here.