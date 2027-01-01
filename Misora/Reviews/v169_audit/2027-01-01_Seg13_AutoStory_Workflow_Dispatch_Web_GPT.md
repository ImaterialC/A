# Blind Adversarial Audit — Segment 13
**Target:** ImaterialC/Misora-Editor  
**Pinned source:** main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9 (v1.6.9)  
**Scope:** core/story_workflow.py, story_dispatch.py, story_web.py, story_parallel.py, story_reset.py, story_resilience.py, story_progress.py

**Method and limits:** Canonical source was read from the pinned GitHub ref. Probes used isolated Linux temporary directories, local bare Git remotes, synthetic Git refs, synthetic ZIPs, and a source-equivalent reproduction of the executor cancellation branch. UnityPy was not imported. The container could not resolve github.com, so GitHub REST/API behavior was source-inspected and exercised with synthetic selection fixtures, not live-integrated against GitHub. Findings marked PROVEN-IN-SANDBOX describe those bounded reproductions; they do not claim a full application import or Windows/GUI integration run.

## 1. BUG (P0/P1/P2)

### P1 — PROVEN-IN-SANDBOX — Reset All can delete remote runs that were never in the confirmed preview

**Evidence:** story_reset.py:308-324, execute_reset; story_reset.py:354-361, execute_reset; story_web.py:1387-1390, prune_remote_misora_runs.

preview_reset stores the remote run inventory in ResetPreview.remote_runs. execute_reset then rebuilds the plan under the local lock, but its equality guard compares scope, selected_run, local runs/work/receipts/remaining, and warnings only; it does not compare remote_slug, remote_runs, or remote_warnings. The final call passes all_runs=True for scope=all. prune_remote_misora_runs fetches the latest main and, at line 1389, replaces the requested list with every run currently present whenever all_runs is true. The displayed/confirmed remote inventory is therefore not an allow-list.

**Reproduction:** A temporary bare remote initially contained only run 20270101-aaaaaaaaaa. After preview, a second actor pushed 20270101-bbbbbbbbbb. The reset/prune control flow fetched the new head, selected both IDs, deleted both Misora run trees, and left the bare remote empty. The second run was created after the preview and was not part of the confirmed target list.

**Fix:** Treat the previewed remote IDs as the deletion allow-list: re-plan and compare all remote preview fields, abort on drift, and call prune with all_runs=False and the confirmed IDs. Do not let the prune routine widen a confirmed Reset All operation by re-enumerating all live IDs.

### P2 — PROVEN-IN-SANDBOX — Parallel cancellation can return fabricated None results

**Evidence:** story_parallel.py:69-76 and 97-147, parallel_map; story_parallel.py:213-263, parallel_process_map.

In the multi-worker path, _submit_more returns normally when cancel_event is set (story_parallel.py:105-113 and 221-229). If cancellation is already set before the first submission, in_flight remains empty, the while loop is skipped, and the preallocated results list is returned unchanged (lines 147 and 263). The single-worker path instead raises KeyboardInterrupt at line 75. The process-pool path duplicates the same early-return pattern.

**Reproduction:** With three items and a pre-set event, the multi-worker branch returned [None, None, None] and invoked no worker; the single-worker branch raised KeyboardInterrupt. Cancellation arriving after a batch drains but before the next _submit_more can produce the same incomplete return.

**Fix:** Make cancellation semantics identical for serial, thread, and process modes. If cancellation prevents submission or leaves next_idx short of total, raise the documented cancellation exception; never return a result list containing unsubmitted None placeholders.

### P2 — PROVEN-IN-SANDBOX — Collect dry-run masks conflicting submissions for the same episode

**Evidence:** story_dispatch.py:1305-1330, _collect_dry_run; story_dispatch.py:1283-1289, _import_reply; story_dispatch.py:1423-1470, collect.

_dry_run builds a single candidate per SID. Local replies are inserted first, ZIP archives are traversed in order, and each ZIP/Web candidate is ignored whenever that SID already exists (lines 1319-1330 and 1332-1337). It never compares the later bytes against the first candidate. Normal collection does perform that comparison: _import_reply loads the existing valid reply and rejects a differing answer at lines 1283-1285.

**Reproduction:** Two valid temporary ZIPs contained results/episode.txt for the same episode, with different translations. The dry-run candidate map kept the first ZIP and reported no conflict. The normal import path would encounter the already-saved answer and reject the differing second reply.

**Impact:** A dry-run can report an episode as clean while another supplied archive contains a conflicting answer that real collection will hold. The same first-source-wins masking applies across local, ZIP, and Web candidates.

**Fix:** Retain every source candidate per SID during dry-run and compare normalized replies with _same_reply. Report a distinct conflict bucket (and source names) rather than silently applying the collection precedence order.

### P2 — PROVEN-IN-SANDBOX — REST fallback and Git collection disagree when main supersedes a worker branch

**Evidence:** story_web.py:1147-1156, _collect_git_results; story_web.py:1221-1242, _web_results.

The Git collector reads both main and the worker branch. When both have different answers, it calls _web_preference and uses commit ancestry to select the newer descendant (lines 1147-1150). The API fallback does not do that: it iterates worker-branch blobs before main blobs and breaks on the first hit (lines 1235-1240). If a worker branch contains an older reply and main later contains a correction at the same result path, the API route still selects the branch reply while the Git route selects main.

**Reproduction:** A local Git fixture had the worker branch point at an older result commit and main advance to a descendant containing a corrected result. The ancestry decision used by the Git path selected main; the API branch-first selection selected the older worker-branch result.

**Fix:** Make API collection apply the same two-ref conflict/ancestry policy as _collect_git_results. At minimum, fetch both candidate copies and refuse or explicitly report disagreement when ancestry cannot be established; do not unconditionally prefer the worker branch.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OVERENG — Every wXX ZIP repeats the worker and instruction payload

**Evidence:** story_dispatch.py:37-60, PROMPT/AGENT/DIRECT; story_dispatch.py:122-167, render_agents_md; story_dispatch.py:483-518, _job_files; story_dispatch.py:527-532, _write_zip; story_dispatch.py:1070-1077, _write_segment_zip.

Each nested Hybrid wXX segment is built as its own ZIP. For non-Web jobs, _job_files embeds worker.py and AGENTS.md; _write_zip then adds a separate PROMPT.txt. AGENTS.md contains PROMPT plus AGENT instructions, while the ZIP prompt repeats PROMPT and DIRECT instructions. Self-contained archives are convenient, but large runs repeat the same executable and overlapping instruction blocks in every segment.

**Suggestion:** Keep the self-contained ZIP option, but consider a lean package profile with one authoritative instruction file and an optional shared/versioned worker payload. Avoid forcing both AGENTS.md and PROMPT.txt to restate overlapping rules when a single task prompt can point at the worker contract.

### OVERENG — Thread and process executors duplicate the full scheduler state machine

**Evidence:** story_parallel.py:97-155, parallel_map; story_parallel.py:196-271, parallel_process_map.

The two implementations independently maintain submission cursors, in-flight maps, timeouts, progress callbacks, cancellation, and shutdown. Their similar structure has already allowed the same cancellation contract defect to exist in both paths. A shared scheduler/state-transition helper with executor-specific submit/shutdown adapters would reduce drift; keep process-specific fallback and termination behavior separate where required.

### OVERENG — Active reset invalidates the one global dashboard even when other runs remain

**Evidence:** story_reset.py:202-205, _work_entries.

Any non-empty active-run deletion plan includes dashboards/latest_dashboard.html. This is a safe stale-view guard, but it removes the shared latest dashboard even when the reset selected only one run and other active runs remain. Prefer invalidating only when the generated dashboard references a deleted run, or regenerate it from the remaining active inventory.

## 3. OPINI / KRITIK / SARAN (OPINION)

- **Nested Hybrid partitioning is internally coherent.** partition_nested_hybrid gives the Agent parent batches their own agent_tokens budget, the wXX Web/ZIP segments their segment_tokens/slot cap, and the aXX Agent groups their agent_segment_tokens budget. assert_whole_episode_partition then verifies exact coverage and no duplicates across the parent, segment, and Agent-group layers (story_dispatch.py:265-305 and 308-381). I found no partition-coverage defect in the inspected implementation; retain these invariants in regression tests.

- **The managed bare-Git push retry is a strong part of this design.** _publish_managed_git fetches main for each attempt, stages against that base, verifies the exact staged path set, creates a commit parented to that fetched base, and retries recognized non-fast-forward/fetch-first conflicts up to three times (story_web.py:333-406). A local bare-remote race reproduced a rejected stale push followed by a successful fresh-fetch/rebuild retry; both writers' files remained in the final tree. This supports the Git-First design, though it does not substitute for a live GitHub authentication/API test.

- **Cancel, clear, and reset are usefully distinct lifecycle operations.** remove(cancel) marks the run inactive and returns without deleting reply files; clear explicitly removes returned/local JSON, TXT, and checkpoint artifacts (story_workflow.py:1520-1556). The CLI routes mutating actions under the workflow state lock (story_workflow.py:1774-1830). Preserve this distinction: cancellation should stop new work without silently erasing partial replies.

- **Bounded execution is a timeout, not thread termination.** run_bounded starts a daemon thread and returns on timeout/cancel without a mechanism to stop the callable already running (story_resilience.py:124-157). The current path/DB probes are read-only, making that trade-off reasonable, but document the limitation and keep side-effecting functions out of this helper unless they are independently idempotent and isolated.

- **Remote reset is not transactionally coupled to local cleanup.** execute_reset removes the planned local bundles and work entries before invoking remote pruning (story_reset.py:330-360). A push failure at the final step can therefore leave local state reset while remote artifacts remain. A clear partial-success message and a retryable remote-cleanup result would make this outcome less surprising; a distributed all-or-nothing transaction is not realistic here.

**Tally:** P0 0 · P1 1 · P2 3 · total bugs 4  
**OVERENG:** 3  
**OPINION:** 5
