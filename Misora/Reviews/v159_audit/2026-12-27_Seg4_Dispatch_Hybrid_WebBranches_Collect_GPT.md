# Misora-Editor v1.5.9 — Segment 4 Blind Adversarial Audit

- **Repository:** `ImaterialC/Misora-Editor`
- **Audited revision:** `main@24380f09d8db820cfea581655af3e73e7e49800a` (`v1.5.9`)
- **Scope:** `core/story_workflow.py`, requested lines 1100–2632 only
- **Audit date:** 2026-12-28 (Asia/Jakarta)
- **Reviewer:** Independent technical audit
- **Result:** 2 P2 findings, 1 operational blocker; no P0/P1 findings and no actionable OVERENG finding.

## Executive summary

| ID | Lens / severity | Finding | Evidence |
|---|---|---|---|
| S4-01 | BUG / P2 | A successful Web push can precede persistence of the only local run-record pointer to that remote dispatch. A write failure leaves an orphaned remote dispatch that normal collection cannot discover. | PROVEN-IN-SANDBOX |
| S4-02 | BUG / P2 | `retry-isolated --via web` does not include the validated partial-translation checkpoint that Agent, Hybrid, and ZIP retries include. The Web retry silently starts without the saved partial work. | PROVEN-IN-SANDBOX |
| S4-03 | OPERATIONAL / BLOCK | An unsafe Web duplicate (for example, a symlink result) blocks installation of an independently imported, valid ZIP reply for the same episode. | PROVEN-IN-SANDBOX |
| — | OVERENG | No actionable overengineering/bloat finding in this bounded scope. | SOURCE-OBSERVED |

No P0 or P1 issue was demonstrated. The findings are recoverability and cross-lane behavior issues, not evidence of broad data corruption.

## Source and fixture verification

The attached ZIP's `core/story_workflow.py` Git blob SHA is `3f90f9b5cfad076bbb37d4efe0452debc230faa4`. GitHub's file API at the exact audited commit returned the same blob SHA. The reviewed source therefore matches the requested pinned revision.

The supplied native Glossary v4 directory loaded successfully through the repository's own loader:
- Snapshot digest: `fb576e748c908886b454631bc9d5d211daeac92b2b50da2e1043d7ef1a5463f9`
- Domain counts: characters 194; nicknames 100; guilds 26; locations 4; terms 56; variants 62.

The workspace also contained real story/movie/lipsync sample bundle files. UnityPy is not installed in this sandbox, so those Unity bundles could not be parsed here. Workflow probes used the repository's headless test fixture with a controlled `opened()` provider and a test installer; actual filesystem operations and Git operations against disposable bare remotes/clones were not mocked. The Web repository slug lookup alone was adapted to a local bare remote. This report does not claim a full Unity bundle load/patch test.

## Findings

### S4-01 — P2: successful Web push can become an orphaned dispatch if the post-push run-record write fails

**Evidence:** PROVEN-IN-SANDBOX  
**Locations:**
- `core/story_workflow.py:2284–2294` — dispatch tree publication and final persistence
- `core/story_workflow.py:2298–2337` — Web publication builds the published record and pushes before returning it
- `core/story_workflow.py:1121–1149` — `_publish_web()` pushes remote `main`
- `core/story_workflow.py:2511–2514` — collection enters Web retrieval only when the persisted record contains `exchange`

**Concrete reproduction**

1. Create a Web dispatch against a disposable local bare Git remote and local checkout.
2. Instrument `Library.persist()` to raise `OSError("simulated failure")` only when it receives the final sent record that contains the newly assigned `exchange` value.
3. Run `new --ids 1000001 --via web`.

The observed persist sequence was: queued record; initial sent record without Web metadata; final sent record with the Web prefix. The final write was forced to fail. The push had already succeeded: remote `main` contained the dispatch's `ASSIGNMENT.json`, `PROMPT.txt`, and packet. However, `_publish_dispatch()` rolled back the local staged exchange tree, and the durable local run record remained `phase: sent` without `via` or `exchange`. The local exchange directory did not exist.

This is a real ordering gap, not a failed-push case. A later `collect` uses the persisted `exchange` as its Web-dispatch gate and therefore cannot locate the already-published remote prefix. The dispatch is left visible on the remote but detached from the ordinary local run lifecycle. A user can republish/recover manually, but the original remote dispatch is not collectable through the run record as persisted.

**Minimal fix**

Make the remote publication recoverable before performing the external side effect. Persist a durable outbound intent containing the generated prefix, slug, expected files, and dispatch identity before pushing. After the push, persist a completed publication state. On startup/collect, reconcile an interrupted intent against the remote prefix and either finalize it or present a recoverable publish failure. Do not merely move the final persist earlier without a reconciliation state: that would instead leave records pointing at a push that may have failed.

### S4-02 — P2: Web isolated retry omits the saved partial-translation checkpoint

**Evidence:** PROVEN-IN-SANDBOX  
**Locations:**
- `core/story_workflow.py:2148–2167` — `_retry_seed()` validates and reconstructs preserved partial translations
- `core/story_workflow.py:2199–2200` — retry seed is created only when `via != "web"`
- `core/story_workflow.py:2321–2323` — Web publication passes empty seed and retained collections to `_job_files()`

**Concrete reproduction**

Create an isolated episode with two preserved translation lines, then run `retry-isolated` in each transport mode. The generated retry artifacts were inspected on disk:

| Retry mode | `.ckpt_<episode>.json` included |
|---|---:|
| agent | Yes |
| hybrid | Yes |
| zip | Yes |
| web | **No** |

The retry record still identifies its `retry_of` source. The isolation ledger still retains the partial translations, so the local ledger itself is not erased. However, the Web worker assignment is built without that seed: the caller excludes Web at line 2199, and `_publish_packets()` passes `{}` and `[]` to `_job_files()` at lines 2321–2323. Thus the Web retry silently begins without the previously preserved work that the other three retry modes carry forward.

**Minimal fix**

Choose and implement one explicit contract:
1. If Web retry is meant to resume, pass only the already validated `_retry_seed()` output through a properly bound Web checkpoint format and include it in the assignment hash/verification; or
2. If Web publication must not disclose partial checkpoint contents, reject or explicitly warn on Web retry that preserved work will not be sent, and label the operation as a fresh restart.

The current silent omission makes the retry appear equivalent across modes when it is not.

### S4-03 — BLOCK: unsafe Web duplicate can suppress a valid ZIP reply for the same episode

**Evidence:** PROVEN-IN-SANDBOX  
**Locations:**
- `core/story_workflow.py:2490–2510` — accepted ZIP replies are imported before Web results
- `core/story_workflow.py:2408–2411` — unsafe Web blobs are recorded in the per-episode `blocked` map
- `core/story_workflow.py:1984–1988` — `_apply_prepared()` checks `blocked` before considering/installing an existing reply
- `core/story_workflow.py:2511–2524` — Web collection is performed after ZIP import and passes the block map into apply

**Concrete reproduction**

1. Dispatch a Hybrid run to a real local bare remote.
2. Place a valid, complete reply ZIP for episode `1000001` in the configured work inbox.
3. Push a Web worker branch for the same episode whose exact result path is a Git symlink (mode `120000`).
4. Run `collect --run <run>`.

The ZIP was accepted and its decoded reply was preserved in the local returns vault under `jobs/<run>/returns/<assignment-hash>/1000001.json`. Web inspection rejected the symlink as `unsafe or oversized web result` and recorded the episode in `blocked`. Apply then marked the episode Held and installed nothing, even though the independently validated ZIP reply remained present. The ZIP was archived as accepted input, but the result was not consumed.

The security rejection of the Web tree entry is correct; the blocker is that the rejection is promoted to an episode-wide veto that takes precedence over an independent, already validated local reply. A malformed/untrusted Web entry can therefore stall a valid local fallback.

**Minimal fix**

Keep the Web hazard visible, but do not let it veto an independently accepted local reply that has already passed decode/review. Only use the Web `blocked` state as the episode's apply gate when there is no valid local candidate. Preserve strict rejection of the unsafe Web object and continue to fail closed when no other trusted reply exists.

## Verified behaviors / negative findings

The following checks passed in the repository contract suite and/or the new disposable bare-repository/filesystem probes. These are recorded so the findings above are not mistaken for failures in adjacent safety logic.

| Area | Result |
|---|---|
| Four dispatch modes | Agent, ZIP, Hybrid (Web publication disabled), and Web each produced their expected local/remote layouts. Web publication used the bare remote; Agent/ZIP/local Hybrid did not mutate its remote. |
| Parallel Web branches | Worker branches `misora/<run>/b01` and `b02` were pushed independently. The worker results did not merge into remote `main`. |
| Zero worker branches | Fetch with no worker refs succeeded and retained the fetched `origin/main` ref. |
| Legacy main fallback | Existing contract test returned a legacy result from `main`; collection installed the valid reply and isolated the invalid one. |
| Dirty unrelated checkout | Collection succeeded while the consumer checkout was on an unrelated branch with an untracked dirty file; branch and dirty file remained unchanged. |
| Branch ancestry | A worker branch descending from `main` was preferred. Diverged branch histories were rejected as conflicting. |
| Unsafe Git objects | Mode `120000` symlink and oversized result blobs were rejected. |
| Failed push / private index | A bare-remote pre-receive hook rejected the push. Local HEAD, worktree status, and normal index remained clean; removing the hook allowed a successful retry and local fast-forward. |
| Hybrid resend lifecycle | A four-episode run reached Installed / Isolated / Ready / Pending concurrently. Resend retained the Installed and Isolated outcomes, moved the Ready JSON out of the replaced batch folder, and assigned only the Pending episode to the new batch. A subsequent collect installed the Ready episode while leaving the other statuses intact. |
| Deferred Hybrid Web publish | Auto-Web fallback on a dirty checkout left Agent+ZIP usable. After one episode was installed and the checkout cleaned, `publish-web` published only the remaining Pending batch; its Web reply was collected and installed. |
| Mixed ZIP inputs | Conflicting `.txt` and `.json` payloads are rejected by the contract test; equivalent replies are accepted. Direct `.txt` `@hold` was quarantined with recoverable lines preserved. |
| ZIP checkpoint salvage | A finished `.ckpt_<episode>.json` ZIP member was accepted and its preserved lines/isolation reason were recovered. |
| Retry modes | Agent, Hybrid, ZIP, and Web retry paths all executed; only Web omitted the saved seed (S4-02). |
| Cleanup | Existing filesystem tests passed for Hybrid cancel/clear removal of result/checkpoint files and receipt undo. No additional cleanup defect was reproduced in the scoped methods. |

## Test record and limitations

- Command: `python -m unittest tests.test_story_workflow_headless_contract -v`
- Result: **37 tests passed**.
- Additional experiments used temporary filesystem workspaces, actual Git bare remotes, worker clones, real commits/fetches/pushes, a rejecting pre-receive hook, and injected persistence failure after the successful remote push.
- The source blob at the pinned GitHub commit exactly matched the ZIP source blob.
- Unity bundle parsing/installation against the supplied real Unity bundles was not run because UnityPy is absent in the sandbox. Workflow tests used controlled headless document/installer doubles; this limitation does not apply to the Git and filesystem E2E observations above.

## Audit conclusion

**Do not treat Segment 4 as fully clear.** Fix or explicitly disposition S4-01 and S4-02 before relying on crash-safe Web dispatch and uniform isolated-retry semantics. S4-03 is an operational blocker when a Hybrid run receives a valid local reply alongside an unsafe Web duplicate. The surrounding Git object checks, dirty-checkout collection, ancestry checks, and failed-push index isolation behaved as intended in the tested cases.

No code changes were made to Misora-Editor during this audit. This report is the only requested repository mutation.
