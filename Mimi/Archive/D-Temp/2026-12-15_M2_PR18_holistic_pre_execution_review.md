# Independent holistic pre-execution review — Mimi M2 / Draft PR #18

**Date:** 2026-12-15 (Asia/Jakarta)  
**Repository:** `ImaterialC/Leave-it-to-Mimi`  
**PR:** #18, `feat/m2-folder-docs-html-ledger`  
**Pinned base:** `95e8cc4a0a279724689d08ed3258e77b9f8cfce9`  
**Pinned head:** `e7d55f617cbeb2e00c13ca36c9a8da1194fab644`  
**Plan:** `ImaterialC/Kyouka-Reference` @ `460cf64a`, blob `91ea6fbb22e926647c1d3c49e0ee7f1bf318323f`  
**Review disposition:** **REVISE — NOT READY FOR CORE IMPLEMENTATION AS WRITTEN**  
**Merge disposition:** **HOLD — retain Draft; no authorization to merge**  
**Review type:** Read-only independent design and source audit; no repository or live translation-tree changes.

## 1. Executive decision

The remediation direction is broadly consistent with the ratified architecture, and the Lead's four revision deltas address real defects in the original plan. However, incorporating those four deltas literally is not sufficient to establish the end-to-end guarantees. In particular, the proposed timestamp and event-child protections do not establish the promised immutable historical cutoff; a selective scan can be mistaken for a complete authoritative corpus; and workflow replay may assign a review to content it never reviewed.

The findings below are **additional or residual design blockers**, not a claim that the proposed fixes have already been implemented. The original audit's 14 P1 and six P2 items remain open until implemented and verified. Do not add the counts below to the original audit count as if all findings were independent implementation defects.

| Priority | Additional/residual finding | Required action before implementation |
|---|---|---|
| P1 | R01 — UTC finality under clock rollback | Resolve the incompatibility between read-only exports, wall-clock finalization and rollback; adopt a provably sealed watermark contract. |
| P1 | R02 — event graph sealing and explicit historical inserts | Choose a real commit seal, with correct ancestor joins and insert-order invariants. |
| P1 | R03 — transaction-prefix and snapshot publication boundaries | Define which event IDs are valid historical cutoffs; prevent unpublished snapshot reconstruction. |
| P1 | R04 — writer clock coverage and error recovery | Centralize event append semantics; cover lease, abort, review, seed, archive and migration paths. |
| P1 | R05 — scan authority and scope changes | A nonempty scan and matching configured output do not prove authoritative coverage. |
| P1 | R06 — cache reuse, identity changes and absence | Reconstruct complete occurrence evidence before mapping; separate absent, unknown and not-in-snapshot. |
| P1 | R07 — edit/move classification and raw byte evidence | Correct multiplicity and location pairing; preserve encoding/scope evidence; do not guess moves. |
| P1 | R08 — approval replay is not content/revision binding | Specify the content/revision/context identity, replay invalidation and restore policy. |
| P1 | R09 — snapshot, corpus and Git provenance | Do not stamp stale/mixed/unverified evidence with a clean-looking commit. |
| P1 | R10 — release verifier soundness and canonical write boundary | Use a restricted, fail-closed recognized workflow grammar; verify real paths and all relevant pack operations. |
| P1 | R11 — strict schema and DR-09 at all public boundaries | Define real validation parity, sanitized errors, metadata trust, and reject invalid output before replacement. |
| P2 | R12 — checkpoint consistency and output races | Clarify quiescence and errors; preserve per-file atomicity without promising an atomic generation. |
| P2 | R13 — scale, migration, and cross-wave sequencing | Test full corpus-like shapes, legacy upgrade histories, and complete wave dependencies. |

**Recommended release decision:** ratify a narrow written plan amendment covering R01–R11 before coding those affected sections. R12–R13 should be scheduled in the same remediation cycle. No new M3/M4 work is justified. In particular, do not implement a generic PowerShell interpreter, full XUAT runtime emulation, or a second translation repository as a solution to these findings.

## 2. Evidence, scope and limitations

### 2.1 Directly retrieved

- [Draft PR #18](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/18): connector metadata independently matched the exact base/head, open/draft/unmerged state, and 26 modified/added files.
- [Pinned comparison](https://github.com/ImaterialC/Leave-it-to-Mimi/compare/95e8cc4a0a279724689d08ed3258e77b9f8cfce9...e7d55f617cbeb2e00c13ca36c9a8da1194fab644): three commits ahead, zero behind; merge base matched `95e8cc4a...`. The returned change list does not include migrations `0001`–`0006`, master read-only adapters, `regex_rules.py`, or `pyproject.toml`. This corroborates protected-file scope at the pinned comparison, not a new test of a future remediation head.
- [Issue #17](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/17), [Contract Tempering Addendum](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/17#issuecomment-7716403241), [Remediation Rulings](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/17#issuecomment-7719351736): read directly, including both comments.
- [Pinned remediation plan](https://github.com/ImaterialC/Kyouka-Reference/blob/460cf64a/Mimi/plans/2026-12-15_1416_plan_pr18-m2-audit-remediation.md): retrieved in full, all Waves A–D, scope, tradeoffs, protected files and handoff.
- All five ratified ADRs, pinned at PR head: [0011](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/docs/adr/ADR-0011-steward-mission-and-canonical-repo.md), [0012](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/docs/adr/ADR-0012-master-v1-bootstrap-and-crosswalk.md), [0013](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/docs/adr/ADR-0013-orthogonal-statuses-and-category-policy.md), [0014](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/docs/adr/ADR-0014-shipped-xuat-parity-and-cutover-contracts.md), [0015](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/docs/adr/ADR-0015-folder-docs-and-html-ledger-contract.md).
- Direct pinned source inspection: `0007`, `ledger/exporter.py`, substantial portions of `ledger/recorder.py`, `ledger/hygiene.py`, `state/transitions.py`, checkpoint portions of `state/db.py`, publication and timestamp call sites in `delta/engine.py`, `delta/activation.py`, `delta/crosswalk.py`, review call sites, relevant scanner and folder-doc portions, release verifier call sites, texture input schema and ledger test names. Source anchors below refer to the pinned head, not mutable main.
- [Canonical release workflow](https://github.com/ImaterialC/PriconneRe-TL/blob/master/.github/workflows/release.yml): returned default-branch file blob SHA `7d1958131255c371a303a63a255f945ed6955e04` exactly matches the Addendum. Attempting this SHA as a commit ref returned 404; it is the returned **blob** SHA. Both `Invoke-PackSrc` calls use `$excludeArgs`, whose actual contents have no `.md` rule; helper uses `Push-Location -LiteralPath './src'` and `& 7z a -tzip -mx=5 $OutZip '*' @Excludes`. This independently corroborates the current exclusion failure; the workflow was not executed or modified.
- Small independent in-memory SQLite experiments (SQLite 3.46.1) confirmed the `MAX(event_id)` late-child hole, explicit insertion into a historical ID gap, and a timestamp-cutoff change despite nondecreasing timestamps. These are minimal demonstrations of the proposed design's logical weaknesses, not execution of Mimi's test suite.

### 2.2 Not verified independently

The Lead's four `REVISE` deltas are taken from the user's supplied description; no separate full revision artifact/comment URL was supplied, and Issue #17 currently returned only its two earlier comments. The PR reviews/comments endpoints returned empty lists. I therefore do not claim to have read the original independent audit's full prose or the separate Lead revision document; I traced their described findings and deltas via the retrieved rulings and pinned plan. The Phase 3 companion specification, complete patches for all 26 files, full HTML output schema, every test body, exact CI job logs, full-corpus smoke evidence, and Google Drive backup were not independently retrieved/executed in this review. CI and smoke figures are reported by PR metadata, not certified by me. This is a holistic **pre-execution plan review**, not a full independent post-implementation audit or a merge approval.

Severity assignments and suggested design choices are my independent recommendations, not changes to the Maintainer's locked rulings. Where they would narrow or change those rulings, obtain explicit ratification rather than silently changing the contract.

## 3. ADR crosswalk and authority conflicts

| Contract | What must stay true | Review result |
|---|---|---|
| ADR-0011 / DR-07, DR-09 | Canonical repo is sole active TL source. Public artifacts, CI logs, reports and ledger exports must not leak copyrighted JP; ledger emits no dialogue. | Keep all live operations read-only; sanitize failure paths as well as successful output. R09–R11. |
| ADR-0012 / C1, C2 | Pinned master-v1/derived-v1 identity, immutable master input, audited activation/restore, no run-hash salt, no inferred official provider authentication. | H12 must not obstruct valid publication/restore; verify source capability gaps and provider provenance; distinguish active generation from snapshot ID. R03/R06/R08/R09. |
| ADR-0013 / DR-03, DR-04 | Five orthogonal axes. Quality does not imply move/runtime safety; uncertain budgets stay warnings; field-specific codec and skill mechanics review. | H03/H13 need evidence-bound quality replay, not mere timestamps; do not normalize field content or invent `PASS`/runtime parity. R07/R08/R11. |
| ADR-0014 / C3, C4 / DR-08 | Shipped-loader oracle and installed-tree cutover are deferred. Unsupported behavior is `INDETERMINATE`. | Corpus observation completeness is not loader parity. Keep runtime unknown and avoid adding a speculative parity implementation. R05/R07/R10. |
| ADR-0015 / DR-05, DR-06 | Single marker or companion notes; verified exclusion; deterministic immutable as-of JSON, many-to-many bindings, distinct content/path attribution. | Remediation direction correct; proposed seals, absence decisions and parser still need tightening. R01–R13. |

**Authority ordering:** ADRs + ratified Issue Addendum + later Remediation Rulings govern; the plan and Lead deltas are implementation guidance beneath those contracts. The Addendum explicitly rejects `--observed-at < MAX(created_at)`; the later ruling separates observation time from event time but does not explicitly say whether historical observation metadata may now be older. Wave A implies that such metadata may be supplied independently, without stating whether the old rejection persists. Ratify this distinction and update CLI help/tests. Likewise, the ruling says “strictly monotonic” but permits equality: use **nondecreasing seconds, strictly increasing event IDs**. Do not claim both strict timestamp increase and same-second equality.

## 4. Detailed findings

### R01 — P1: `MAX(created_at)` plus current wall clock cannot permanently finalize UTC cutoffs

**Basis:** Wave A H06/H07; Issue Rulings §1; `src/mimi/ledger/exporter.py:53–114`; recorder and transition clock helpers.

Counterexample independent of late children:

1. Last committed event `E1` is timestamped `00:00:00Z`.
2. At wall time `00:00:20Z`, export finalized cutoff `T=00:00:10Z`; it resolves to `E1`.
3. Clock is rolled back to `00:00:05Z` (manual adjustment, VM resume or time synchronization).
4. Writer under lock sees `now=00:00:05Z >= MAX(created_at)=00:00:00Z`, and appends `E2` at `00:00:05Z`.
5. At wall time `00:00:21Z`, export the same cutoff `T`; it resolves to `E2`. Every proposed monotonic check passed.

The reproduced miniature SQLite query returned `MAX(id)=1` before insertion and `2` after. A DB trigger comparing to SQL `CURRENT_TIMESTAMP` does not fix a rollback of the same underlying clock. Checking time against the prior **event** is not checking against previously **served cutoffs**. The plan's claim of permanent finality is therefore false under this case. Transaction-start timestamps also cannot accurately be called actual commit timestamps for transactions spanning seconds.

**Minimal design choice (recommended, requires Lead approval):** Treat event-ID cutoffs as authoritative. For permanent UTC finality without mutating a read-only export, require both `T < now` and `T < max_committed_event_timestamp` (strict, not `<=`). The latter means every subsequent event is provably later than T under enforced nondecreasing timestamps. If no later committed event exists, reject with `LEDGER_CUTOFF_NOT_FINALIZED`; offer the explicit event-ID cutoff instead. No export-side write is needed. Empty history needs an explicit policy; a timestamp with no later event cannot claim permanent finality.

Alternative if every past wall-clock second must remain exportable: persist a durable high-water seal through an explicit writer/checkpoint operation, consulted by every writer; export itself remains read-only. Do not claim support for arbitrary past seconds solely from volatile wall time. Do not silently switch to a future-clamping clock without deciding its semantics.

**Acceptance:** rollback above previous event but below already-exported T; rollback below previous event; equality; forward jump then correction; long-running writer transaction; no-event cutoff; explicit event-ID unchanged; repeat export byte comparison. Test time injection through a shared clock dependency (patching `transitions.utc_now_iso` alone does not patch `from ... import utc_now_iso` aliases in exporter/activation/engine).

### R02 — P1: The seal must cover the actual commit boundary, not the current largest event

**Basis:** H12, Lead delta 1, migration `0007`, recorder `430–512`, texture import `1252–1267`.

The Lead's column-resolution correction is essential:

| Child table | Actual ancestry to root event |
|---|---|
| `ledger_corpus_observations` | `NEW.event_id` |
| `ledger_asset_events` | `NEW.event_id`; if observation present, its `event_id` must agree |
| `ledger_observation_files` | `NEW.observation_id -> ledger_corpus_observations.event_id` |
| `ledger_asset_bindings` | `NEW.asset_event_id -> ledger_asset_events.event_id` |
| `ledger_asset_occurrences` | same asset-event join |

`event_id < MAX(event_id)` accepts a late insert when the target is the latest **committed** event. I reproduced this using an in-memory DB: root event 1 was committed, then a new transaction inserted its child; trigger accepted. Changing `<` to `<=` indiscriminately rejects legitimate children in the originating transaction. SQLite row triggers do not identify arbitrary transaction ownership or provide a native SQL commit trigger.

**Additional bypass not addressed by the Lead delta as described:** `state_events` uses explicit IDs as a historical watermark. A monotonic timestamp constraint by itself does not reject a later insert into an old unused ID (or negative/zero ID). A miniature SQLite example inserted event IDs 1, 5, then 3 at the same second; a previous event-ID-5 view can change. Auto-assigned IDs alone are not a DB invariant if direct inserts are in the stated threat model.

**Recommended simple design:** use a single explicit transaction append protocol and a *closed-world* insert seal. One option is to allocate the next event ID under `BEGIN IMMEDIATE`, insert associated ledger data first using deferred foreign keys, and insert the root event last. A trigger rejects attachments once that root exists; descendants must resolve the correct ancestor and reject missing/mismatched parent rows. This eliminates a separate mutable open-event token. Validate it with the real schema and SQLite deferred FK behavior; the current FK declarations are immediate and will need deliberate changes in unmerged `0007`, not edits to migrations `0001`–`0006`. If this protocol is undesirable, use an append-only explicit seal plus an enforceable commit invariant, not merely an application promise to seal. State root ID monotonicity needs a tested guard that permits automatic rowid assignment (SQLite BEFORE INSERT `NEW.rowid` can be undefined when unassigned; use an appropriate AFTER INSERT check excluding the newly inserted row or a controlled explicit allocation path).

Enforce one logical asset-event state per `(event_id, asset_id)` if the intended model is one state per observation. Reject event/observation type mismatch and dangling/cross-event children. Protect every unique-key `INSERT OR REPLACE`, not just primary-key replacements. `recursive_triggers=ON` and `foreign_keys=ON` are **per connection**; verify managed writers, migration and test paths. SQLite file-owner access, disabled PRAGMAs or dropped triggers cannot be made tamper-proof; explicitly state this trust boundary. If protection against accidental raw connection writes is required, use collision-rejecting BEFORE INSERT guards in addition to delete triggers. `RAISE(ABORT)` rolls back the statement, not the outer transaction: catch failures and roll back the entire logical write.

**Snapshot lock:** `delta/engine.py:1013–1069` currently marks COMPLETE before `publish_evidence`, which updates metadata and inserts source bindings (`delta/crosswalk.py:6–32`). Reordering is correct, but ensure all evidence inserts and checks have succeeded before COMPLETE, the update-to-COMPLETE is conditional on PREPARING, and active selection follows COMPLETE in the same transaction. Test mass-removal, abort, lease loss, no-op reingest, rollback restore and protected original snapshots. Do not block legitimate C2 restore by rewriting immutable snapshot rows or salting run hashes. Decide which snapshot child tables are relied on as immutable historical inputs; if not sealed, export must never depend on them.

**Acceptance:** append in transaction success; rollback and reattempt; late insertion into latest and earlier event for all five tables; mismatched observation/event; explicit historical event ID; REPLACE/UPSERT/DELETE/UPDATE paths, FK checks and pragma verification on both OSes. Include zero-child texture batch and observation with no changed assets.

### R03 — P1: Publication/activation transaction prefixes can masquerade as valid snapshots

**Basis:** `exporter.py:116–181`; `delta/engine.py:1013–1069`; `delta/activation.py:27–104`; H14 and Lead delta 3.

`select_complete` appends an `active_snapshot` event before `INGEST_PUBLISHED`. At the pinned head, `exporter` resolves any active event using the current COMPLETE row; a cutoff at the activation ID may include a snapshot whose explicit publish event lies beyond the cutoff. A cutoff in the middle of Tx 2 can also contain some workflow changes and not others, despite the entire transaction becoming durable atomically. Timestamp equality does not resolve event-ID prefixes. Migration `0006` initialized active selection from maximum COMPLETE snapshot ID without emitting an activation event; the pre-0006 fallback is a deliberate compatibility path, not permission to match NOOP or future metadata.

**Required policy:** choose a transaction/event boundary contract. If intermediate event IDs are legitimate logical replay prefixes, define precisely when publication becomes visible and guarantee every prefix is consistent (including event ordering and state updates). Simpler: expose only finalized transaction watermarks for text/all exports (reject interior cutoffs, rather than silently rounding). Preserve documented legacy IDs through a clearly specified compatibility rule; do not rewrite old event history. A post-transaction seal or marker can coexist with R02. Make new publications and active selection explicit in correct order, with no misleading intermediate state. Reconstruct only allowed snapshot publication evidence at or before the cutoff. No `COMPLETE` row may magically prove an earlier event published it. Validate active generation and event metadata types, and reject malformed or dangling selections; do not silently reinterpret corrupt modern history as a legacy fallback.

Check `--snapshot-id` before recording: a historical COMPLETE snapshot that is not the active snapshot is legal to inspect elsewhere, but cannot create an observation asserted to match the active text ledger. The Lead delta must reject the mismatch before any state event or DB mutation, under the writer lock. If generation changed during an external scan, decide whether the new generation is captured coherently or reject/retry; never combine stale bindings and current generation. `A -> B -> A` must preserve old export bytes; a latest-generation check must not break valid historic exports. For texture-only exports, define whether a present snapshot reference is included or intentionally null and whether text observation staleness is ignored; retain the explicit exemption and `--require-snapshot` behavior.

**Acceptance:** cutoff before PREPARING, inside Tx 2, at activation, at publication and final seal; no published snapshot; corrupted activation ID/detail; pre-0006 publication followed by idempotent NOOP; A→B→A with unit rename, stale text observation, mismatched explicit ID, texture-only before/after activation, snapshotless required export. Explicit nonexistent event ID (including holes) should be a typed CLI error, not the `assert ts_row is not None` path in `exporter.py:75–80`.

### R04 — P1: Clock and rollback discipline must be centralized across all writers

**Basis:** H06/H07, Lead delta 3; `engine.py:119–199,387–465,564–1073`; `transitions.py::record_state_event`; `activation.py::select_complete`; `workflow/review.py`.

The Lead correctly identifies Tx 1 and abort timestamps captured before `BEGIN IMMEDIATE`. The same pattern must be audited across every caller, including abandoned lease sweeps, idempotent NOOP branches, review import/approval/seed/archive, and direct state-event SQL inserts. A plan that changes only engine Tx 2, activation and recorder cannot justify “all writers.” `record_state_event` currently accepts arbitrary `created_at`, independently of lock ownership; transition methods use passed or wall timestamps. `select_complete` imports its clock directly. The new trigger will make forgotten call sites fail at runtime, potentially masking the intended error.

**Required:** make the public event append boundary enforce a canonical fixed-width UTC timestamp, writer-lock precondition, and nondecreasing ID/time invariants. Separate lease expiration time, observation time, actor/approval timestamps and event-order time. A transaction-scoped event timestamp is acceptable as a defined logical timestamp, not a factual wall-clock commit instant. Obtain it under the write lock. Ensure a failure to obtain a monotonic time does not leave a lease permanently stranded or falsely publish COMPLETE; if the clock is unsafe for abort, fail closed, preserve recoverable PREPARING state and give a documented recovery path. Error mapping must remain within Exit 0–8, with busy distinct from invalid state and no raw payload in error text.

**Performance:** an unindexed `MAX(created_at)` per transition and per-row trigger can become quadratic on an ingest with >100k events. Use latest-event lookup under a separately validated monotonic invariant or an indexed timestamp column, and a transaction-scoped timestamp/guard. Measure rather than assume. A trigger querying `MAX(created_at)` for every event is not equivalent to one indexed check per transaction unless indexing or an appropriate invariant is proven.

**Acceptance:** two writers contending; first lock waits across seconds; Tx1, Tx2, sweep, abort, NOOP, restore, review, approve seed, archive/unarchive, failure paths; a legacy DB with historical inversion and malformed timestamp; same-second chains; ensure original failure not masked by cleanup failure.

### R05 — P1: Scan completeness must include authoritative scope, not merely nonempty valid input

**Basis:** Wave B H08; `xuat/scanner.py:77–117,132–270,800–953`; `recorder.py:378–459`.

The proposed three conditions (nonempty files/keys or regex, no blocking anomalies, same configured output) do not prove the same corpus was scanned. Example: full canonical root previously recorded; later invoke `--tl-root` on one legitimate subfolder or an unrelated checkout with identical default configured output. Scanner resolves the canonical subpath when present but otherwise accepts the supplied root. Nonempty well-formed results pass H08 and may tombstone the rest of the corpus. Canonical root missing after a directory rename can also trigger fallback scanning of the wrong tree. `configured_output=None` and the explicit default must be normalized to the same effective policy; relative/absolute Windows spellings must not spuriously match or diverge.

**Required:** define corpus authority with a stable scope identity (canonical repository identity plus normalized repository-relative scan root, effective configured-output path, partition/discovery policy version; for non-Git staging, a deliberate scope identity). Do not store machine-specific absolute paths in exported records. A scope change must not silently compare against another scope's historical manifest. Either reject changed scope or keep its observation incomplete and require an explicit approved rebaseline; document how rebaseline is achieved, otherwise comparison to the last complete scope can permanently trap the system in incomplete mode. Incomplete observations should not destroy previously proven occurrences or mapping evidence. Missing data is unknown, not absence. Use a positive completeness result from scanner traversal and decoding rather than a negative list of known anomalies; unknown anomaly codes block completeness by default unless classified informational. Empty scans remain nonauthoritative per ruling, even if a real user intentionally deleted every file; require a separately ratified policy if complete deletion is needed.

ADR-0014: observation scope completeness is distinct from runtime parity. Rule-bearing/scope-bearing or unsupported constructs must not be promoted to loader safety; keep migration anchored and runtime `NOT_TESTED`/`INDETERMINATE` as appropriate. A regex-only corpus can be structurally scanned but may not establish the absence of effective translations if the ledger represents them; clarify exact-key occurrence scope. Maintain F-04 unchanged.

**Acceptance:** same configured output but different root/subfolder/repo; canonical path disappears; symlink/reparse; partial scan, malformed lines, regex-only, empty scan, ZIP member changes; equivalent configured-output spellings; scope switch back; approved rebaseline; no tombstone or false proof on incomplete input.

### R06 — P1: Cache reuse and asset identity are coupled to absence semantics

**Basis:** M01 + Lead delta 2, H04/H05/H08; `recorder.py:515–740,740–862,961–1030`; `scanner.py:483–638`.

The Lead correctly rejects a cache shortcut that drops unchanged files' occurrences. The harder problem is that current occurrence tuples are stored *under derived asset IDs*, not a normalized, independent file-index cache. The recorder groups by decoded key, computes whitespace forms, and chooses `text:entry:<eid>` for a unique exact match, but `text:tl:<keyhash>` for shared/unmatched/ambiguous keys. Current occurrence rows store key/value hashes, line/path/member and fingerprint—not decoded key or whitespace forms. Reusing asset-level tuples as raw parser rows can lose candidate matching, scope, duplicate conflict evidence, and shared ownership when configuration or binding context changes.

**Recommended implementation:** separate pure file observation from binding/projection. Cache only what can be rehydrated exactly for the downstream operation; include scanner/codec version, raw digest, file/member identity and effective scan policy in reuse key. Maintain complete manifest even for unchanged files, reattach all unchanged occurrence evidence, and recompute global duplicates/conflicts across cached + changed files. A prior `scan_complete=1` file manifest must be paired with the exact observation-time occurrence state, not the latest mutable/delta asset rows after an incomplete scan or a snapshot-only refresh. If safe reconstruction is not proven with existing storage, retain full scan as correctness baseline, or restrict optimization to a verified all-manifest unchanged fast path with unchanged snapshot/generation/routing policy and full evidence. Do not claim `O(1)` total file work: raw file hash reads are O(bytes), and occurrence materialization is O(occurrences); skip parsing, not reading or recomputing required global evidence. No new raw dialogue cache in public artifacts.

**Identity/removal edge (not closed by merely testing `presence_state`):** unique A can become shared A+B on a snapshot change, converting `text:entry:A` to `text:tl:<hash>` while the same file occurrence still exists. The inverse can happen on restore. The current recorder's unmatched-DB-entry logic and missing-asset tombstone loop can falsely mark `REMOVED` when only the **mapping identity** changed. Snapshot-only refresh currently plans to retain only existing PRESENT `text:entry:*`; stale `text:tl:*` bindings can survive A→B unchanged, and removed entries can be recreated as PRESENT just because DB membership exists. Under a latest-observation snapshot check this may look consistent while carrying old per-asset bindings.

**Required invariant:** track corpus presence separately from DB membership and mapping identity. `REMOVED` means proven disappearance of corpus occurrence evidence in the same authoritative scope, not loss of exact match or missing DB projection. A DB-only asset that never had an occurrence is a distinct case; a previously removed asset must stay absent until observed restoration. Preserve/refresh *all* affected text bindings under current snapshot, including shared, ambiguous and TL-only assets, or mark them unverified and fail text export until full reconciliation. When old and new identities overlap, avoid duplicate occurrence attribution and false content removal; document a deterministic reclassification lifecycle. Snapshot-only H04 must not advance content provenance or revive tombstones. For incomplete scans, do not erase old evidence on the DB-backed no-occurrence branch (even if no `REMOVED` event is emitted). For genuine restore, compare against the preserved prior content digest; identical restore vs changed restore have different quality/provenance consequences.

**Acceptance:** partial unchanged/changed file mix; unchanged duplicate conflict in another file; same snapshot but routing policy changed; all-file fast path with previous incomplete observation; file moves/deletions in cached set; exact→shared→exact, unresolved→exact, DB entry absent→restored with same or different key, repeated removal/snapshot-only/incomplete/restore cycles; no false tombstones, no stale source-version binding, no dropped occurrence refs. Compare optimized vs full-scan exports after normalizing only deliberately different event metadata.

### R07 — P1: Move/content proof still has classification holes

**Basis:** H09 Wave B; `scanner.py:483–638,680–754`; `recorder.py:740–862`; ADR-0013/0014/0015.

The plan uses unique content pairs and “same loc_set” per-location sets. Be precise: current `loc_set` is a sorted list with duplicates, not a mathematical set. If reused as-is, adding an identical occurrence in the same file changes the list and is wrongly classified as a location move. Use separate location set, location multiplicity, per-location content set or multiset, line placement and raw-byte evidence.

Counterexample: prior locations `a:A`, `b:B`; current `a:B`, `c:A`. Global unique content set stays unchanged and locations differ. Plan falls to ambiguous move with no content provenance change even though the stable location `a` changed its effective content. Another: two distinct values exchange positions on different lines in the **same** file; same location set, same per-location content set and count, but changed order. Under ordered loader semantics this may change first registration/reverse behavior. Do not label this a proven `LINE_SHIFT` or preserve claimed approval solely because sets match. Ambiguity is not proof of either edit or pure move; explicitly define conservative `OBSERVED/AMBIGUOUS` semantics and quality handling when proof is unavailable. For retained locations compare stable per-location content; when conflicts/order can affect behavior, use conservative unresolved classification, not an M2 parity oracle.

**Raw evidence trap:** scanner first decodes raw bytes (UTF-8 or BOM-aware UTF-16, with hazard handling), then calls `split_xuat_lines(text)`, and passes decoded `raw_line` strings to the parser. Hashing `raw_line.encode('utf-8')`, using Python `splitlines()` indiscriminately, or reconstructing line endings after decode is **not** a hash of exact original line bytes. Define an encoding-aware byte-line splitter consistent with XUAT physical line semantics (CR, LF, CRLF as applicable; UTF-16 code units and BOM; EOF without EOL). Do not change existing decoded key/value or F-04 behavior. For hazards or uncertain mapping, store no raw proof and never infer a byte-preserving move. Include scope directives in the decision: identical line bytes moved between different active scopes are not evidence of unchanged effective meaning. Likewise distinguish ZIP member moves vs outer-file moves. A byte-identical occurrence transfer is not a verified whole-file MOVE_ATOMIC or runtime parity result.

The plan explicitly calls a single-to-single move with different raw bytes `CONTENT_EDIT`. Specify how same-location raw-byte-only changes are classified; distinguish line-ending/encoding formatting changes from semantic translation changes, rather than treating every raw difference as semantic edit or silently ignoring it. Adopt the Lead's conservative attribution rule where required; document its scope. Do not advance `last_path_move_commit` on an unproven move accompanying a content edit. The pinned recorder does so on single-location edits; fix both branches. Use full digest validation (lowercase hex, not just length) and deterministic serialized tuples, not delimiter concatenation vulnerable to ambiguity.

**Acceptance:** mixed moved+edited stable location; cross-file swap, same-file conflicting duplicate reorder, multiplicity-only change, same-line EOL/BOM/UTF-16 changes, ZIP member, no EOL, scope change; unchanged duplicate order; distinct content vs path provenance; mechanics and runtime status unchanged only when legitimately independent.

### R08 — P1: Workflow replay needs content/revision identity, not only an asset event epoch

**Basis:** H03/H13, M03; `exporter.py:183–244,375–422`; `transitions.py::transition_work_state`; ADR-0012/0013.

The plan filters `entry_work` events before `last_content_edit_event_id`. Current replay is keyed globally by `entry_id:source_version_id`, then applied to a text asset. An epoch belongs to an **asset**, while multiple projections or binding changes can involve the same work entity. A shared replay cache with a single per-entity epoch can either discard valid reviews for another asset or leak old approvals. Replay must apply the epoch per asset/binding, with deterministic behavior for multiple candidates. Do not infer quality from a candidate-ambiguous binding.

More importantly, a later workflow review of a selected revision does not automatically prove that the currently observed TL value is that revision. Example: old selected revision `A` is approved; TL checkout is changed to `B` and recorded as CONTENT_EDIT; workflow is subsequently reviewed/approved for `A` without changing the checkout. A timestamp filter alone treats later approval as quality PASS for observed `B`. Conversely, a review of `B` before merge/reconcile can be valid evidence for `B`, yet a subsequent observation epoch excludes it. This exposes a contract distinction: workflow review of DB revision vs quality of observed repository content. Specify and freeze the relationship (revision ID and a field-appropriate content/context/mechanics/policy digest or explicit verified reconciliation). If no proof exists, leave observed quality conservative rather than equating time order with content identity. Do not join mutable current revisions or work rows on historical export.

**Pinned replay defect beyond explicit UNTRANSLATED:** the `FLAGGED`, `DRAFTED`, and `NEEDS_RETRANSLATION` branches clear approval fields but do not clear review fields, and projection only replaces review fields if non-null. Operational transition logic clears reviewed context when leaving valid review. A stale reviewer can survive a demotion. Decide whether fields mean current-valid review or historical last-reviewed; H03 requires clear on invalidation, so current fields must not fall back to stale stored values. Same-state `REVIEWED -> REVIEWED` can be a genuine new human review and `DRAFTED -> DRAFTED` can be a new revision: ignore only known informational reasons, not all equal states. Verify all initialization/unarchive/revert paths and explicit `UNTRANSLATED`. If a pre-M2 event lacks evidence, use the Addendum's safe fallback only within its intended provenance meaning; do not synthesize content proof.

`folder_notes.py:220–287` currently counts the latest stored asset rows, excluding REMOVED; reusing only `_replay_entry_work_events()` risks differing epochs, binding rules and cutoff validation. Extract one historical text projection and reuse it for both exports and folder counts, with explicit PRESENT/primary-folder counting semantics (asset counts vs occurrence counts). Current folder docs also mix live scanner counts with optional historical ledger counts; label the distinction and cutoff, rather than implying the whole note is an as-of artifact.

**Acceptance:** old review followed by content change; later review of wrong revision; valid review of changed content; same-state real human review; same-state delta info; FLAGGED/DRAFTED/NEEDS_RETRANSLATION/UNTRANSLATED clearing; missing/reinitialized work; shared/global and ambiguous binding; A→B→A, mechanics evidence loss, unit rename; folder counts agree with same-cutoff projection for PRESENT assets, not an independent reducer.

### R09 — P1: Provenance must bind to evidence actually observed

**Basis:** M02/H04/H08/H09/H10/H14; `recorder.py:96–132,378–430,740–862`; `exporter.py:284–291`; ADR-0011/0012/0015.

`git status --porcelain` added after scanning is insufficient if the checkout changes mid-scan or between status and HEAD resolution. Explicit `--tl-commit` currently bypasses auto HEAD lookup; `--no-git` can still carry an explicit hash. A supplied SHA is not proof the scanned bytes came from that commit. Git may report a clean checkout while ignored/untracked relevant files, submodule contents or checkout filters/CRLF affect observed bytes. Status must cover the real scan root and relevant file policy; compare HEAD/cleanliness and manifest before/after observation, or use a demonstrably stable read-only checkout/capture. Check subprocess exit, timeout, malformed result, missing Git, unsafe ownership, and output bounds. Use conservative unverified provenance when proof is missing; never automatically authenticate provider labels or original author.

A clean status transition without changed content can change evidence confidence; current text `same_exact` excludes provenance status (and some other exported fields). M02 alone may not produce the downgrade in the ledger. Include every material projected/evidence field in unchanged detection, with explicit separation of observation metadata vs asset provenance. A later clean HEAD cannot retroactively prove earlier dirty content changes. Similarly, `first_seen_in_repo_commit` should not backfill a prior unverified first observation as if its date/commit were known without proof. A scan compared to a prior different commit or branch only proves the observed state differs; the actual last change may have occurred in an intervening commit. Define `last_content_change_commit` as observed endpoint attribution if history is not traced; do not present it as an exact Git-authorship fact.

Wave B H04 proposes latest non-null `tl_commit` globally: if newer full scan is dirty/unverified and records null, fallback to old non-null commit mislabels current corpus. Inherit commit only for *snapshot-only* observations that carry the same proven corpus evidence, not unknown/incomplete/new scans. Require clear distinction between claimed commit and verified commit. Snapshot-only after changed mapping still needs R06. Texture import commit is a separate external provenance source; no text corpus proof implied by texture metadata. External texture input is not trusted as human/official authentication merely because the supplied enum is valid; specify passthrough as provider assertion vs Mimi verification. Preserve `original_author="unknown"` and `original_translated_at=null` when attribution is unproven.

**Acceptance:** explicit wrong SHA, no-git with claim, dirty tracked, relevant untracked/ignored, HEAD/status changes during scan, clean→dirty→clean same content, clean after dirty edits, snapshot-only after dirty scan, commit null fallback, external provider assertion. Verify no false provenance promotion, no wrong top-level `tl_commit`, and stable old cutoffs.

### R10 — P1: Release verification requires a sound bounded grammar and real target mapping

**Basis:** H01/H02/M04/M06; Wave C; actual canonical release workflow; `folder_notes.py:399–501`, `release_check.py:120–353`.

Statement-order scanning is an improvement but insufficient to prove arbitrary PowerShell. The actual workflow is YAML with multiple independent `run: |` blocks, environment, checkout, a helper defined inside the packaging step, `try/finally`, `Push-Location -LiteralPath`, two assignment-form helper calls (`$origInfo = Invoke-PackSrc ...`), and an external conversion script between calls. A global regex/statement scan across YAML is unsound: comments, here-strings, unrelated steps, conditional branches, function definitions not invoked, alternate shells, `working-directory`, `defaults.run`, scoped variables and dynamic commands can manufacture false evidence. A naive scanner may also fail to understand the legitimate workflow, making even a correctly excluded future version permanently unverifiable.

**Simpler bounded design:** recognize a small, explicitly documented supported packaging workflow shape. Extract actual relevant YAML step boundaries (without a general YAML runtime dependency); accept only recognized literal structure and conservative symbolic bindings. Track each invocation's arguments, working directory, parameter arrays, actual `7z a` command and statement order. Reject unsupported constructs that can affect pack roots/excludes/artifact selection, alternative packers or unknown packaging paths; never treat text in unrelated commands or conditionally unexecuted branches as proof. Real workflow's known unrelated complex logic can be handled via a narrow reviewed shape/contract, not broad guessing about arbitrary scripts. Consider a reviewed workflow/helper content digest allowlist coupled with strict checks on the exclude-list insertion, with documented re-review on unsupported changes. This is a proposed alternative, not authority to require canonical repo changes in M2. Optional isolated 7-Zip dry fixture can validate supported glob semantics in tests; do not add a runtime dependency or execute live workflow.

Root and target mapping: scanner yields paths relative to resolved **scan root** (often `src/BepInEx/Translation/en/Text`), while folder output may be elsewhere in repo and archive root is `src`. Use actual output path -> actual containing canonical repo root -> repo-relative target -> per-archive relative path; do not use scan-relative path or `.lstrip('./')` as normalization. For a target outside an archive input domain, prove it is outside every archive (including alternative archive roots/listfiles) rather than blindly requiring a meaningless exclude. Check both generated and existing companion names when relevant. For standalone verification without a concrete target list, state whether it proves general recursive `.md` exclusion or just sample paths; avoid treating sample coverage as universal proof. Require canonical repository workflow for in-repo output, including worktrees (`.git` file), nested roots, sibling output, Windows case-insensitive path identity; fail closed when root authority is ambiguous. If canonical repo has no release workflow or lacks exclusions, refuse in-repo writes. Staging outside may warn without pretending verified.

Additional Windows traps: reject ADS (`name.md:stream`), reserved names, trailing dot/space aliases, casefold collisions, traversal, UNC/device path tricks and junction/reparse components; hardlink aliases need explicit threat policy. Validate full planned set and all existing marker/digest contents before the first write. Recheck relevant paths and release workflow fingerprint at publication, within documented race limits. A canonical release workflow can change after note generation: report verification of a specific blob, not perpetual future packaging safety. DR-05 requires verification before release, not one-time permanent immunity.

**Acceptance:** actual workflow blob fails Exit 7 (zero mutations); synthetic matching workflow with genuine recursive exclusion passes both calls; exclusion only in Write-Host/here-string/dead branch, late assignment, function redefinition, multiple steps with same variable, unexpected pack command, external override, root/relative path case, nonrecursive glob nested path, companion target; missing/unreadable/oversize evidence Exit 7, no selector Exit 2. Test actual archive behavior for the allowed subset on Windows where available. Verify no test needs modifying PriconneRe-TL.

### R11 — P1: Schema parity and DR-09 must cover ingestion, storage, output, and failure paths

**Basis:** H10/H11 and Lead delta 3; `schemas/texture_records.v1.schema.json`; `recorder.py:1049–1249,1293–1335`; `hygiene.py`; `exporter.py:466–491`; ADR-0011/0013/0015.

The proposed schema tightening is necessary, but parity is more than field names/types. Examples from the pinned texture schema: JSON Schema `integer` accepts a mathematically integral JSON number such as `1.0`; Python `type(x) is int` rejects it. `minLength:1` permits whitespace-only strings while runtime `.strip()` rejects/coerces them. `original_author` is optional and typed as string, not a general coercible value; current runtime converts invalid values to unknown. Optional fields must distinguish absent vs explicit null vs empty where schema differs. JSON numbers beyond SQLite INTEGER range, pathological nesting, invalid lone surrogates, and newline/control characters in IDs/paths can cause uncaught errors or SQL/serialization differences even when loosely schema-valid. Decide tighter lexical runtime policy and express representable constraints in the schemas; document JSON decoding/SQLite bounds and semantic constraints separately instead of promising literal equivalence where specifications differ. Test valid and invalid fixtures in both directions.

**Texture metadata update hole:** extending unchanged detection to include incoming original author/date/editor is not enough. Pinned recorder `1307–1315` copies prior original author/date/editor regardless of new metadata, so a changed value may produce repeated `STATUS_UPDATE` without persisting it. Define whether each field is immutable original evidence, a corrected attestation, or last-content-event metadata; for permissible changes actually persist them, otherwise reject contradictory inputs explicitly. Never rewrite prior rows. A metadata correction must not fabricate a content edit or authenticated attribution. For texture records that lack `routing_scope`/owners, do not blindly apply text-owner rules and erase valid texture unit IDs; specify external single-owner evidence and schema semantics, or explicitly scope the ruling to text. Validate category/tier/kind combinations if the contract intends them, not just independent enums. Audit actual category-policy values across routing configuration; preserve category/tier separation.

**Final export validation:** validate the fully constructed output envelope and every projected field before writing/replacing anything, including required keys, enum/type/hash/path constraints, snapshot ref, many-to-many uniqueness, correct null/empty semantics and cross-field consistency. Share small strict validators/constants between producer and consumer; do not add runtime `jsonschema` dependency. Validate persisted malformed JSON and prevent coercions (`str(list)`, `str(None)`) from laundering invalid DB evidence. Distinguish input schema from output schema; do not force a texture input wrapper to equal the full ledger envelope.

**DR-09 beyond happy path:** current guard checks forbidden field names and raw JP / individual `\uXXXX` escapes. Literal escaped surrogate pairs (e.g. `\\uD840\\uDC00` as text rather than a decoded JSON character) can evade per-code-unit checks because surrogate codepoints are explicitly skipped. Raw decoded supplementary CJK is covered; normalize/check escape pairs for literal escape representations where relevant and reject lone surrogates safely. ASCII translation dialogue can still enter allowlisted freeform fields, e.g. arbitrary `actor`, `original_author`, `editor`, `variant`, `source_table`, path, or texture hash strategy. Key blacklist + CJK filter is not proof of zero dialogue. Narrow these fields to meaningful typed metadata, identifiers and safe token/path formats; avoid importing freeform payload fields and define the trust boundary for author names. Do not promise universal semantic detection of English dialogue. Test synthetic ASCII sentinels placed in unauthorized or misused fields.

Pinned `_validate_texture_item` interpolates untrusted values into error text/detail; `_walk_payload` builds diagnostic paths with arbitrary keys, and the folder guard context can include a raw folder label. A rejection can itself leak raw JP, escaped dialogue or arbitrary source payload through CLI JSON/logs. Report safe field identifiers, index, codepoint and hash, not untrusted raw values or path components when sensitive. DR-09 also applies to CI logs, reports and generated metadata. User-authored note tails must remain byte-exact, not silently scrubbed; clarify scope of human-owned canonical notes vs public Mimi-generated artifacts, and do not copy prohibited tails into public Mimi artifacts. Preserve generated-only hygiene and refuse unsafe public outputs where necessary.

**Acceptance:** input/output validator table with null, bool, 1.0, huge int, empty/whitespace, unknown/duplicate keys, wrong nesting/types, uppercase or invalid hex, unknown enum, control chars, bad metadata, escaped/supplementary sentinels, malicious field names, malformed persisted rows; output failure leaves old output intact; metadata correction persists or rejects, repeated import idempotent; no JP or dialogue leaked via `--json`, stderr, CI, exception path or generated output. Test non-ASCII permitted metadata policy intentionally.

### R12 — P2: Checkpoint postflight, filesystem publication and atomicity

**Basis:** M05/M04; `db.py:549–604`; `folder_notes.py:370–520`; H02.

`immutable=1` assumes the DB really is immutable while read; a stamp before and after is a detection heuristic, not a lock or snapshot guarantee. Moving stamp verification into `finally` is correct but `_checkpoint_stamp()` may raise `AUDIT_UNSAFE_SIDECAR` or missing-path error instead of the intended `AUDIT_STATE_CHANGED`, masking original exception. Capture failure and postflight difference with a clear precedence rule, sanitized chained cause, and typed errors. Include DB/sidecar identity and path replacement checks; document the trusted quiescent process boundary. Do not turn the checkpoint reader into a writer/checkpointer or modify protected master read-only code. If concurrent access must be guaranteed, ratify stronger coordination rather than claiming stamps provide it.

Folder generator preplans all writes but performs individual atomic replaces; a late I/O failure can leave an earlier note updated. State that atomicity is per file, not all-folder transaction (C4 is deliberately out of M2). Avoid clobbering human changes between inspection and replace: revalidate existing raw-byte digest/identity immediately before write, reject unexpected drift, avoid rewrites when bytes identical. Verify mode switches and marker-at-line-boundary, strict header position, marker duplicates/case variants, CRLF preservation and companion existence. Scope `--dry-run` to zero writes including mkdir/temp files; decide whether dry-run in-repo should report release failure (recommended same preflight). Check filename case collisions and symlink/junction creation race at destination; error on unsafe path rather than claiming strong hostile-filesystem immunity. Ledger export should validate safe destination against protected DB/sidecars and path replacement before atomic output, not overwrite input via alias/hardlink.

**Acceptance:** concurrent DB mutation while body succeeds/throws, unsafe sidecar appears, path removed/replaced; human note edit during planning, per-file replace failure, identical rerender, marker variants, BOM/NUL/bare CR/UTF-8, CRLF and no-final-newline tail, companion mode switch; no partial generated-file contents and documented possible multi-file partial success.

### R13 — P2: Scale, test ownership and migration compatibility

**Basis:** Wave D, PR verification summary, Issue acceptance gates.

This is a cross-cutting change, not three independent waves touching different files. Waves A and B both alter migration `0007`, exporter and recorder; C depends on replay and scan scope. Avoid concurrent edits to the same files without an explicit interface freeze/owner. Parallelize independent fixtures, test design and release verifier only after scope contracts are fixed. Require core tests for transaction seals/replay and SQL smoke before handing core coding to Chores; “max 1 quick syntax check” is insufficient for trigger/schema changes (SQLite can defer column/trigger errors until DML). Chores should not first discover that the schema cannot create valid rows. Preserve the Smart/Chores division for full CI and delivery, not at the expense of testing a changed core invariant.

Because `0007` has been applied during draft local smoke, refining it in place is reasonable only if it has not been distributed as a supported schema. Any draft DB already marked 0007 will not automatically gain new columns/triggers. Require fresh isolated DBs or deliberate disposable recreation; do not silently accept schema version alone as proof the new seal exists. If actual users have persistent 0007 DBs, ratify an additive upgrade or explicit migration fingerprint check; no destructive automatic reset. Protect 0001–0006 bytes and verify all upgrade starting versions, including actual legacy history and activation fallback, not just empty DB initialization. Test `PRAGMA integrity_check` and `foreign_key_check`, all triggers after upgrade, managed connection pragmas, failure rollback and repeated migration initialization.

At full-corpus scale, avoid repeated full table scans (`MAX(created_at)`, replay per asset, duplicate occurrence lists, repeated schema walk, historical queries across event batches). Test >900 IDs (query chunking), many observations and dense same-second event histories; use `EXPLAIN QUERY PLAN` on new hot-path queries, capture timings and peak memory. Keep `legacy_decisions` sparse. Validate output size and JSON memory behavior on representative synthetic volume and full corpus local read-only smoke. Do not weaken completeness or privacy to optimize. The PR's reported smoke is evidence of existing performance, not of the new trigger/replay cost.

## 5. Original findings and Lead REVISE delta disposition

This matrix indicates whether the proposed remedy is directionally adequate or needs additional contract/design work. None is marked implementation PASS.

| Original ID | Plan response | Residual requirement |
|---|---|---|
| H01 | Ordered packaging parser | R10 restricted grammar, YAML step scope, execution/control-flow uncertainty, actual calls. |
| H02 | Archive-root/path coverage and canonical workflow | R10/R12 real output rebasing, worktree and Windows path aliases, race policy. |
| H03 | Content epoch clears review/approval | R08 evidence-bound revision/content replay, per-asset epoch and all demotions. |
| H04 | Snapshot-only carries forward corpus | R06/R09 all text mapping identities, removed and incomplete evidence, commit inheritance only for same evidence. |
| H05 | Final occurrence removal | Lead delta 3 + R06: idempotent absence/restore, mapping identity transition, no incomplete erasure. |
| H06 | Lock-time timestamp | Lead delta 3 + R01/R04: Tx1/abort, all writers, monotonic clock rollback and error recovery. |
| H07 | Observation vs event time | R01: durable finality contract and `--observed-at` ambiguity resolved explicitly. |
| H08 | Completeness gating | R05: authoritative scan identity, scope/rebaseline, unknown anomaly handling. |
| H09 | Unique content set and raw proof | R07: stable-location edits mixed with moves, multiplicity, raw encoding/scope. |
| H10 | Strict texture validation | Lead delta 3 + R11: full input/output parity, schema semantic policy, safe errors. |
| H11 | Frozen vocab/scope and texture updates | R08/R11: type/owner evidence, actual metadata persistence, category combination and provenance. |
| H12 | Recursive triggers, child/snapshot seals | Lead delta 1 + R02/R03: correct ancestry, true commit seal, historical root IDs and snapshot event ordering. |
| H13 | Genuine replay and unarchive event | R08: genuine same-state reviews, full invalidation, revision identity. |
| H14 | Snapshot required, stale observation fails | Lead delta 3 + R03/R06/R11: mismatched explicit snapshot, publication boundaries, per-asset coherence, final validation. |
| M01 | Fingerprint skip | Lead delta 2 + R06: faithful file cache/reconciliation, global conflict checks, benchmark. |
| M02 | Git status | R09: explicit claims, before/after proof, dirty/ignored/untracked, downgrade persisted. |
| M03 | Folder replay and explicit missing DB | R08: common historical projection, live scan vs historical count labeling. |
| M04 | Header and marker strictness | R10/R12: structural parsing and byte-safe write boundary. |
| M05 | Checkpoint finally + contract sync | R12: exception precedence and documented quiescent assumption. |
| M06 | Workflow exit normalization | R10/R11: typed errors and safe output, enforce vs staging distinction. |

**Lead delta 1:** accepted as necessary but not sufficient; use R02 rather than a `<`/`<=` patch.  
**Lead delta 2:** accepted; cache correctness requires R06 before any optimization.  
**Lead delta 3:** accepted; additionally R01, R03, R04, R06, R08, R11 require written invariants.  
**Lead delta 4:** accepted; replace the inaccurate Wave D list below, and keep existing integration/upgrade/trigger tests as regressions, not as substitutes for the four actual queued cases.

## 6. Corrected Wave D test requirements

The four queued cases are stated explicitly in the PR body. The plan instead lists CLI end-to-end, 0001 upgrade, append-only trigger test and NOOP fallback. Only the NOOP topic matches the real queue. The pinned ledger test file already contains synthetic dialogue-redaction and approved-path-move tests; extend them to cover the exact requested DB/revision sentinels and historical transitions rather than assuming a similarly named test closes the queue.

| Actual queued test | Minimum acceptance |
|---|---|
| A→B→A activation + unit rename | Export cutoff A before and after activation B and restore A, with mutable unit rename, exact bytes; verify active generation and stale-observation error where appropriate. |
| Pre-0006 fallback NOOP isolation | Real upgraded historical DB, `INGEST_PUBLISHED` followed by `INGEST_IDEMPOTENT_NOOP`; only publication changes selected snapshot; check cutoff before first publication. |
| Owner/scope and many-to-many | Single owner vs SHARED/GLOBAL even if one link, multiowner, no owner; frozen label policy; `EXACT_SHARED` multiple source bindings and occurrence refs, identity transitions. |
| DR-09 text export DB/revision sentinel | Synthetic safe test sentinel through DB/revision raw key/value/detail and escaped forms, prove fields omitted and errors sanitized; fail before replace for invalid allowlisted metadata. |

Retain existing and proposed integration tests: CLI record/import/export, append-only/REPLACE/all-child seals, all six migration upgrade starting versions, dual-OS file/ZIP/path safety, ui_evidence P2 existing coverage. Run regression cases from R01–R13 in addition. Explicitly update old tests that relied on backdated observation times, texture-only snapshot default behavior or wrong release exit codes; do not weaken unrelated assertions merely to get green CI.

### Minimum adversarial gate matrix

| Gate | Evidence required |
|---|---|
| G1 History | Same event-ID cutoff byte equality after legitimate writes and attempted late attachments; valid UTC under the ratified seal, rollback tests, transaction-boundary policy. |
| G2 Reconciliation | Full vs optimized scan evidence equivalence; same-scope tombstones only; partial scan retains prior proof; identity switch and restore state tested. |
| G3 Quality and provenance | Review binds verified content/context; real demotions clear stale fields; Git uncertainty preserved; no auth/move/runtime claims from weak evidence. |
| G4 Packaging | Real canonical workflow fails closed; all synthetic supported valid/invalid pack cases, actual target roots, Windows path safety, no live write. |
| G5 Schema/privacy | Strict stdlib validators vs versioned schemas, output-boundary validation, no leaked raw/escaped dialogue even on failures. |
| G6 DB upgrades | 0001…0006 → refined 0007; integrity, foreign keys, trigger DML, correct migration checks; protected base files unchanged; sparse legacy decisions. |
| G7 Delivery | Python 3.12 stdlib runtime, hygiene, ruff, full pytest, exact-head Ubuntu+Windows CI, isolated full-corpus smoke, independent adversarial audit `0 P0 / 0 P1`, explicit maintainer GO. |

## 7. Recommended amended execution plan

**Phase 0 — ratify five interface decisions:** (i) UTC finality/watermark and transaction-interior cutoff policy, (ii) DB seal/append protocol with trust model, (iii) authoritative corpus identity and reclassification/absence/restore, (iv) evidence-bound quality and provenance semantics, (v) restricted packaging grammar and input/output validation semantics. Update the plan and CLI contract before coding. These decisions are smaller than repairing incompatible independent implementations after the fact.

**Wave A — foundation:** one owner for `0007`, writer append protocol, snapshot publication/order, timestamp policy, checkpoint errors. Add minimal executable SQLite tests immediately (not deferred to final Chores). Verify migration and transaction smoke before dependent waves.

**Wave B — correctness-first corpus:** implement full-scan reducer, scope/absence/reclassification, move proof, provenance, per-asset historical projection, texture input/output validators. First demonstrate correctness with the uncached reference path; only then introduce M01 reuse with equality tests and measured performance. Coordinate shared `0007` and exporter changes with Wave A, not independent overlapping patches. Avoid raw payload persistence/public artifacts.

**Wave C — bounded verifier/docs:** can proceed in parallel on separate files once path/scope and projection interfaces are fixed. Use recognized real workflow shape, fail closed on unsupported packaging, preserve human notes bytes and enforce canonical root. Reuse common historical projection for folder statuses; clearly distinguish live scan counts.

**Wave D — independent verification and handoff:** corrected four queued tests, all original finding regressions plus R01–R13, protected-file comparison, all prior migration versions, full dual-OS CI and full-corpus isolated read-only smoke. Pin all evidence to the new exact head; publish a findings-to-tests table and actual run URLs. Chores can prepare fixtures and test matrix in parallel with core implementation, but core owner must validate schema/transaction invariants before handoff. Independent audit is performed against the final head, not the plan or previous CI.

### Non-goals and simplifications

- No full PowerShell interpreter or generic YAML engine; use supported workflow recognition and reject unverified packaging.
- No .NET parity oracle, C4 cutover harness, PNG processing, live PriconneRe-TL edits, or runtime dependency additions.
- No second translation workspace acting as canonical source; no raw decoded payload in exported cache or public artifacts.
- No speculative bulk legacy-decision backfill or unnecessary migration `0008` unless a supported 0007 has already been distributed.
- Do not build a generalized event sourcing framework if a small event-append protocol, immutable rows, common reducer and proven cutoff contract suffice.
- Do not use performance optimization as a reason to weaken proof of complete corpus or historical replay.

## 8. Lead action requested and stop conditions

**Request a revised written plan before implementation of affected core logic.** Specifically require the Smart Agent to state the exact invariant, table/transaction protocol, and tests for R01–R11; record explicit decisions for changed cutoff and attribution semantics. Accept R12/R13 as mandatory remediation-cycle quality gates. The current plan may be used as a starting point; it does not need to be rewritten wholesale.

Stop and escalate if any proposed fix requires changing a protected migration, master input safeguards, F-04 regex behavior, stdlib runtime dependency policy, or live canonical translation repository. Escalate if preserving both every past wall-clock UTC cutoff and strictly read-only export is demanded without a durable sealing mechanism, or if arbitrary PowerShell verification is demanded without a supported proof model. Do not silently downgrade these contracts.

The final merge gate remains the one already specified by PR #18: independent post-implementation audit with `0 P0`, `0 P1`, `APPROVED_FOR_MERGE`, exact-head dual-OS green CI, completed regression queue, and explicit Maintainer GO. This review grants neither permission to code unratified changes nor permission to merge.

---

**Final verdict: REVISE / HOLD.** The most important residual problems are not cosmetic: wall-clock finality, actual event commit sealing, authoritative corpus identity, evidence-bound approval replay, and sound release proof are foundational to the ADR-0015 guarantee. Resolve those interfaces now, then implement the smallest design that can prove them.
