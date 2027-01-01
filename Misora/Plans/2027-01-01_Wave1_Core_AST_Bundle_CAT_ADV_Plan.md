# Wave 1 · Core AST, publication and CAT ADV

[Marathon rules](2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Previous wave](2027-01-01_Wave0_v1610_Implementation_Plan.md) · [Next wave](2027-01-01_Wave2_Security_Search_XUAT_MTL_Logger_Plan.md) · [Ledger](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md)

2027-01-01 · Rev 5 · Misora v1.6.9 at `8ced16c5a67a` · Enter on the accepted Wave 0 checkpoint. Apply the roadmap's scope and stop rules. Cases below belong to the single final gate. This plan grants no execution authority.

## Sequence and ownership

Start from W0's spacing behavior. Keep AST mutation in core and UI refresh in the host. Work through W1a and W1b before consumers. Changes under `core/` are limited to the modules named below. No new schema, blanket dialect conversion or runtime dependency.

| Package | Ledger IDs | Required behavior and failure oracle |
|---|---|---|
| W1a · PA-04 | S07-B01, S07-B03, S07-B12 | `continuation_box.py`. Prove breaker ownership and parent chain before delete or merge. Preserve natural unowned TOUCH#10, including duplicates. Root mismatch or uncertain ownership leaves the document untouched. Apply the transaction rules below. |
| W1a · Snapshots | S07-B02, S07-B04 | `story_ast.py`, `undo_journal.py`. Round-trip all voice records with order, flags and span through optional snapshot data. Preserve legacy constructors. When segment data changes presence, decline coalescing or replace the entire final payload including None. Undo returns the first state and redo the last. |
| W1a · Format | S07-B06, S07-B10, S07-B13 | `story_ast.py`, `script_codec.py`. Reject malformed explicit IDs such as `mystery#oops` before constructing a partial document. Preserve valid unknown numeric IDs. Document blank-speaker PRINT#6 to TAG#35 and DEC-07 space sentinel without changing bytes. Round-trip CSIF body lines beginning with @@ and one or more backslashes before @@, twice. |
| W1a · Text | S07-B05, S07-B07, S07-B11 | `word_wrap.py`. Cover mixed six/eight-digit gradients, emoji tag sequences, virama conjuncts, ZWJ next to whitespace and custom breaks. Avoid splitting a supported grapheme or swallowing adjacent whitespace. Keep default line breaks and W0 spacing stable across wrap, unwrap and second pass. |
| W1a · Encoding | S07-B08, S07-B09 | `text_encoding.py`. Resolve codec aliases before BOM decisions. Distinguish representable full-width Japanese from arbitrary binary, NUL and invalid UTF. Confirm actual CP932 encodability before adding ranges. Preserve byte order, BOM, EOL and strict encode failures. |
| W1b · Publication | S08-B01, S08-B04, S08-B05 | `bundle_io.py`, `monobehaviour_io.py`. Share the identity and backup contract below. Prove both writers refuse same-size, restored-mtime external changes during retries. |
| W1b · Audit | S08-B06, S08-B10, S08-B11, S08-B13 | `installed_bundles.py` and relevant `bundle_integrity.py` helpers. Check sibling deadlines before collecting futures. On exception or timeout set aborted, cancel outstanding work and avoid waiting indefinitely. Prevent late publication. Check that cross-device quarantine under _backup is excluded from scans. Treat valid color plus [-] once. Preserve invalidation strength until metadata-only churn is distinguished from byte changes. |
| W1b · Integrity | S08-B07, S08-B08, S08-B12 | `bundle_integrity.py`, `inject_workflow.py`. Offline ordinary slots survive unless explicit flatten-all. Reject unequal replacement counts before slice assignment with an active runtime check. Align stale input handling and header with the real caller and contract. Explicit stale veto must survive plan construction. |
| W1b · Media | S08-B09, S08-B14, S08-B15, S08-B16 | `subtitle_doc.py`, `lipsync_others.py`. Reject duplicate row UIDs before mutation. Validate TypeTree floats, including string, boolean and nonfinite cases. Verify actual disabled flag types and mixed-case m_Name versus filename fallback before broadening recognition. Preserve unknown fields and non-target rows. |
| W1c · Dialect | S09-B01, S09-B02, S09-B05 | `story_ast.py`, `adv_commands.py`, `adv_edits.py`. Follow ADJ-09 below. Limit default text size and window labels to their own fields. Preserve Unknown elsewhere. |
| W1c · Host | S09-B03, S09-B04, S09-B06 | `ui/kernels/adv_host_kernel.py`. Correct exception formatting. Flush dirty Quick Edit sessions symmetrically on Raw transitions, abort navigation on failure. Pack before the clean row only under the same live parent. |
| Quarantine | S08-B02, S08-B03 | ADJ-01 and ADJ-02. Linux reparse-constant claim disproven. Shipped Tier 2 capture already clears the verified SHA. No speculative backup or reset edit. |

## W1a · Atomic mutation

Capture affected records, mutable attributes, removal set, owner links, UID allocator and derived box associations. A shallow list copy misses in-place changes. Prefer validate-then-commit. If post-rebuild box count differs from exactly old count minus one, or rebuilding throws, restore all preimages, rebuild consistently and propagate failure. Compare object references used by active callers, serialized bytes, dirty state and journal position. Exercise first, middle, last, adjacent artificial boxes and undo after a failed delete. Parent metadata stays compatible with old descriptors. No unsafe inference on a missing parent.

## W1b · File publication

Bind the loaded target to composite `_obj_key`. Equal path IDs in distinct assets files are distinct objects. An explicit mismatched ID must never fall back to name. Verify all non-target objects after staging. Stage backups beside their destination, flush, fsync and verify content before non-clobbering publication. Preserve an existing backup and remove only owned temporary files on failure.

Carry expected identity and SHA through `replace_file_with_retry` for ADV and MonoBehaviour. On every attempt after backoff, compare path, device/inode where meaningful, size, mtime and fresh content against the accepted preimage immediately before replace. Reject disappearance, unexpected creation or mismatch. Never rebaseline from a contested file. Record the remaining check-to-replace race. A successful check alone provides no filesystem lock. Include failed copy, partial backup and locked destination.

## W1c · Compatibility

Official binary IDs 7/8/11/41/80/91/92/122 remain authoritative. Explicit numeric v2 commands keep their identity. `Record.render_v2` itself can emit bare legacy names. Keep old exports readable. For ambiguous bare names such as bgm, se, wait, bloom, window_visible, choice, choice_jump and flag_jump, retain provenance and veto unsafe edits. Ensure ambiguous provenance cannot silently turn into trusted binary semantics after re-export. Require an explicit ID for new ambiguous output when known, otherwise surface the unresolved choice. Test old export → reopen, handwritten collision, explicit ID and real binary separately. D1 remains conservative.

## Transfer

Extend focused cases in existing `tests/test_bugfix_w1a_core_data_safety.py`, `tests/test_stab_w1_05_ast_voice_span.py`, `tests/test_script_codec.py`, `tests/test_stab_w1_11_bundle_external_fingerprint.py` and `tests/test_v161_headless_contract.py` as applicable. Hand W2 the encoding contract, W3 the ownership and rollback invariants, W4 the publication and journal semantics, and W5 the supported text and ADV examples. Flag unverified media type assumptions for real copies.
