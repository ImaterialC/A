# Leave-it-to-Mimi — Segment 2 Adversarial Operations Audit

**Audit date:** 2026-12-25  
**Scope:** Segment 2 only — Multi-Worker Hybrid Dispatch, Standalone Worker Protocol, Incremental Collection, and Live Loopback Health Server  
**Repository snapshot:** uploaded Leave-It-To-mimi(1).zip  
**Archive SHA-256:** 8d451a70ebae4e05d1b7b33e1f12da49d79de3278c907aa616442f09af9408a9  
**Audit posture:** read-only source inspection plus isolated sandbox reproductions. No project source files were changed.

---

## 1. Executive summary

The Segment 2 implementation is generally defensive. The nested batch/segment partitioner preserves pack membership; worker-side protocol.py is standard-library-only; ZIP returns are inspected without extraction and under explicit size/member limits; GitHub collection statically verifies repository/ref/merge provenance against pinned history; and the live health server is constrained to loopback, a per-instance token, GET-only endpoints, and no-store responses.

I confirmed **three actionable defects**:

| ID | Severity | Area | Confirmed impact |
|---|---|---|---|
| S2-01 | P2 | Incremental PARTIAL collection | A successful partial import changes live target/workpack state without writing an ops receipt. A retry then fails verify_pending() with linked-target drift. A crash between DB commit and dispatch close can leave the same unrecoverable active-dispatch state. |
| S2-02 | P2 | .collected_packs.json trust/skip semantics | A syntactically valid marker containing an unreceipted workpack ID makes the standalone worker skip the entire pack and count it as collected. Health reports a ghost marker but does not prevent the worker obeying it. The app observer and standalone worker disagree on malformed-marker handling. |
| S2-03 | P2 | Dashboard HTML template substitution | A dynamic snapshot string containing LIVE_CONFIG is rewritten by the later global placeholder substitution. A realistic inbox ZIP filename such as LIVE_CONFIG.zip makes snapshot JSON invalid, so initial dashboard JSON.parse fails. This is a rendering/availability defect; I did not establish XSS. |

No ZIP traversal/bomb bypass, GitHub provenance bypass, receipt cross-lane false conflict, nested partition membership loss, protocol block-parser bypass, or reset path escape was reproduced. Those areas and limitations are recorded below.

### Test and reproduction status

- **68 passed** across focused PR 7A/7B, reset, receipt/target-ID, and PR 6A worker-protocol suites (18.20 seconds).
- **1 passed** dedicated adversarial pytest reproduction for S2-01 (0.36 seconds); it asserts that the first partial collect commits and the second identical collect raises linked-target drift.
- Direct sandbox reproductions confirm S2-02 and S2-03.
- Copied protocol.py to an isolated worker.py and ran python -I worker.py --help with PYTHONPATH unset: passed.
- tests/test_worker_protocol_v2.py did not complete within a 90-second sandbox run; it emitted 20 progress dots before timeout. I do not count that suite as passed.
- Sandbox Python is **3.13.5**, while pyproject.toml requires Python >=3.12. Windows msvcrt locking was not executable here. The requested NO_DOTNET_HOST condition was ignored.

---

## 2. Scope, method, and limitations

### Files examined

The audit concentrated on the requested modules:

- src/mimi/ops/auto_flow.py
- src/mimi/ops/capacity.py
- src/mimi/ops/manifest.py
- src/mimi/ops/agent_job.py
- src/mimi/ops/protocol.py
- src/mimi/ops/collector.py
- src/mimi/ops/zip_bundle.py
- src/mimi/ops/github.py
- src/mimi/ops/wizard.py
- src/mimi/ops/reset.py
- src/mimi/ops/health.py
- src/mimi/ops/dashboard.py
- src/mimi/cli.py
- src/mimi/config.py
- config/default_config.json

I also followed src/mimi/workpack/importer.py because the PARTIAL collector's state transition occurs there.

### Reproduction approach

The uploaded archive contained 378 entries and was extracted into an isolated temporary tree. A path-name scan found no absolute, parent-traversal, or drive-prefixed archive member names. A temporary pytest module was added only under the extracted sandbox tree; the uploaded project source and production database were not changed. Database/dispatch reproductions used synthetic fixtures.

### Limitations

1. Python version: sandbox Python 3.13.5 rather than the project's Python 3.12 target. Findings are source-level/runtime reproductions, not a substitute for Python 3.12 CI.
2. Windows locking: POSIX flock was exercised; msvcrt locking and Windows file-sharing/deletion semantics were inspected but not runtime-tested.
3. GitHub provenance: validation was inspected statically. No live PR/branch/merge test was performed against a credentialed target repository.
4. Dashboard: the renderer was executed and embedded JSON parsed with Python. No real browser automation was used. The JSON failure itself is deterministic; XSS is not established.
5. Long worker suite: tests/test_worker_protocol_v2.py timed out in this sandbox. Its result is incomplete, not a failure verdict.

---

## 3. Confirmed findings

## S2-01 — PARTIAL import makes a subsequent collect fail target-drift verification

**Severity:** P2 — recoverability / workflow lockout  
**Confidence:** confirmed and sandbox-reproduced

### Code evidence

1. collector.py:453-456 inventories candidate responses and unreceipted packs, then calls verify_pending() before making a subsequent import decision.
2. collector.py:472-478 selects ordinary partial packs when at least one translation exists, provided there is no receipt and no complete ready response.
3. collector.py:510-524 imports those partial responses with require_complete_packs=False and ops_receipts=None.
4. collector.py:525-528 reports that a partial ordinary import committed, but does not add a dispatch receipt for the imported subset.
5. workpack/importer.py:913-930 assigns imported translations a new status (normally DRAFT, or FLAGGED/DRAFT for validation outcomes); :940-949 upserts the translation with its import origin; :955-958 changes the workpack status to IMPORTED.
6. manifest.py:160-202 compares live status, origin, prior English hash, source snapshot, and context against frozen prior_* bindings. The first local Mimi import changes at least status/origin (and potentially the EN hash), so target_state(..., check_live=True) raises linked target drift on retry.
7. collector.py:363-380 invokes the live check for each unreceipted ordinary pack and also requires the workpack status to remain OPEN. The partial importer has already changed it to IMPORTED.
8. auto_flow.py:1125-1137 enables partial collection in the single-worker Agent case or when --finalize-partial is used; :1141-1159 closes/releases the dispatch after the successful partial commit. That close is not atomic with the SQL import transaction.

### Sandbox reproduction

A synthetic Hybrid dispatch with two parent batches was created. One ordinary pack with multiple entries was selected and a single valid checkpoint was written for its first entry using protocol.checkpoint_binding_for().

First call:

```python
rc, result, receipts = collector.collect(
    cfg, glossary, directory, run, manifest_sha, state,
    dry_run=False,
    require_all=False,
    include_partial=True,
    tolerate_live_writes=True,
)
```

Observed:

```text
first_rc 0
partial_commit True
pending 5
receipt_count 0
```

A second identical collector.collect() call raised:

```text
ValueError: character_Unit_103601_p01_g0001_cfd6c9e8533e:
linked target drift for 2825670c2e4552bbca021818e50620f949c10ee278247e02f2b04a88b252f94f
```

The temporary regression test passed (1 passed in 0.36s), asserting the first partial commit and second-call exception.

### Why this matters

This is not merely an API edge case. The normal auto-flow sequence commits the database transaction first and only afterward saves dispatch state as CLOSED and releases the active pointer. A process interruption between those operations leaves an active/published dispatch whose database already contains partial translations and an IMPORTED workpack, but with no dispatch receipt and no closed state. The next auto-collect/apply or resume/verify path reaches verify_pending() and refuses to continue.

The observed behavior is fail-safe rejection rather than a duplicate import, but it is still a recovery dead-end: retrying collection alone cannot progress. It is also possible during ordinary repeated incremental PARTIAL runs, not only a crash.

### Recommended correction

Make partial-commit state explicit, durable, and idempotent. Options:

- Persist a distinct partial ops receipt or per-target outcome record atomically with the partial translation writes. Include accepted target IDs and a digest of the exact partial payload.
- Keep workpack state distinguishable from fully imported until finalization, rather than requiring OPEN after partial writes.
- Teach verify_pending() to validate immutable dispatch membership/binding separately from the live translation state, accepting only the exact Mimi-owned partial outcomes proven by a partial receipt.
- Add a crash/restart test between SQL partial commit and dispatch close, then retry collection and finalize the remaining entries without allowing unrelated external edits.

Do **not** solve this by broadly disabling check_live; that would weaken protection against genuine external edits.

---

## S2-02 — A ghost .collected_packs.json ID silently causes the standalone worker to skip an unreceipted pack

**Severity:** P2 — segment/pack can become unprocessable until marker repair  
**Confidence:** confirmed behavior reproduced; trigger requires stale, manually altered, or otherwise incorrect marker

### Code evidence

1. protocol.py:1313-1323 reads .collected_packs.json and checks only that the top-level value is an object and collected_pack_ids is a list of non-empty strings. It does not verify each ID against the current frozen assignment or a committed DB receipt.
2. protocol.py:1355-1374 builds the active segment index. At :1361-1364, any workpack_id found in the marker is treated as collected: collected_count increments and every entry in that pack is skipped without inspecting checkpoint files.
3. agent_job.py:338-340 and :378-380 use the same marker for Hybrid observation. A matching ID causes the observer to count all entries as collected elsewhere and suppress candidates.
4. health.py:903-925 detects IDs listed without a committed DB receipt and reports ghost_sync. This is diagnostic only; the standalone worker does not consume the health result or reject that marker.
5. agent_job.py:42-55 treats read/decode/type failures as an empty set (fail-open for observation), while protocol.py:1317-1322 raises for malformed JSON/schema (fail-closed for the worker). health.py:645-658 separately reports corrupt marker files.
6. protocol.py:285-289 protects the marker from the helper's own save path, but does not authenticate it against external/manual edits or stale restores.

### Sandbox reproduction

A temporary Agent Job root was created with an empty results/ directory and this assignment:

```python
job = {
    "worker_id": "b01",
    "packs": [{
        "workpack_id": "WP_GHOST",
        "segment_id": "w01",
        "entry_ids": ["ENTRY_1"],
    }],
}
```

The marker was written as:

```json
{"version": 1, "collected_pack_ids": ["WP_GHOST"]}
```

Then protocol._read_collected_pack_ids(root) and protocol._scan_agent_index(root, job, segment="w01", collected_pack_ids=ids) were called.

Observed:

```text
segment=w01
active_packs=1
pending_count=0
collected_count=1
```

There was no receipt database in this isolated worker test and no checkpoint file. The marker alone caused the pack to be skipped.

A second test wrote malformed JSON (`{broken`). agent_job._read_collected_pack_ids(root) returned an empty set, while protocol._read_collected_pack_ids(root) raised JSONDecodeError.

### Impact and boundary

The marker is used by the worker as an authoritative skip list, not merely a progress hint. A syntactically valid stale/ghost ID can therefore turn a still-open pack into a worker-side “already collected” pack. Health raises a warning but does not enforce a repair barrier. The collector receipt inventory remains authoritative for DB imports, so this finding does **not** show an unreceipted pack being silently imported; it shows the worker can stop producing the response needed to collect it.

The normal collector sync path writes marker IDs from known receipts (collector.py:647-653). Thus the reproduction requires the marker to be wrong: manually edited, restored from a stale backup, or otherwise corrupted into valid JSON. This is a defensive-integrity gap, not evidence that the normal sync routine spontaneously generates ghost IDs.

### Recommended correction

- Reject marker entries that do not belong to the current frozen assignment/active batch, and do not let marker contents independently authorize a skip.
- Prefer treating the marker as an advisory cache and reconcile it against receipt provenance before the worker skips a pack.
- Make health's ghost_sync state actionable: require repair/reconciliation before dispatch resumes.
- Consolidate marker parsing or ensure the observer and worker produce consistent, surfaced fail-closed results.
- Add tests for ghost IDs, IDs from another batch/segment, malformed JSON, wrong version, duplicate IDs, and interruption during marker replacement.

---

## S2-03 — render_html() performs a second global replacement through already-inserted snapshot data

**Severity:** P2 — dashboard rendering/availability  
**Confidence:** confirmed and sandbox-reproduced

### Code evidence

1. dashboard.py:70 contains literal JSON script placeholders, including LIVE_CONFIG.
2. dashboard.py:594-595 correctly escapes <, >, and & in serialized JSON to prevent script-element termination.
3. dashboard.py:850-856 performs sequential whole-string substitutions:

```python
HTML.replace("SNAPSHOT", _json_script_payload(view)).replace(
    "LIVE_CONFIG", _json_script_payload(live_obj)
)
```

4. The second replace() scans not only the original HTML template but also the snapshot JSON inserted by the first replace(). Any snapshot/user/filesystem string containing the literal LIVE_CONFIG is replaced by the serialized live-config object.
5. health.py:1163-1172 builds broken-archive diagnostics using path.name; dashboard.py:628-634 copies broken_archives/inbox diagnostics into view["globalIssues"]. Thus an inbox ZIP filename such as LIVE_CONFIG.zip can reach the vulnerable snapshot field.
6. The dashboard JavaScript parses the snapshot JSON before initial rendering (dashboard.py:73). The replacement makes that JSON invalid.

### Sandbox reproduction

Called the actual renderer:

```python
html = dashboard.render_html(
    {"globalIssues": [
        "Inbox ZIP error: LIVE_CONFIG.zip: invalid archive"
    ]},
    live_config={
        "live": True,
        "apiUrl": "/api/health",
        "token": "SECRET",
    },
).decode()
```

The embedded snapshot became:

```json
{"globalIssues":["Inbox ZIP error: {"apiUrl":"/api/health","live":true,"token":"SECRET"}.zip: invalid archive"]}
```

Parsing it with json.loads() raised:

```text
JSONDecodeError: Expecting ',' delimiter: line 1 column 38 (char 37)
```

This was a direct call to the actual renderer, not a hypothetical browser parsing difference.

### Impact and security boundary

An accidental or crafted inbox filename containing LIVE_CONFIG breaks the snapshot JSON and prevents the dashboard from initializing. The substitution also injects the serialized live config object into snapshot data; in the demonstrated case this includes the in-page health token value. The evidence establishes same-page data corruption and availability failure, **not** token exfiltration to another origin, script execution, or XSS.

### Recommended correction

Use a single-pass replacement against the original template only (for example, a callback that maps each exact template sentinel to its value), or a proper templating mechanism. Never run later global substitutions over data inserted by earlier substitutions. Add regression cases with LIVE_CONFIG, SNAPSHOT, quotes, <, >, &, and adversarial filenames in all dynamic snapshot fields; parse both embedded JSON payloads after rendering.

---

## 4. Additional confirmed behavior and hardening gaps

### 4.1 .collected_packs.json sync failure is downgraded to a diagnostic

collector.py:634-655 attempts to synchronize receipt IDs into each affected Hybrid Agent batch folder. OSError/ValueError is caught and appended to diagnostics; the code does not directly set cleanup_pending, errors, or a nonzero status. The eventual return code is based on validation flags/holds and archive cleanup (collector.py:657-668), not the marker-sync diagnostic itself.

This means a collection can have a committed DB receipt while the Agent skip marker is stale. In a mixed-lane run, a not-yet-started Agent segment may process a pack already collected by ZIP/GitHub. Receipt inventory prevents a second import and rejects differing canonical response hashes (collector.py:299-306), but unnecessary duplicate work and a later cross-lane conflict can result.

I exercised the exception path by monkeypatching agent_job.sync_collected_packs to raise OSError after a receipt existed. The receipt remained and a diagnostic was emitted. The synthetic fixture also had unrelated hard validation flags, so I did not isolate a clean-packet final return code of zero. Classification: confirmed non-fatal diagnostic behavior; clean-success status impact not independently isolated.

**Recommendation:** treat failed marker synchronization as an explicit recoverable bookkeeping state (cleanup_pending/retry-required), and surface it distinctly in health/dashboard.

### 4.2 Partial import is not represented by a partial ops receipt

This is the core of S2-01: the ordinary partial path passes ops_receipts=None (collector.py:517-524), whereas complete responses receive receipt metadata through inventory()/importer (collector.py:495-502; importer.py:960-970). This leaves no dispatch-level idempotency record describing which subset of a pack was already imported.

---

## 5. Areas investigated with no confirmed bypass found

These are negative findings for the supplied snapshot and exercised paths, not proof that no future regression is possible.

### 5.1 Nested Hybrid partitioning and worker/segment identity

- capacity.partition_nested_hybrid() (capacity.py:151-207) assigns parent batch IDs b01..bM, globally increasing segment IDs w01..wN, and places each pack in one segment. The docstring states the conservation invariant.
- tests/test_pr7_multiworker_hybrid.py::test_nested_partition_conserves_each_parent_batch passed.
- auto_flow.py:924-934 deliberately flattens bounded nested output into selected_packs and filters packet/assignment maps to retained IDs.
- manifest.freeze records worker segments and their parent batches (manifest.py:663-711), with per-batch assignment membership at :710-763.
- No lost or duplicated pack membership, duplicate segment ID, or cross-batch segment collision was reproduced.

### 5.2 Receipts, target IDs, frozen manifest bindings, and cross-lane conflicts

- manifest.freeze rejects linked target overlap between selected packs (manifest.py:500-518).
- collector.inventory verifies receipt manifest/binding/worker/target IDs against the frozen manifest (collector.py:271-298).
- It rejects multiple different canonical response digests for the same workpack across delivered lanes (collector.py:281-283) and rejects later candidate content that disagrees with an existing receipt (collector.py:299-306).
- Identical canonical responses collapse to the same digest; I did not reproduce a false conflict for identical cross-lane output.
- tests/test_skill_receipt_target_ids.py passed in the focused suite.

### 5.3 Worker protocol, _out.txt block parser, standalone import

- protocol.py imports Python standard-library modules only; it has no mimi package or relative imports.
- An isolated copy of protocol.py was run as worker.py under python -I with PYTHONPATH unset; --help completed successfully.
- The _out.txt protocol is deliberately fail-closed: block payloads start with a lowercase 8-hex @batch marker; duplicate/malformed slot and clause markers are rejected; a required @end terminator is enforced and post-end content is rejected (protocol.py:2201-2337).
- _step_agent() selects block mode only when the first non-empty line begins with @, then validates payload structure (protocol.py:2538-2569).
- @N.K skill-clause merge logic is separate from ordinary slots and rejects clause syntax outside skill packs (protocol.py:2340+).
- No block-parser bypass was reproduced in the targeted tests. The longer tests/test_worker_protocol_v2.py suite timed out, so broader regression coverage remains incomplete.

### 5.4 Lock contention and platform differences

- Worker lock helper validates regular single-link lock files, uses nonblocking msvcrt.locking on Windows or flock on POSIX, retries recognized contention codes, and sleeps only until the requested timeout (protocol.py:404-437).
- POSIX contention/retry coverage passed in the PR 7A tests.
- The Windows branch and Windows file-sharing/deletion semantics were inspected but not exercised. No Windows-specific conclusion is made.

### 5.5 ZIP return validation — no traversal/bomb bypass found

- ZIP input is read as bytes and inspected in memory; zip_bundle.py does not extract archive members to disk.
- inspect_archive() requires one root RETURN.json, validates the run and exact frozen worker envelope, and permits only expected response paths for that worker (zip_bundle.py:59-102).
- read_member() rejects non-regular files, encrypted members, unsupported compression methods, members over their size ceiling, and compression ratios over 1000; it limits reads to ceiling+1 and verifies actual decompressed length (zip_bundle.py:105-117).
- Inbox and expanded-size budgets are enforced (zip_bundle.py:23-24 and :120-172).
- Duplicate case-folded names, unexpected members, wrong response names, and missing assigned response files are rejected. Worker-side path resolution also validates identifiers (protocol.py:347-359).
- Since member paths are not extracted, conventional ZIP path traversal is not present in this path. No malicious ZIP bypassed the envelope/member checks.

### 5.6 GitHub provenance and response verification — no bypass found statically

The GitHub board adapter applies independent checks:

- API requests use fixed endpoints and restrict redirect behavior (github.py:31-34, :85-104).
- Delivered PR identity requires the assigned branch, assigned repository ID, base main, and at most one merged PR (github.py:257-277).
- A landed PR must remain within pinned history; correction PRs require a maintainer merge. Changed-file set/status and PR tree blobs/modes must match the merge tree (github.py:279-311).
- Collection verifies the published commit is an ancestor of main, checks immutable published input hashes, limits response paths to assigned workers, and compares each main-tree response blob with the verified PR blob before parsing (github.py:313-376, :379-396).

I found no obvious branch/repository/merge-tree/provenance bypass in these checks. This is static analysis only; no credentialed live GitHub workflow was tested.

### 5.7 Reset path confinement — no confirmed escape; TOCTOU remains a hardening hypothesis

- Reset target creation resolves/checks the target, rejects symlink targets, dangerous root/home/project ancestry, and overlap with protected assets (reset.py:172-187).
- Agent Job Root is also constrained against protected paths (manifest.py:73-93).
- Reset discovery treats known dispatch roots and marked worker/batch directories as managed (reset.py:229-273).
- Destructive execution requires confirmation, takes the Mimi operation lock, and orders SQLite main DB deletion before sidecars to reduce Windows file-lock problems (reset.py:708-796).
- _delete_target rechecks whether the leaf itself is a symlink and validates file/directory type before deletion (reset.py:633-651).
- Focused reset tests passed (10 tests, included in the 68-pass run).

**Unverified hypothesis:** deletion is path-based rather than descriptor-relative. A local actor able to replace a parent path component between planning and shutil.rmtree() might create a TOCTOU redirection window. I did not reproduce such a race; the operation lock serializes Mimi commands but does not constrain an independent local filesystem actor. Treat this as hardening work, not a confirmed path-traversal finding.

### 5.8 Live health server security and lifecycle

The inspected implementation is materially sound on the requested threat surface:

- Server binds exactly to 127.0.0.1, uses a randomized 32-byte URL-safe token, and validates loopback peer plus exactly one Host header matching 127.0.0.1:<bound-port> (health.py:1912-1939; :1827-1836).
- API fetch requires one exact X-Mimi-Token and uses secrets.compare_digest; cross-site Sec-Fetch-Site values are rejected (health.py:1892-1906).
- POST, PUT, DELETE, PATCH, OPTIONS, and HEAD return 405; only GET inspection paths exist (health.py:1838-1866). No CORS allow-origin header is added.
- CSP constrains script/connect/base/form/frame behavior (health.py:62-66; :1789-1809; :1882-1889). Responses include no-store, nosniff, no-referrer, and frame-deny headers (health.py:1789-1811).
- Dashboard dynamic display uses DOM element creation and textContent; no innerHTML/outerHTML/insertAdjacentHTML sink was found in the inspected script. GitHub read token is kept in tab memory, input is cleared immediately, and fetches omit credentials, reject redirects, and send no referrer (dashboard.py:470-503).
- stop() closes the socket and joins the server thread with a 2-second timeout; the lifecycle test invokes stop() twice and asserts return under one second. Focused PR 7B health suite passed (38 tests).
- No Host-header bypass, missing-token access, cross-site fetch, write-method mutation, CORS exposure, or shutdown hang was reproduced.

The confirmed LIVE_CONFIG placeholder collision (S2-03) is the concrete dashboard defect found.

---

## 6. Suggested regression tests

1. **Partial crash recovery:** commit one PARTIAL ordinary pack, simulate termination before save_state(CLOSED)/release(), then invoke collection again. It must continue without accepting unrelated external target drift.
2. **Ghost collected marker:** for an assigned but unreceipted pack, write its ID into .collected_packs.json. The worker must not silently skip it. Health must expose an actionable repair state consistent with worker behavior.
3. **Malformed marker parity:** test corrupt JSON, non-object JSON, non-list collected_pack_ids, non-string members, duplicate IDs, unknown version, and IDs from a different batch/segment. Observer and worker should return the same surfaced fail-closed outcome.
4. **Marker sync failure retry:** force marker write/lock failure after a successful cross-lane receipt. Collection must remain visibly bookkeeping-pending and expose a deterministic retry.
5. **Dashboard placeholder collision:** render dynamic snapshot fields containing LIVE_CONFIG, SNAPSHOT, a filename LIVE_CONFIG.zip, quotes, <, >, and &. Both embedded JSON payloads must parse after rendering.
6. **Windows lock CI:** run competing process locks on an actual Windows runner, including zero-length lock file, timeout, process crash, and delete/reopen cases.
7. **Reset parent reparse tests:** on Windows, test junction/reparse-point parent replacement around a prepared reset plan; on POSIX, test parent-symlink swap. These are hardening tests, not proof of an exploit.

---

## 7. Final assessment

The central architecture is appropriately fail-closed in several high-risk areas: immutable dispatch manifests, unique linked-target membership, receipt digests, constrained ZIP input, strict GitHub PR/merge provenance, worker path validation, and loopback dashboard access. The main weakness is **convergence across state layers**, not a broad security bypass.

The highest priority is S2-01: partial data is committed without a corresponding partial receipt, while future collection insists the original live target state still exists. That combination makes crash recovery non-idempotent. Next, harden .collected_packs.json so a local marker cannot independently suppress unreceipted work, and make dashboard template substitution single-pass.

No claim is made that the incomplete worker-protocol suite or the unexecuted Windows path passed. Those should be covered by CI before treating Segment 2 as fully verified.
