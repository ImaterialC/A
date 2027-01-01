# Wave 4 Implementation Plan — Desktop Core Kernels: Doc I/O, Persistence, Undo, Replace & Raw/Clipboard (`Seg 04`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Shared Integration Branch:** `fix/v1610-v169-audit-remediation` (stacks directly on top of Wave 3 commit)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Source Ledger:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md` (Segment 04)
- **Scope:** ALL 23 deduplicated bugs in Segment 04 (`S04-B01..B23`) — isolated in its own wave because this is the desktop editor's primary transaction state machine.
- **Execution Discipline:** Coding + in-memory `compile()` + 1 local commit on `fix/v1610-v169-audit-remediation`. **ZERO** full Tier-2 runs, **ZERO** N-4 regeneration, **ZERO** push/PR.

---

## 0. Mandatory Guardrails & Agent Traps

1. **Zero Module-Scope `import misora` in `ui/**` (`tests/test_architecture_guard.py`):** All host references inside `ui/kernels/*.py` MUST continue going through `ui.legacy_seam.legacy_host`.
2. **Preserve `DEC-18` & `DEC-21` Precedence:** `stale_disk_diverged` (`DEC-21`) MUST still evaluate before `DEC-18` external-conflict fingerprint checks on save.
3. **Preserve `BoxEditDelta` / `DocumentRecordsDelta` / `BulkFileDelta` Serialization & Existing Test Contracts:** When adding fields to `BulkFileDelta` (`core/undo_journal.py`) for before/after SHA-256 divergence checks (`S04-B01`), make all new fields optional with defaults (`None` / `{}`) so every existing caller and test in `tests/test_bugfix_w1b_replace_undo_save_kernel.py` stays 100% compatible.

---

## 1. Authorized File Allowlist (Wave 4)

`core/undo_journal.py` (optional defaulted SHA fields on `BulkFileDelta` only), `ui/kernels/undo_kernel.py`, `ui/kernels/document_io_kernel.py`, `ui/kernels/persistence_kernel.py`, `ui/kernels/replace_kernel.py`, `ui/kernels/box_clipboard_raw_kernel.py`, `ui/replace_prescan_dialog.py`, plus lean regression additions in `tests/test_bugfix_w1b_replace_undo_save_kernel.py` & `tests/test_stab_w1_11_bundle_external_fingerprint.py`.

---

## 2. Surgical Implementation Specs

### Task W4-1 — Undo/Redo Atomicity & Bulk-File Disk-Divergence Protection (`S04-B01`, `S04-B02`, `S04-B21`, `S04-B22`)
1. **`core/undo_journal.py` + `ui/kernels/replace_kernel.py` + `ui/kernels/undo_kernel.py` (`S04-B01`):**
   - Add optional defaulted `file_sha256_before: Dict[str, str] = field(default_factory=dict)` and `file_sha256_after: Dict[str, str] = field(default_factory=dict)` on `BulkFileDelta`, populated by `replace_kernel._write_replace_all` for every written text/bundle file.
   - In `_apply_bulk_file_delta` (`undo_kernel.py:959-1049`): BEFORE writing the first file, verify every target file's live disk SHA-256 matches the expected side (`file_sha256_after` on Undo, `file_sha256_before` on Redo) when recorded. On ANY mismatch, abort the entire bulk Undo/Redo cleanly with a clear error message and zero disk writes!
   - Snapshot pre-operation live bytes before modifying any file so a mid-loop write failure restores the actual pre-op live bytes rather than the opposite Replace-All snapshot.
2. **`ui/kernels/undo_kernel.py` (`S04-B02`, `S04-B21`, `S04-B22`):**
   - Make `_apply_document_records_delta` (`L671-755`), `_apply_box_structural_delta` (`L806-941`), and `_apply_box_snapshot_replace_delta` (`L758-803`) **fully transactional across all post-mutation side effects**: snapshot `(records, removed_records, locked_uids, jp_by_uid, modified_uids, selected_boxes, anchor/shift state, _widget_owners, open_documents metadata, sync_manager jp keys)` BEFORE mutating, and wrap the ENTIRE body (including `sync_manager` calls, open_documents writes, and `_resync_box_indices_from_uids`) in one `try/except` that restores everything before re-raising (`S04-B02`).
   - Distinguish pre-mutation failure vs partial-rollback failure in `on_undo`/`on_redo` (`L243-466`): if `_apply_bulk_file_delta` (or any delta) reports an incomplete rollback, do NOT restore the operation onto the retryable undo/redo stack (`_restore_failed_undo_op`), and invalidate the file's `saved_revision` / `_saved_state_checkpoints` so dirty-state evaluation never falsely claims clean (`S04-B02`, `S04-B21`).
   - Route non-subtitle flush preamble in `on_undo`/`on_redo` through the same checked `_flush_active_widget()` boolean guard used by subtitles (aborting replay with a clear toast if flush fails, `S04-B22`).

### Task W4-2 — `_update_views` Owner Safety, Subtitle Disk-Restore & Document Lifecycle (`S04-B03`, `S04-B04`, `S04-B12..B14`, `S04-B20`)
1. **`ui/kernels/document_io_kernel.py` (`S04-B03`, `S04-B12`, `S04-B13`, `S04-B14`, `S04-B20`):**
   - `_update_views` (`L851-885`, page-view `except` recovery): do **NOT** stamp `"dialogue"` ownership blindly in the `except` handler! Verify `txt_dialogue.get("1.0", "end-1c") == box.clean_text` and reset `edit_modified(False)` before stamping; if content does not match (partial/empty render), clear the `"dialogue"` owner so subsequent flush/save can never overwrite the model with truncated text (`S04-B03`).
   - `open_file(reload_from_disk=True)` (`L521-537`): prune `self.undo_journal.prune_file(str(path_obj))` for **ALL** document kinds on confirmed Reload from Disk (not only subtitles), preventing old deltas from resurrecting discarded pre-reload memory (`S04-B12`).
   - `_reload_diverged_entry_from_disk` (`L1184-1229`): in the bundle branch, refresh `entry["original_metadata"]`, bump glossary lifetime (`_invalidate_glossary_lifetime` / `_new_doc_lifetime_id`), and call `tier2_kernel.attach` symmetrically with the text and restore paths (factor a shared `_finalize_reloaded_entry` helper, `S04-B13`).
   - `_inject_document_entry` Branch B (`L1584-1697`): when injecting to a separate destination (source untouched), record `entry["last_injected_dest"]` and surface explicit status `"Injected to <dest> (source file unchanged)"`; preserve honest reload/close awareness if the user explicitly reloads the untouched source (`S04-B14` — check existing inject tests in `tests/test_bugfix_w1b_replace_undo_save_kernel.py` before altering `dirty=False` contract so we don't break intentional workflow tests!).
   - `_process_opened_folder` (`L93-105`): increment `opened` ONLY when `self.open_file(sf)` returns truthy, and set `scope_var.set("current")` ONLY when `opened > 0` (`S04-B20`).
2. **`ui/kernels/persistence_kernel.py` (`S04-B04`):**
   - `_sync_open_bundle_after_disk_restore` (`L959-1046`): branch explicitly on `entry.get("subtitle")` / `SubtitleDocument` (matching `_reload_diverged_entry_from_disk` `document_io_kernel.py:1210-1214`): construct fresh `SubtitleSession`, keep `entry["doc"] = None`, set `entry["boxes_count"] = len(b_doc.rows)`, prune journal, and swap `env`/`obj`/`subtitle` atomically only after construction succeeds (`S04-B04`).

### Task W4-3 — Persistence Guards, Raw Edit Safety, Replace TOCTOU & Prescan Dialog (`S04-B05..B11`, `S04-B15..B19`, `S04-B23`)
1. **`ui/kernels/persistence_kernel.py` (`S04-B05`, `S04-B09..B11`, `S04-B15..B19`):**
   - Plain-text & v2-script Save (`L498-637`): retain/compare source fingerprint (`compute_file_fingerprint` or `saved_text` hash) before `write_atomic_encoded`/`write_atomic_utf8` and prompt Reload / Overwrite / Cancel on external disk conflict (symmetric with bundles, `S04-B05`).
   - `_flush_active_widget`:
     - Speaker flush (`L208-216`): log error & return `False` on failure instead of swallowing and returning `True` (`S04-B09`).
     - Plain-text continuous view (`L184-206`): guard against `var_preview_compiled.get()` and disabled state (matching `_has_pending_reload_edits:889`, `S04-B11`).
   - `_widget_owner_matches` (`L153-163`): tighten same-document fallback so stale widget text from box A cannot commit into box B when box UID diverged (`S04-B10`).
   - `_persist_document_core`:
     - Wrap save preflight guards (`L504-515`) inside exception handling so reload errors trigger `refuse_save()` cleanly (`S04-B15`).
     - Isolate post-write bookkeeping (`_record_saved_checkpoint`, `mark_saved`, `_dirty_state_changed`, and `adv_host_kernel.record_saved_baseline` in `undo_kernel.py:11-32`) in its own `try/except` AFTER verified primary write so a UI/bookkeeping error never displays `"Save Failed"` after disk write succeeded (`S04-B16`).
     - When cache entry is absent on plain-text save (`L633-643`), re-detect encoding/BOM/newline from disk via `read_text_file_strictly` (when file exists) instead of silently defaulting to UTF-8 (`S04-B17`).
   - `_expected_widget_owner` (`L99-102`): bounds-check `0 <= session.index < len(rows)` and return `None` when out of bounds (`S04-B18`).
   - `_save_active_document_state` (`L444-446`) & `workspace_session` (`L1176`): resolve open-doc keys via `_find_open_doc_key()` (BUG-24 Windows casing, `S04-B19`).
2. **`ui/kernels/box_clipboard_raw_kernel.py` & `persistence_kernel.py` (`S04-B06`, `S04-B07`):**
   - `on_enter_raw_edit_mode` (`L19-31`): abort entry if `not self._flush_active_widget()` (`S04-B06`).
   - `save_project` (`persistence_kernel.py:1206-1215`): check `_has_pending_reload_edits` / dirty `txt_raw` before exiting Raw Edit mode and prompt Apply / Discard / Cancel instead of silently discarding unapplied Raw Commands (`S04-B06`).
   - `on_apply_raw_commands` (`L130-227`) & `on_box_cut` (`L704-775`): wrap AST mutation + metadata/registry updates + `undo_journal.record` in a full checkpoint rollback handler (`S04-B07`).
3. **`ui/kernels/replace_kernel.py` (`S04-B08`) & `ui/replace_prescan_dialog.py` (`S04-B23`):**
   - `_write_replace_all` (`replace_kernel.py:918-934`): pass expected fingerprint/stat check into conditional atomic text write (closing the text-branch check-to-replace TOCTOU gap, `S04-B08`).
   - `ui/replace_prescan_dialog.py` (`L28-43,74-115`): wrap `deiconify()`/`grab_set()` in `try/except` that sets `stopped=True` and destroys the window on grab failure; catch `BaseException` (or check `worker.is_alive()` on poll / bounded `results.get(timeout=...)`) so unexpected worker termination never hangs the modal (`S04-B23`).

---

## 3. Wave 4 Stop Condition
1. Run BOM-safe in-memory `compile()` on all modified `.py` files + AST zero-`import misora` check across `ui/**/*.py` + fresh-process Rule 22 check.
2. Confirm `0 .pyc` files and create ONE local commit on `fix/v1610-v169-audit-remediation` (`fix(v1.6.10): Wave 4 — desktop core kernels undo atomicity, persistence guards & raw edit safety`).
3. Do NOT run full Tier-2, regenerate N-4, or push. Proceed directly to **Wave 5 + Final Gate**.
