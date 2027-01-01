# Blind adversarial audit — Segment 06

- **Source:** `ImaterialC/Misora-Editor`
- **Audited ref:** `main` at `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Scope:** MTL dialogue drawer/helpers, XUAT cache and import/cleanup UI, and Glossary clipboard/review/apply hosts.
- **Method:** canonical files fetched directly at the pinned commit. No UnityPy or Windows display was used. This pass did **not** execute the Tk/async paths in a runtime sandbox; all findings are therefore **SOURCE-OBSERVED**, not PROVEN-IN-SANDBOX.

## 1. BUG (P0/P1/P2)

**No P0/P1 defect established. Three P2 findings are source-observed.**

### P2 — Dialogue drawer drafts are lost on navigation and can be overwritten by manual requests — SOURCE-OBSERVED

The dialogue drawer creates one editable `tk.Text` scratchpad per engine (`ui/mixins/mtl_drawer.py:695-758`, `_rebuild_mtl_drawer_cards()`). The card stores provider provenance, but no per-document/per-box draft map. When the active box context changes, `_refresh_mtl_drawer_box()` disarms the current work and calls `reset_external()` on every external card (`ui/mixins/mtl_drawer.py:847-868`). `reset_external()` restores a provider cache hit or deletes the widget contents and clears the provider fields (`ui/mtl_drawer_helpers.py:330-343`). A hand-edited, unapplied draft for the previous box is therefore silently discarded on navigation; unlike provider invalidation, this path has no preservation branch.

There is a second overwrite path in the same scratchpad lifecycle. `accept_result()` protects only requests registered in `_mtl_auto_requests`; for a manual card refresh it returns `True` immediately (`ui/mtl_drawer_helpers.py:293-307`). The scratchpad is editable while the request is in flight (`ui/mixins/mtl_drawer.py:695-716`), and the success handler unconditionally deletes and replaces its contents (`ui/mixins/mtl_drawer.py:1237-1244`). Thus text typed after a manual refresh begins can be silently overwritten by the late provider result. The existing auto path's non-empty check does not cover that manual path.

**Impact:** translator-authored text can disappear without an Apply action, conflict prompt, or recoverable per-box draft. Keep drafts keyed by the stable document/box context and compare the scratchpad against its dispatch-time value before accepting any late result.

### P2 — MTL single-result Apply paths are not failure-atomic across Undo recording — SOURCE-OBSERVED

Three MTL apply paths mutate the story AST before recording the Undo delta, but do not restore the AST if `undo_journal.record()` raises:

- Dialogue card Apply: `ui/kernels/mtl_host_kernel.py:408-429`, `_on_mtl_drawer_apply_engine()`.
- All Script Apply Selected: `ui/kernels/mtl_host_kernel.py:543-568`, `_on_mtl_all_script_apply_selected()`.
- F8 result application: `ui/kernels/mtl_host_kernel.py:1135-1176`, `_poll_mtl_queue()`. The outer queue exception handler only logs at lines 1214-1215; it does not restore the previous box.

In all three cases, the dirty/modified bookkeeping follows the Undo record. If recording fails after `inject_box()` succeeds, the in-memory document can contain the new text without an Undo entry and without being marked dirty. The batch dialog already demonstrates the safer pattern: `ui/dialogs/mtl_batch_dialog.py:451-492` rolls the box back when recording its delta fails. The Glossary apply path also snapshots and restores document and journal state (`ui/kernels/glossary_host_kernel.py:869-987`).

**Impact:** a journal exception can leave an untracked in-memory edit that may be lost on close. Route all three paths through one mutate-record-or-rollback helper, or add equivalent rollback around each `record()`.

### P2 — Superseding an XUAT build silently drops joined callback waiters — SOURCE-OBSERVED

The live-auto scheduler joins an already-running XUAT scan by appending its `ready` closure to `_xuat_index_callbacks` (`ui/mtl_drawer_helpers.py:406-409`). But `_supersede_xuat_build()` clears that entire list, then retrieves and invokes only the single `_xuat_on_superseded` callback (`ui/kernels/xuat_host_kernel.py:244-260`). The joined `ready` callback is not registered as that singleton. A later refresh (for example, an explicit XUAT refresh while the navigation-triggered scan is running) therefore drops the auto waiter without notifying it or transferring it to the replacement build.

The scheduler's timer has already fired, so it does not retry until another navigation/schedule event. The result is a silent missed live-auto translation for the current box, even though the replacement XUAT scan may complete successfully.

**Impact:** optional auto-translation becomes timing-dependent and can remain idle after a scan supersession. On supersession, fan out a terminal result to every registered waiter (or give each waiter a cancellable registration token and explicitly detach it).

### Probe disposition

The requested queue/cache/clipboard scenarios were traced through their canonical source paths, but no dynamic Tk or worker-thread sandbox was executed in this pass. In particular, the scratchpad loss, injected Undo-record failure, and callback-supersession cases above are source-derived failure paths, not runtime reproductions. No finding is labeled PROVEN-IN-SANDBOX.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **MEDIUM — XUAT provenance policy is repeated across several near-parallel validators — SOURCE-OBSERVED.** `usable()`, `external_miss_decision()`, `cached_external()`, `all_result_valid()`, and `external_card_valid()` each encode overlapping parts of the same cache/source/provenance contract (`ui/xuat_cache.py:265-398`), while invalidation repeats the policy for drawer and All Script state (`ui/xuat_cache.py:400-553`). The distinctions are currently meaningful (cached provider output, explicit manual override, and user-edited scratchpad are not interchangeable), but the contract is spread across multiple predicates. A single typed decision/provenance validator with explicit modes would reduce drift without collapsing those cases.

- **MEDIUM — `xuat_cache.py` mixes cache policy, async orchestration, and multiple Tk dialogs — SOURCE-OBSERVED.** The module owns cache validity/invalidation (`ui/xuat_cache.py:265-553`), file viewing and scan-report UI (`ui/xuat_cache.py:683-891`), conflict-review widgets (`ui/xuat_cache.py:930-1073`), and refresh/callback orchestration (`ui/xuat_cache.py:1112-1281`). This makes a core cache-policy change difficult to review without also reasoning about Tk lifecycle and modal-grab behavior. Keep the current public façade, but move pure provenance decisions and dialog presentation into separate modules.

- **LOW — Batch translation imports private orchestration helpers from another dialog module — SOURCE-OBSERVED.** `ui/dialogs/mtl_batch_dialog.py:21-28` imports private helpers such as `_prepare_sources`, `_resolve_mtl_engine`, and path/hash resolvers from `mtl_assistant_dialog.py`. The shared behavior is valid, but a dialog-to-dialog dependency makes refactoring either dialog risky. Move source preparation and identity resolution into a small MTL service/helper module, leaving dialogs as consumers.

- **LOW — The Glossary host kernel owns the generic ordinary-script paste pipeline — SOURCE-OBSERVED.** `_show_paste_preview_and_apply()` routes both ordinary and Glossary envelopes, parses CSIF, applies XU003 checks, and handles Box 0 metadata plus ordinary dialogue mutation (`ui/kernels/glossary_host_kernel.py:1001-1144`, `1145-1444`). The Glossary-specific routing belongs here; the general script-paste/apply path is broader than the module name and complicates independent testing. Consider extracting ordinary script paste orchestration while keeping the Glossary session gates at the host boundary.

## 3. OPINI / KRITIK / SARAN (OPINION)

- **Strong stale-result discipline in the MTL request paths — SOURCE-OBSERVED.** The assistant transaction increments provider revisions and invalidates only affected engine requests/cache state (`ui/dialogs/mtl_assistant_dialog.py:226-335)). Drawer result application checks provider revision, document/path/box identity, source hash, request sequence, and XUAT miss provenance before publishing (`ui/mixins/mtl_drawer.py:1088-1118`, `1205-1227`). The batch dialog separately checks object identity and normalized path, resolves boxes by UID, and protects against stale source text (`ui/dialogs/mtl_batch_dialog.py:124-139`, `380-435`). Preserve these guards when consolidating code.

- **XUAT's three-category gating is conservative in the right places — SOURCE-OBSERVED.** A usable snapshot must be complete, non-loading, in a ready state, and match current source settings/candidates (`ui/xuat_cache.py:265-285`). External fallthrough is authorized only for a clean verified miss (`ui/xuat_cache.py:288-297`), and cached translations are rejected when their recorded revision/provenance no longer matches (`ui/xuat_cache.py:315-340`). The read-only review state for problematic matches is also explicit (`ui/xuat_cache.py:930-965`). Avoid weakening these checks to make manual refresh paths more convenient.

- **Cleanup preview isolation is implemented cleanly — SOURCE-OBSERVED.** The cleanup dialog snapshots the document, applied-import records, roots, and index reference before starting its worker (`ui/dialogs/xuat_cleanup_dialog.py:567-574`); the worker consumes those plain-Python snapshots (`ui/dialogs/xuat_cleanup_dialog.py:580-659`). Queue completion updates only the cleanup dialog's own index/analysis rather than publishing an active host cache (`ui/dialogs/xuat_cleanup_dialog.py:680-710`). The source-fingerprint handoff into `execute_cleanup()` is also visible at the commit boundary (`ui/dialogs/xuat_cleanup_dialog.py:945-960`). Keep this isolation; address stale story-snapshot UX separately if cleanup is expected to follow a story changed while the dialog remains open.

- **Glossary's publication and apply barriers are unusually thorough — SOURCE-OBSERVED.** After clipboard publication, the host revalidates the active document, lifetime, configuration epoch, store identity, generation identity, raw-edit mode, and live target snapshots before publishing the session (`ui/kernels/glossary_host_kernel.py:617-661`). Paste verification is repeated after review and before commit (`ui/kernels/glossary_host_kernel.py:815-836`), and the apply transaction snapshots records, dirty flags, modified UIDs, and Undo stacks before staging/commit with rollback on failure (`ui/kernels/glossary_host_kernel.py:869-987`). The XU003 guards are also placed on both save and ordinary-paste ingress paths (`ui/kernels/glossary_host_kernel.py:352-399`, `1061-1086`). Keep these boundaries explicit; they are a good model for the weaker MTL Apply paths above.

- **Drawer pin/reorder behavior is appropriately conservative — SOURCE-OBSERVED.** Pinned and unpinned engines remain in stable groups and can be reordered only within their group (`ui/mtl_drawer_helpers.py:50-92`); card frames are reordered in place so the Text widgets and their local edit history survive a visual reorder (`ui/mtl_drawer_helpers.py:94-125`). Paid-engine pinning requires an explicit quota warning (`ui/mtl_drawer_helpers.py:171-195`). This is a useful UX invariant; keep reordering separate from engine enable/disable or draft lifecycle changes.
