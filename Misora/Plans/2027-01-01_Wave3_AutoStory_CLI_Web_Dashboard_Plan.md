# Wave 3 · Auto Story, recovery, reset and dashboard

[Marathon rules](2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Previous wave](2027-01-01_Wave2_Security_Search_XUAT_MTL_Logger_Plan.md) · [Next wave](2027-01-01_Wave4_Desktop_Core_Kernels_Plan.md) · [Ledger](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md)

2027-01-01 · Rev 5 · Misora v1.6.9 at `8ced16c5a67a` · Enter on the accepted Wave 2 checkpoint. Apply the roadmap's scope and stop rules. Cases below belong to the single final gate. This plan grants no execution authority.

## Sequence and boundaries

Use W0 spacing, W1 PA-04 and W2 mask versions unchanged. Keep `core/story_worker.py` distributable on its own with no project imports. All Python owners below live under `core/`. Work on local disposable data and fake remotes. This plan authorizes no live reset, CDN write, push to a worker board or destructive probe.

| Package | Ledger IDs | Owner and acceptance at the final gate |
|---|---|---|
| W3a · P1 QC | S12-B02, S12-B05, S12-B15, S12-B16 | `story_qc.py` and `story_apply.py`. Distinguish a supported terse choice such as Yes, No or OK with punctuation from truncated unrelated text. Keep genuine loss blocking. Aggregate spoken pairs across records by box ID without mixing boxes. Demote ambiguous short gratitude pairs only with evidence. Distinct long sources collapsed into the same line still fail. Explicit empty artificial-index set means auto-insert ran and inserted zero. Natural continuations must never conceal stripped native breaks. |
| W3b · Worker | S12-B03, S12-B04, S12-B06, S12-B10, S12-B14, S12-B17, S12-B19 | `story_worker.py`. Apply retry and checkpoint rules below. Detect standalone @v4 after unescaping, preserve actual source literals and exact empty-reading ruby. Report final after-text for middot, ellipsis and punctuation events. Avoid isolating ordinary repeated terse replies while retaining collapse detection for varied long inputs. Validate seen-state shape and integer speaker steps. Surface corrupt data without erasing it. |
| W3b · Packet | S12-B12, S12-B13 | `story_packet.py` and worker. Key ADV tables by glossary digest and ordered active IDs. Alternate two same-size casts and check each response. Cover iteration marks 々〇ヽヾ and bare ー consistently. Leave ambiguous prolonged-sound cases for translation instead of auto-returning Japanese as English. |
| W3c · Installation | S12-B07, S12-B09, S12-B11, S12-B18 | `story_apply.py`. Bind receipts, continuation ownership and mutation rollback as specified below. A second execution must reconcile safely or stop with preserved evidence. |
| W3c · Publication | S12-B08, S12-B20 | `story_holds.py`, `story_files.py`. Bind verify → publish to accepted SHA and existence at replacement. Reject changed, disappeared and absent-then-created targets. Keep existing no-clobber behavior. Include CONIN$, CONOUT$ and CLOCK$ and normalized filename variants in Windows validation. |
| Quarantine | S12-B01 | ADJ-01. No worker edit for the disproven Linux constant claim. |
| W3d · P1 reset | S13-B01, S13-B05, S13-B06, S13-B07, S13-B08 | `story_reset.py`, `story_web.py`. Bind remote and local preview as below. Surface corrupt run metadata in preview warnings. Unrelated anomalies are warnings only when provably outside selected roots. Keep hidden files and directories consistent. Remove only confirmed, now-empty owned directories. Protect actual configured and environment CDN roots. |
| W3e · Parallel and collect | S13-B02, S13-B03, S13-B04 | `story_parallel.py`, `story_dispatch.py`, `story_web.py`. Pre-cancel and cancel between batches have the same explicit interruption in serial, threads and processes. No fabricated None successes. Collect every local, ZIP and web candidate per SID. Deduplicate equivalent replies. Dry-run conflicts match real collect. Compare worker and main ancestry in Git and REST. Unknown ancestry or divergence requires explicit conflict. |
| W3f · P1 dashboard | S14-B01, S14-B02, S14-B03, S14-B04 | `story_dashboard.py`. Move five inline styles into nonce-protected CSS. Substitute template tokens once in the original template. Preserve literal @LIVE_CONFIG@ and escaped script-like data in JSON. Persist manual collapse on small runs through redraw and polls. Clear stale notice only on a healthy response containing the selected run. |
| W3f · Configuration | S14-B05, S14-B06 | `story_config.py`, root `story.bat`. Validate relative output paths consistently with file operations. Reject drive, UNC, absolute, traversal, empty and colon-bearing components before unsafe normalization. Preserve CRLF, code page and original exit code on every branch. Only select a compatible fallback interpreter if launcher discovery failed. Never re-run a failed job. |

## W3b · Retry evidence

Start with valid A and C around failing B in a single box. Preserve validated siblings by stable slot identity across whole-box retry and restart. A second failure isolates only genuinely unresolved slots if identity and validation still hold. Persist a sparse checkpoint with the original SID mapping. Never manufacture a complete response or install a partial box. Contrast changed packet, missing SID, malformed reply and duplicate SID. Require an explicit split or bounded rejection when a box exceeds the window overflow cap of 15. A split window cannot certify an atomic whole-box retry.

## W3c · Crash boundaries

1. Before mutation bind run, source SHA, destination, expected prior state and resulting digest. Scoped reads require matching identity fields. Permit unscoped legacy inspection without granting scoped write or undo rights. Reject malformed or cross-run receipts.
2. Snapshot mutable record contents, ownership, removals, counters and box state around insert. Inject a failure after the first mutation. Restore the preimage including derived indexes and verify W0 record boundaries.
3. Persist pending intent including recoverable PA-04 descriptors before publishing. Reconcile existing pending or undo_pending first. Never overwrite unresolved intent with a generic blocked result. A confirmed installed payload requires verified bytes and matching durable descriptor state before the installed transition.
4. Simulate interruption before publish, after publish before descriptors, after descriptors before final receipt, and during undo. Reopen twice. Resume only from a recognized state and verify the resulting receipt and descriptor set. Unknown bytes, wrong run or conflicting descriptors leave evidence intact. Do not garbage-collect historical SHAs here.

## W3d · Reset approval boundary

Bind the exact preview to selected scope, configured protected roots, local file identities and membership, warnings, remote slug, ref/head, reviewed tree and run IDs. Recompute before any mutation. A changed tree under the same run name counts as drift. Refuse additions, replacements, inaccessible selected roots and warning drift. Empty remote selection means zero remote deletes.

Pass the explicit reviewed IDs with `all_runs=False` through `execute_reset`, `prune_remote_misora_runs` and `GitHubBoard.delete_misora_runs`. Enforce the reviewed head or equivalent conditional update in both Git and REST at publication and on every retry. Abort stale retries without expanding the selection. A preview comparison alone cannot protect a later push. If local changes already committed before remote refusal, report exactly what changed, retain recovery data and require a new preview. No claim of cross-system atomicity.

## Exit evidence

Use `tests/test_story_workflow_headless_contract.py` and `tests/test_story_cli_resilience_and_ui.py` with disposable repositories and fake board responses. Reserve real browser CSP and keyboard behavior for manual verification. Include initial load, collapsed filter redraw, stale → healthy, JS console and no inline-style violation.

Keep S13-H1 through H4 as hypotheses. Record evidence separately for newly added directory children, checked() handling, push/fetch drift and non-destructive partial collect. Prior probes do not certify current behavior. Transfer receipts and failure outcomes, exact dashboard cases and unresolved remote assumptions to the final gate.
