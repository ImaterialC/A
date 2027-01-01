# Misora-Editor v1.6.9 — Segment 04 Desktop Core / Search Audit

- Target: `ImaterialC/Misora-Editor` `main` at `8ced16c5a67a0bab8b144685a136009941e8a8e9`.
- Scope: the nine requested kernel, dialog, and mixin files.
- Evidence: **SOURCE-OBSERVED** throughout. No `PROVEN-IN-SANDBOX` claim is made: this run inspected the pinned canonical sources through GitHub; the requested Windows/Tk runtime probes were not executed.
- Severity: P0 none; P1 and P2 denote impact if the described failure condition occurs.

## 1. BUG (P0/P1/P2)

### P1 — Bulk-file Undo/Redo overwrites post-operation disk edits without a divergence check

**SOURCE-OBSERVED** — `ui/kernels/undo_kernel.py:959-1049`, `_apply_bulk_file_delta`; `ui/kernels/undo_kernel.py:130-161`, `_confirm_closed_files_for_op`; `ui/kernels/replace_kernel.py:945-1044`, `_refresh_replaced_files`.

`BulkFileDelta` stores the before/after text or bundle-backup paths, but `_apply_bulk_file_delta` checks only the glossary/XU003 guard before replay. For bundles it calls `_restore_bundle_atomic(src_bak, fp)` directly; for text it writes `old_tx`/`new_tx` with `write_atomic_utf8`. It does not compare the live file against the Replace-All post-image (Undo) or pre-image (Redo) before replacing it. `_confirm_closed_files_for_op` only asks whether to touch closed files; open tabs are not protected either. Therefore an external edit made after Replace All can be silently replaced by Undo/Redo. The all-or-nothing rollback path also restores the opposite Replace-All snapshot, not a capture of the actual live file immediately before the history operation, so it cannot preserve such intervening edits.

**Fix direction:** store a SHA-256 (or exact text) for each side of every `BulkFileDelta`; verify the current disk image matches the expected side for the requested direction before the first write. Abort the whole operation on any mismatch. If rollback itself fails, propagate that status to the outer undo/redo coordinator rather than leaving the operation retryable as though rollback succeeded (see the next finding).

### P2 — Undo/Redo can restore the history entry after its failing delta has already mutated the document

**SOURCE-OBSERVED** — `ui/kernels/undo_kernel.py:272-300`, `on_undo`; `ui/kernels/undo_kernel.py:354-382`, `on_redo`; `ui/kernels/undo_kernel.py:671-742`, `_apply_document_records_delta`; `ui/kernels/undo_kernel.py:804-907`, `_apply_box_structural_delta`; `ui/kernels/undo_kernel.py:1056-1098`, `_apply_bulk_file_delta`.

The outer loops append a delta to `applied_deltas` only after `_apply_delta` returns. If the current delta mutates state and then raises, it is not in that list; when the list is empty, the coordinator immediately calls `_restore_failed_undo_op` and treats `rollback_ok` as true. This is not safe for all appliers:

- `_apply_document_records_delta` clears `_widget_owners` and replaces/rebuilds records. Its local rollback covers only the record assignment/rebuild `try`; the lock/JP-map updates and `sync_manager.unregister_jp_keys` / `register_jp_key` calls occur after that block. An exception in those callbacks leaves the new document state installed and the widget owners cleared, while the outer coordinator restores the history entry without reversing this delta.
- `_apply_box_structural_delta` similarly protects the core insert/delete and metadata mutation, but its `sync_manager` calls and subsequent open-document metadata updates are outside the protected `try`. A callback failure after the structural mutation leaves the delta half-applied and invisible to `applied_deltas`.
- `_apply_bulk_file_delta` reports an incomplete disk/cache rollback and raises when rollback fails. The outer loop cannot distinguish that case from a delta that failed before any mutation; with no previously returned deltas it puts the operation back on the stack and can report that the batch was rolled back/restored.

**Fix direction:** make each applier transactional through all registry/cache/UI side effects, or return a structured outcome that says whether the failing delta mutated state and whether its rollback completed. Do not restore an operation to the retryable stack after an unverified partial rollback. Snapshot and restore `_widget_owners` on every failure path that clears or invalidates them.

### P2 — Plain-text and v2-script Save has no external-disk conflict preflight

**SOURCE-OBSERVED** — `ui/kernels/persistence_kernel.py:418-435`, `on_save`; `ui/kernels/persistence_kernel.py:498-512`, `_persist_document_core`; `ui/kernels/persistence_kernel.py:540-563` and `620-637`, text/v2 save branches; `ui/kernels/document_io_kernel.py:1369-1430`, `_check_external_bundle_conflict_before_save`.

`_persist_document_core` runs `_check_external_bundle_conflict_before_save` only when `bundle` is true. The plain-text and v2-script branches serialize the in-memory content and call `write_atomic_encoded` / `write_atomic_utf8` without comparing the live file to `entry['saved_text']` or a source fingerprint. `_handle_stale_disk_diverged_before_save` only handles a flag that has already been set; it does not detect an outside edit itself. The existing backup is useful recovery material, but the user receives no conflict prompt and the external version is overwritten silently. This affects active `on_save` and inactive `_save_document_entry` saves through the same core.

**Fix direction:** retain a source fingerprint for text/v2 files at open/save and perform a compare-before-write check, with the same explicit Reload / Overwrite / Cancel decision used for bundles. Use a conditional write or a lock if the check/write race must also be closed.

### P2 — Raw-edit text can be silently discarded by Save Project, and entry ignores a failed widget flush

**SOURCE-OBSERVED** — `ui/kernels/box_clipboard_raw_kernel.py:19-31`, `on_enter_raw_edit_mode`; `ui/kernels/persistence_kernel.py:853-863`, `_has_pending_reload_edits`; `ui/kernels/persistence_kernel.py:1206-1215`, `save_project`; `ui/kernels/persistence_kernel.py:1132-1154`, `on_save_project`.

`on_enter_raw_edit_mode` calls `_flush_active_widget()` but ignores its boolean result, then populates the raw editor from `current_doc.to_v2_text()`. If the active widget commit fails, Raw Commands still opens from the stale model and a subsequent Apply can replace the failed-to-flush edit. Separately, `save_project` flushes normal widgets and then unconditionally calls `_exit_raw_edit_mode(refresh=False)`. It does not call `_has_pending_reload_edits`, even though that helper explicitly detects divergence between `txt_raw` and `doc.to_v2_text()`. Saving a `.misora` project while Raw Commands has unapplied edits therefore exits raw mode and discards that buffer without an Apply / Discard / Cancel decision.

**Fix direction:** abort entry when `_flush_active_widget()` returns false. Before any operation that exits Raw Commands, detect a dirty raw buffer and require Apply / Discard / Cancel; at minimum, Save Project must not silently discard it.

### P2 — Dialogue render recovery stamps ownership even when the widget may be empty or partial

**SOURCE-OBSERVED** — `ui/kernels/document_io_kernel.py:851-881`, `_update_views`; `ui/kernels/persistence_kernel.py:140-162`, `_widget_owner_matches`; `ui/kernels/persistence_kernel.py:393-410`, `_sync_active_doc_from_widgets`.

In the page-view render path, `_update_views` deletes `txt_dialogue`, inserts the current box text, and only then stamps its owner. But if an exception occurs after the delete and before a successful insert, the `except` handler still configures the widget and stamps the expected active owner. `_sync_active_doc_from_widgets` later trusts that owner and commits the widget whenever its text differs from the model. A failed render can therefore turn an empty/partial view into an apparently authoritative editor and overwrite the model on the next save/flush.

**Fix direction:** only stamp after verifying the rendered widget content equals `box.clean_text`; on failure clear the dialogue owner or restore the prior widget/model snapshot. The exception path must not confer ownership merely because the widget still exists.

### P2 — Raw Apply and Box Cut mutate before their undo record is safely committed

**SOURCE-OBSERVED** — `ui/kernels/box_clipboard_raw_kernel.py:130-227`, `on_apply_raw_commands`; `ui/kernels/box_clipboard_raw_kernel.py:704-775`, `on_box_cut`.

`on_apply_raw_commands` does capture old records and metadata, but after assigning `current_doc.records` and rebuilding boxes it performs registry unregistration, lock/JP-key remapping, and `undo_journal.record` without a surrounding checkpoint/rollback handler. An exception in those steps leaves the candidate installed without a corresponding undo delta or the later dirty-state/view updates. `on_box_cut` has the same ordering problem: it deletes boxes and removes UID metadata, calls `sync_manager.unregister_jp_keys`, and only then records `BoxStructuralDelta`; an exception in the registry call or journal record leaves the cut in place without a usable undo entry.

**Fix direction:** wrap each whole operation (model mutation, metadata/registry changes, and journal record) in one document checkpoint plus undo batch. On any exception, restore the AST, lock/JP maps, modified UID sets, selection and sync-manager registrations before returning.

### P2 — Replace All text writes retain a final check/write TOCTOU window

**SOURCE-OBSERVED** — `ui/kernels/replace_kernel.py:767-945`, `_write_replace_all`, especially `918-934`.

The saved-file scan and the per-file write path revalidate snapshots and hash the text file immediately before writing. However, after the last `compute_file_fingerprint(fpath).sha256 != expected` check, the code calls `write_atomic_utf8` separately; that writer is not passed an expected hash and does not make the comparison conditional. Another process can modify the file in the interval and have its update replaced. The bundle path does pass `expected_source_sha256` to the bundle writer, so this residual race is specific to the text/v2 write branch.

**Fix direction:** use a compare-and-swap/conditional atomic writer, or coordinate the final check and replace under a lock shared with all writers. Keep the current preflight checks; they narrow but do not eliminate this final race.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OVERENG — Runtime signature negotiation around the background-search call

**SOURCE-OBSERVED** — `ui/mixins/search_replace.py:360-399`, `on_start_search`.

`on_start_search` introspects the bound `_run_background_search` callable, separately inspects a mock's `side_effect`, then branches across positional arity, `*args`, `**kwargs`, and fallback invocation shapes. The production worker has one known internal contract. Supporting multiple historical/mock signatures in the runtime controller adds branching and a broad exception fallback that can conceal a broken test double or future signature drift.

**Suggestion:** give `_run_background_search` one stable keyword-only contract and make test doubles implement that contract. Keep compatibility adaptation at the test boundary rather than in the production search start path.

## 3. OPINI / KRITIK / SARAN (OPINION)

### Separate-destination Inject and the source dirty checkpoint should be named as different concepts

**SOURCE-OBSERVED** — `ui/kernels/document_io_kernel.py:1584-1604` and `1650-1694`, `_inject_document_entry`.

The destination branch explicitly preserves the source fingerprint because the source file is untouched, but after writing the destination it sets the source entry's `dirty` flag false, clears active `is_dirty`, records a saved checkpoint for `cur_p`, and calls `undo_journal.mark_saved(str(cur_p))`. That may be the intended workflow meaning ('the translation has been persisted to the destination'), but it is not the same as 'the source path has been saved'. Consider tracking a destination/injected checkpoint separately or making the status text explicit that the source file remains unchanged. This avoids users interpreting the clean marker as proof that the original source bundle now contains the translation.

### Areas that looked sound in source review

The four-scope Replace All design has useful safeguards: it snapshots open documents, isolates worker-side document copies, revalidates snapshots before writing, and refreshes affected open caches after writes. `_replace_box_preserving_segments` applies substitutions within each segment and skips a match that exists only across a segment boundary (`ui/kernels/replace_kernel.py:15-89`). `_select_result_index` disables live preview before jumping to a result (`ui/mixins/search_replace.py:767-885`). `on_reload` also checks unapplied Raw Commands text before offering to discard/reload (`ui/kernels/persistence_kernel.py:853-905`). I found no source-level defect in those specific behaviors during this pass.

### Coverage boundary

No P0 issue was identified. No Windows display, Tk event-loop, Win32 DnD, or UnityPy-backed execution was performed; therefore none of the above findings should be read as runtime-reproduced. The findings are tied to the pinned source and to the failure conditions described in each item.