# Wave 4 · Desktop persistence, journal and replace

[Marathon rules](2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Previous wave](2027-01-01_Wave3_AutoStory_CLI_Web_Dashboard_Plan.md) · [Next wave](2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md) · [Ledger](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md)

2027-01-01 · Rev 5 · Misora v1.6.9 at `8ced16c5a67a` · Enter on the accepted Wave 3 checkpoint. Apply the roadmap's scope and stop rules. Cases below belong to the single final gate. This plan grants no execution authority.

## Order and scope

Accept W1's publication guarantees and W2's treatment of partial rollback. W3's receipt protocol remains separate. Preserve DEC-21 stale refusal before DEC-18 external fingerprint handling. Use the established UI host and core owners. No new module-level import of `misora`. The transaction outcome below must be shared with Wave 5 before editing its Apply paths.

| Package | Ledger IDs | Owner and acceptance at the final gate |
|---|---|---|
| W4a · Bulk replay | S04-B01, S04-B08 | `core/undo_journal.py`, `ui/kernels/replace_kernel.py`, `ui/kernels/undo_kernel.py`, conditional writer in `core/text_encoding.py`. Record exact pre/post bytes or verified digests across writer → refresh → journal. Reject a single stale target before any write. Use the replay protocol below. |
| W4b · Structural replay | S04-B02, S04-B21, S04-B22 | `ui/kernels/undo_kernel.py`. Require checked active flush for story and subtitles before moving the stack. Protect record, structural and snapshot replacement deltas through registration, UI bookkeeping and journal movement. Distinguish refusal, restored failure and incomplete compensation. |
| W4c · Render ownership | S04-B03, S04-B09, S04-B10, S04-B11, S04-B18 | `ui/kernels/document_io_kernel.py`, `ui/kernels/persistence_kernel.py`. A partial page render never owns dialogue. Compare full visible text with expected clean text and clear modified state before stamping. On mismatch clear ownership and refuse stale flush. Check document lifetime, box UID and field. Guard negative and out-of-range subtitle indexes. Speaker failure returns false. Ignore disabled or compiled continuous preview. |
| W4c · Restore | S04-B04, S04-B12, S04-B13 | Same document and persistence kernels. Stage replacement session fully before swapping. Confirmed Reload from Disk invalidates discarded history across kinds. For replay-driven refresh preserve the active journal operation. Apply the subtype invariants below. |
| W4c · Inject and workspace | S04-B14, S04-B19, S04-B20 | Same kernels. Follow D4. Resolve Windows case aliases via `_find_open_doc_key` in save state and workspace sessions. Count only successful opens and change scope only if at least one opened. Check zero, mixed and full success. |
| W4d · Save | S04-B05, S04-B15, S04-B16, S04-B17 | Persistence kernel and shared conditional writer. Bind text and v2 save to the accepted source bytes. Cache miss requires strict encoding, BOM and newline recovery from the same verified input. Missing expected source, ambiguous metadata or failed preflight cannot silently create UTF-8 output. Separate durable write from bookkeeping. |
| W4d · Raw and cut | S04-B06, S04-B07 | `ui/kernels/box_clipboard_raw_kernel.py` and persistence kernel. A failed flush blocks Raw entry. On Save with unapplied commands offer Apply, Discard or Cancel. Failed Apply and Cancel preserve the draft and mode. Cover apply and cut through mutation, JP registration and journal record under W4b. |
| W4e · Prescan | S04-B23 | `ui/replace_prescan_dialog.py`. Show or grab failure must stop and destroy safely. Observe worker termination and missing result without blocking the UI. Cancel pending polls, restore the prior valid grab and ignore late results. No worker Tk calls. |

## W4a · Replay protocol

1. Inspect `BulkFileDelta.per_file` variants first. Preserve the text three-tuple and bundle four-tuple with backup paths. Add compatible defaulted metadata keyed by canonical target. Capture exact bytes at `_write_replace_all` and pass them or their digests through `_refresh_replaced_files`, where the journal is actually recorded. Verify backup identity too. Never reconstruct expected hashes from re-encoded text or the current contested file.
2. On Undo expect the recorded after hash. On Redo expect the before hash. Preflight all target and backup identities, aliases, stale flags, existence and content, then retain live preimages. Refuse ambiguous legacy records where reliable comparisons are impossible. Missing evidence does not grant blind overwrite permission.
3. Stage output. Use W1's final identity check on each write including retries. Move conditional text verification into `write_atomic_encoded` or its actual atomic owner, preserving existing callers. Recheck immediately before replace and verify the postimage. Keep the remaining filesystem race visible.
4. On failure restore only owned postimages in reverse from live preimages. If a newer external edit wins, do not overwrite it. Refresh open entries or mark them stale. Verify compensation before classifying the result. Never claim filesystem-wide atomicity.
5. Simulate two files with the second edited externally before replay, the second failing during replay, the first edited by a third party during compensation, missing backup and unchanged successful Undo → Redo. Compare exact bytes, disk fingerprints, both stacks, dirty checkpoints and open cache after each.

## W4b · Outcome table

Snapshot records and mutable contents, removed and locked UIDs, JP provenance and sync keys, modified sets, selected boxes, anchor, active index, widget owners, document metadata, revision checkpoints and journal state. Cover failures after unregister, rebuild, resync, registration and journal insertion. Keep object identities required by live callers.

| Observed result | Journal, disk and UI |
|---|---|
| Refused before mutation | Preserve both stacks and all data. Surface the reason. |
| Mutation failed, compensation verified | Restore exactly one retryable operation to its original side, with no revision drift. |
| Incomplete compensation | Quarantine the operation, invalidate affected saved revisions and checkpoints, mark uncertain entries stale or dirty, retain backups and report affected paths. Require reconciliation before further replay or save. |
| File published, refresh failed | Report the completed disk write and failed refresh separately. Block stale overwrite. Do not repeat the write as an automatic retry. |
| Fully committed | Move the operation exactly once. Update fingerprints, selection and dirty state from the resulting revision. |

## W4c–d · Lifecycle checks

- `_sync_open_bundle_after_disk_restore` must rebuild a subtitle session from rows with `doc is None`, correct count, env and object. Validate ADV and LipSync ownership separately. Refresh original metadata, glossary lifetime and Tier 2 attachment on successful replacement. Failed reload leaves the previous session and history intact. A stale on-disk result still blocks writes.
- For confirmed reload with mixed-file deltas, ensure pruning cannot leave a partially replayable operation. For separate-destination Inject identify the written destination and unchanged source in the status. Preserve existing successful dirty behavior under D4. Cancel or failure keeps pending edits and history.
- Conflict choices are Reload, Overwrite and Cancel only where the contract permits them. Overwrite applies to the specific reviewed version. A second edit requires another decision. Catch reload and preflight errors. A verified write followed by a failed checkpoint, dirty notification or ADV baseline update needs a recovery warning.

Use `tests/test_bugfix_w1b_replace_undo_save_kernel.py`, `tests/test_stab_w1_11_bundle_external_fingerprint.py` and `tests/test_sub02_subtitle_workspace_ui.py` for focused headless cases. Transfer the stale guard, failed-flush behavior, stable selection and full rollback expectations to W5. Reserve real focus and grab checks for Windows.
