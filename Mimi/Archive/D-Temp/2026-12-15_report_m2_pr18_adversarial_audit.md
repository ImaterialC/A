# Independent adversarial architecture and Python audit — M2 / PR #18

**Verdict: REQUEST_CHANGES — not eligible for merge**

| Metadata | Value |
|---|---|
| Audit date | 2026-12-15 (Asia/Jakarta) |
| Auditor | GPT-6.2, independent Principal Systems & Python Code Auditor |
| Repository | ImaterialC/Leave-it-to-Mimi |
| PR / Issue | [Draft PR #18](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/18) / [Issue #17](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/17) |
| Branch | `feat/m2-folder-docs-html-ledger` |
| Pinned base | `95e8cc4a0a279724689d08ed3258e77b9f8cfce9` |
| Pinned head | `e7d55f617cbeb2e00c13ca36c9a8da1194fab644` |
| Compare | [Exact base...head](https://github.com/ImaterialC/Leave-it-to-Mimi/compare/95e8cc4a0a279724689d08ed3258e77b9f8cfce9...e7d55f617cbeb2e00c13ca36c9a8da1194fab644) — 3 commits ahead, 0 behind, 26 changed files |
| CI | [49427329776](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/49427329776), both matrix jobs successful, exact PR head and base verified |
| Findings | **0 P0 / 14 P1 / 6 P2** (including one P1 database-level hardening finding, explicitly distinguished from ordinary CLI paths) |
| Execution authority | Read-only audit; no repository, Git, workflow, PR, issue, or canonical TL modifications |

## 1. Executive decision

The protected source baseline and exact-head CI gates pass. However, M2 cannot be approved: the implementation can certify an archive that ships Markdown, reattach obsolete approvals to modified text, overwrite previously observed corpus evidence during an incomplete observation, create non-monotonic event history through ordinary ingest, and change a previously finalized UTC cutoff through an allowed later write. Its texture importer is not equivalent to its published schema. Several defects are structural, not simply absent tests.

No P0 is assigned under the following severity convention: P0 means demonstrated catastrophic/unrecoverable corruption or direct forbidden payload publication in an ordinary supported operation; P1 means a concrete false-success, historical integrity, provenance, or acceptance-contract failure requiring remediation before merge. P2 is a narrower correctness, documentation, or defensive-hardening issue. Severity is the auditor's judgment, not a repository state change. Zero P0 does not imply merge readiness.

All paths and line references below refer to the pinned head unless explicitly labeled otherwise. For navigation, prepend `https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/` to a file path and append `#L<line>-L<line>`. Synthetic identifiers and strings are invented, not real game dialogue.

## 2. Evidence and verification boundary

### 2.1 Directly retrieved authoritative evidence

- Issue #17, including the [locked Contract Tempering Addendum, comment 7716403241](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/17#issuecomment-7716403241).
- Pinned ADR-0011 through ADR-0015, `AGENTS.md`, and the M2/stream/exit-code portions of `docs/CLI_CONTRACT.md`.
- GitHub's exact SHA comparison, both complete recursive Git trees (not truncated), PR metadata, and PR per-file patches. PR metadata independently established that the patch was for the requested base and head and the PR was open/draft. The patch listing contained all 26 changed paths. Findings are based on retrieved pinned source and relevant patches, not the PR description.
- Pinned production source: ledger recorder/exporter/hygiene, both schemas, folder notes/release verifier, migration 0007, targeted older migration definitions, delta engine/activation/crosswalk, state DB and transitions, relevant workflow review/batch/indexer writers, scanner, configuration and CLI. Relevant tests were inspected for coverage and migration parametrization; this was not an exhaustive line-by-line review of all historical modules or all test bodies.

### 2.2 Observed execution versus static inference

**OBSERVED — remote CI:** The actual Actions run and job metadata were fetched, not inferred from the PR summary. Both jobs report `success`, including repository hygiene, Ruff, and the synthetic test suite. Checkout logs show merge commit `9747a1c` merging the exact requested head into the exact requested base. This is a PR merge-ref execution for the pinned head, not a bare-head checkout. No pytest count is claimed because the retrieved filtered log excerpts did not establish it.

| Job | ID | Result |
|---|---:|---|
| [Validate (ubuntu-latest)](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/49427329776/job/152143026516) | 152143026516 | PASS |
| [Validate (windows-latest)](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/49427329776/job/152143026026) | 152143026026 | PASS |

**OBSERVED — independent isolated component reproductions:** Python/SQLite in-memory probes were run for SQL `INSERT OR REPLACE` trigger behavior, late insertion of children into an old event, inclusive UTC-cutoff drift, and the exact release-verifier regex/token extraction pattern on a semicolon-separated PowerShell statement. These reproduced the expected counterexamples (see findings and appendix). They are minimal component probes, not execution of the entire repository, PowerShell, or 7-Zip.

**STATIC — production findings:** All other counterexamples are source-traced demonstrations and proposed regression tests. They have not been executed end-to-end against the pinned Mimi CLI. No patch, migration or PR action was performed.

**UNVERIFIED:** Local full-corpus smoke test on the real Master DB and canonical TL checkout; independent local full pytest/Ruff/hygiene execution on both platforms; real 7-Zip execution; actual concurrent Windows junction/reparse behavior; complete populated legacy database upgrade with all historical writer workloads; and the actual live PriconneRe-TL workflow contents. Direct fetch of the addendum's PriconneRe-TL commit `7d1958131255c371a303a63a255f945ed6955e04` and `main` returned 404 via the available GitHub connection. The addendum's statement that the canonical workflow currently lacks `.md` exclusions is therefore authoritative contract context, not independently observed live evidence in this audit. This limitation does not weaken the synthetic false-positive proofs below.

## 3. Protected invariants and migration gate

**PASS — protected source files.** Both Git trees were retrieved at the exact SHAs and compared by Git blob identity, not simply by PR summary or filename omission. All of the following are byte-identical:

| Path | Identical Git blob SHA |
|---|---|
| `src/mimi/state/migrations/0001_init.sql` | `6b844ed0e3d6d9921f219c5b3f334a34e508ba3e` |
| `src/mimi/state/migrations/0002_workflow.sql` | `4557ede14a36e834051af94c2f1c5fe7decd588f` |
| `src/mimi/state/migrations/0003_xuat_collision.sql` | `506d6dd15e131bb39147df38c6e7b2f343df6cc8` |
| `src/mimi/state/migrations/0004_xuat_decode_hazards.sql` | `054f9b15243cfd82c65e352b83c1d8fbe19ef2f8` |
| `src/mimi/state/migrations/0005_stage4_workflow_compiler.sql` | `323a97e01121e03969022b0b654ca0c4b65a5246` |
| `src/mimi/state/migrations/0006_recovery_steward_foundation.sql` | `bd2ac49e0c1b8eb67afc90b0b75d1c88fbaacfa6` |
| `src/mimi/masterio/readonly.py` | `c82e8c7f13c4de1a06e3a8c2f70f6091a8f5adc7` |
| `config/adapters_derived_v1.json` | `d917e10651e94a8dad7aeae8254dc9dd276e6224` |
| `src/mimi/masterio/profiles/adapters_derived_v1.json` | `d917e10651e94a8dad7aeae8254dc9dd276e6224` |
| `src/mimi/extract/catalog.py` | `fee7bbbc7ed67c7dcdf11526ce95edcc88b3542e` |
| `src/mimi/extract/db_text.py` | `ec2e9e7e0654a0eb4c8690189f76ccf3a38c0e3c` |
| `src/mimi/extract/entry_id.py` | Identical (verified by tree comparison) |
| `src/mimi/extract/relations.py` | `86fc3f204bdd849fa0b57fe4501efa76fb17bdde` |
| `src/mimi/xuat/regex_rules.py` | `fd67242708c302730c584a506de26817b9c76395` |
| `pyproject.toml` | `6f6dc07c14e24011e50990097e88439afc686518` |

`pyproject.toml:10–11` directly confirms `requires-python = ">=3.12"` and `dependencies = []`. F-04 remains unchanged. No M3/M4 oracle, cutover, or texture binary work was introduced in the changed-file list.

**PASS with qualification — additive migration and upgrade fixtures.** `state/db.py:27–28` advances the schema to 0007. The new migration creates five ledger tables and indexes with foreign keys and status enum CHECKs. Its `BEFORE UPDATE` and `BEFORE DELETE` triggers are unconditional for all `state_events`, `legacy_corpus_fingerprints`, and all five new tables (`0007:5–23,42–51,68–77,210–219,243–252,277–286`). `legacy_decisions` is not bulk populated. `tests/unit/test_state_db.py:353–387` parametrizes all six prior schema versions and checks integrity and foreign keys; the CI suite passed. This verifies the synthetic gate, not every populated historical database or the stronger sealing semantics discussed in H12.

**Existing writer compatibility — static scoped pass, not universal certification.** In the inspected delta, review, batch, seeding/indexing, crosswalk and transition writer paths, `state_events` is appended via `record_state_event()` and existing operational `entry_work` updates remain allowed. No observed ordinary writer directly updates or deletes a protected `state_events` or fingerprint row. The recorder uses `INSERT OR IGNORE` for fingerprints (`recorder.py:353–375`). Master-snapshot evidence is updated during publication (`delta/crosswalk.py:21–25`), and duplicate ingest deletes its discarded PREPARING snapshot (`delta/engine.py:620–633`), not the corresponding event history. This does not prove there are no other writers or REPLACE paths, and replay logging still contains defects described below.

## 4. Ranked findings

### P0 / BLOCKER

None separately assigned under the stated convention. The following P1 findings independently block merge.

### P1 / HIGH

#### H01 — Release verifier recognizes arguments that are never passed to 7-Zip

**Contract:** DR-05, ADR-0015: packaging exclusion must be proven, not guessed. **Evidence:** [release_check.py:22–31](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/src/mimi/docs/release_check.py#L22-L31), `:95–108,120–186,336–372`.

The regex searches the entire YAML text for command-like substrings. `_SEVEN_Z_ADD_RE` consumes the rest of a line, including statements after `;`. The tokenizer drops separators but keeps later quoted strings. Helper analysis collects exclusion-looking tokens from the entire function body, not the actual 7z invocation. Array extraction keeps the last textual assignment regardless of control flow or execution order.

Counterexample in a PowerShell `run: |` block:

```powershell
7z a game.zip '*' ; Write-Host '-xr!*.md'
```

The archive command has no exclusion. The independent component probe produced tokens `['game.zip', '*', 'Write-Host', '-xr!*.md']` and extracted the last string as an exclusion. It matches every default Markdown target. The verification path therefore reaches `all_excluded = True` for this workflow, statically, without the exclusion ever reaching 7z. An equivalent helper-body case is `Write-Host '-xr!*.md'` on a separate line followed by `7z a $OutZip '*'`. Another is a late `$excludeArgs = @('-xr!*.md')` assignment after a leaking direct pack. Quoted command strings, YAML non-executable fields and here-strings are also not semantically distinguished. No PowerShell execution was necessary to establish the parser error; actual packaging was not run.

**Fix intent:** accept only a narrow explicitly recognized executable packaging grammar, establish actual invocation argument and assignment ordering, reject unknown control flow, quoted pseudo-commands, unsupported syntax and all unproven archive producers. A conservative exact-template recognizer is acceptable for M2; do not build a full PowerShell interpreter. Add positive known-template and negative semicolon/helper/late-assignment fixtures. Fail with Exit 7.

#### H02 — Release verification is not bound to the actual archive root, actual generated targets, or actual repository

**Evidence:** `release_check.py:64–91,120–126,189–241,285–292,336–359`; `folder_notes.py:399–416,440–460`; `scanner.py:132–193,828–834`.

The first `Push-Location` is extracted as informational `archive_root`; it is never used to transform the target paths per pack invocation. Default verification covers only two invented relative paths per note name (`Text/README.md` and `Text/Home Screen/README.md`). Generation invokes this check before discovering actual target folders, without supplying `target_paths`. A whitelist of the two defaults passes while a real third folder's note is unexcluded. Also, `fnmatch.fnmatchcase` allows `*` to consume slash in a path-qualified nonrecursive `-x!` pattern, despite the function's root-anchored claim. The in-memory probe confirms this Python behavior; actual 7-Zip semantics for all patterns remain unverified.

Counterexample A: direct pack of `src` with only `-x!BepInEx/Translation/en/Text/README.md` and `-x!BepInEx/Translation/en/Text/Home Screen/README.md`; generator creates `Text/Other/README.md`. The two tested targets match, the third is never checked. Counterexample B: supply `--release-workflow` pointing to a different safe-looking regular file while generating inside the canonical tree. Explicit workflow paths are trusted without binding to `--tl-root`. Counterexample C: pass the canonical Text subdirectory as `--tl-root` but place output elsewhere within the packaged repository; `writing_inside_tl` is false because it compares only to the supplied root, so generation may proceed with an unverified workflow. Scanner paths are relative to the resolved Text root, whereas generation and enforcement use the original CLI root/output relationship.

**Fix intent:** identify canonical repository and actual scanner/pack roots; require the repository's real workflow for in-tree writes; resolve the real planned note and companion paths to every archive's path namespace; prove recursive exclusion for all or fail. Reject unrecognized multiple roots or packers and unsupported patterns. Explicit fixture override may be retained only for isolated staging, not as a substitute proof for canonical output. Verify on the pinned unmodified TL workflow when access is restored.

#### H03 — CONTENT_EDIT resurrects pre-edit approval and review metadata

**Evidence:** [recorder.py:787–837](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/src/mimi/ledger/recorder.py#L787-L837), `:889–918`; [exporter.py:183–243](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/src/mimi/ledger/exporter.py#L183-L243), `:398–412`.

The recorder copies prior quality and review/approval fields, then a `CONTENT_EDIT` changes content attribution but does not invalidate those fields. Independently, the exporter replays workflow events from the beginning and overlays the last approval for the bound source version, without considering the asset event's content-change watermark. The approved revision is not bound to the new observed TL value hash.

Counterexample: record source key K with target `Alpha`, review and approve it, then change only the TL value to `Beta` and record again without a new workflow review. At the post-edit cutoff the bound source version is unchanged; replay returns `PASS`, the old approver and timestamp, even though the newly observed target was never approved. This is distinct from the known missing PATH_MOVE retention test: the bug is retaining approval where it must not survive a content edit.

**Fix intent:** replay workflow and asset invalidation in event-ID order with per-asset content epoch/revision binding. A genuine content edit clears approval and resets quality to an appropriate non-PASS state until the edited content is reviewed/approved; a byte-preserving move or line shift must retain valid approval. Keep pre-edit cutoff byte-identical. Do not alter M1 compilation semantics simply to repair the M2 metadata projection.

#### H04 — Snapshot-only recording destructively replaces existing corpus evidence

**Evidence:** `recorder.py:396–432,509–548,554–555,710–748,763–837,875–925`; `exporter.py:283–288,294–333`.

`ledger record` with a current snapshot and no `--tl-root` is supported. It marks `scan_complete=0` but nevertheless constructs a fresh DB-backed asset for every entry with empty occurrences, null paths and `UNRESOLVED`, then compares these to the prior complete corpus observation. The `scan_complete` gate protects only the separate final removal loop, not this destructive replacement.

Counterexample: observe DB-backed K in `A.txt` with value V at commit C; record a snapshot-only observation at the same snapshot. The new event has `content_sha256=None`, no path and no occurrence; it classifies the change as `CONTENT_EDIT`, sets latest content attribution from the incomplete observation and replaces the exact mapping with `UNRESOLVED`. Export uses the newest row. Its top-level `tl_commit` also becomes null if the snapshot-only record omits a commit. No corpus was read, yet existing evidence vanished from the current projection. Historical earlier rows remain; the defect is false new evidence, not physical row deletion.

**Fix intent:** make observation completeness per evidence domain explicit. Snapshot-only records may update DB context/bindings and labels but must not assert changed or missing corpus facts. Carry forward last known corpus commit, occurrence hashes and paths, and invalidate only on proven evidence. Regression: complete observation -> snapshot-only -> unchanged complete observation must preserve content provenance and locations.

#### H05 — A complete scan cannot correctly represent removal of a still-existing DB entry's final TL occurrence

**Evidence:** `recorder.py:710–748,763–837,875,961–1030`; `0007_folder_docs_and_event_ledger.sql:99–101`.

DB entries without current TL occurrences are always inserted into `observed_assets`. Their rows are always written with `presence_state='PRESENT'`. The removal loop only tombstones prior asset IDs missing from `observed_assets`. A removed translation for an existing DB source is thus excluded from the removal loop.

Counterexample: record a uniquely matched DB-backed literal K in a file. Delete the only TL occurrence but keep the DB entry and record a complete scan. The resulting entry has null paths and occurrences, `PRESENT`, and `CONTENT_EDIT`, not an explicit corpus absence/tombstone. This conflates DB membership with TL occurrence presence. TL-only records may get a `REMOVED` row, but this common DB-backed case does not.

**Fix intent:** model DB membership and corpus occurrence lifecycle separately or encode an unambiguous ABSENT/REMOVED state for the corpus side of a DB-backed asset. Do not invent new status-axis values. Retain DB source binding and last proven content provenance; report deletion as removal, not a new translation edit. Test restoration and prior cutoff stability as well.

#### H06 — Ordinary ingest/activation can manufacture non-monotonic history that permanently breaks UTC exports

**Evidence:** [delta/engine.py:573–599](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/src/mimi/delta/engine.py#L573-L599), `:1036–1069`; `delta/activation.py:27–30,50–98`; `state/transitions.py:93–117`; `exporter.py:23–50,81–103`.

Ingest captures `now_tx2` before obtaining the write lock and before substantial publication work. `select_complete()` takes a new wall-clock timestamp and appends the activation event. The engine then appends `INGEST_PUBLISHED` using the earlier `now_tx2`. On any ingest crossing a UTC-second boundary, adjacent events have decreasing timestamps. Activation itself also obtains `now` before stale-work transitions that may use a later timestamp, then appends its activation event at the old time.

Counterexample: Tx2 starts at `00:00:00Z`; publication reaches `select_complete` at `00:00:01Z`; it writes `active_snapshot` with `00:00:01Z`; the engine writes `INGEST_PUBLISHED` at `00:00:00Z`. The next `--as-of-utc` rejects the entire history with `LEDGER_NON_MONOTONIC_HISTORY` (Exit 6), including otherwise valid later queries. The immutable triggers prevent simply rewriting timestamps. This is an ordinary production timing path and a material interaction with the M1 writers; it is not hypothetical database tampering.

**Fix intent:** define a single transaction/event timestamp authority under the writer lock; ensure all events are nondecreasing in insertion order. Apply it to every production event writer, including activation and transitions. Add a controlled-clock regression crossing a second boundary and a populated pre-M2 history upgrade test. For already-existing inversions, preserve old immutable records, explicitly report the condition, and agree on a compliant forward-only recovery policy; do not silently relax the addendum's fail-closed UTC check.

#### H07 — A finalized UTC cutoff is not sealed against a subsequently accepted same-timestamp observation

**Evidence:** `recorder.py:113–132,404–449,1250–1263`; `exporter.py:81–103`; `state/transitions.py:105–117`.

The cutoff rejects a current/future second. But explicit observation time is checked only against `MAX(created_at)`, not against the current wall clock or a sealed cutoff. A later observation may use an old timestamp equal to the existing maximum. History remains monotonic, so the cutoff inversion guard does not detect it.

Counterexample: last event E at time T, where T is in the past. Export `--as-of-utc T`; it resolves E. Later record changed data using `--observed-at T`, which is accepted because equality is allowed. Re-export the identical UTC cutoff; it resolves E+1 and the bytes change. Independent in-memory SQL reproduced cutoff IDs 1 then 2 using the exact inclusive MAX predicate, without any timestamp inversion. This violates byte-identical historical UTC re-export despite respecting the documented monotonic constraint.

**Fix intent:** separate acquisition/event time from user-supplied observation time, or establish a finalization mechanism that prevents later additions to closed event seconds. Preserve permitted same-second chains for an open second. The addendum explicitly allows equality with the latest timestamp, so Lead AI/Owner must clarify the intended backdating/finality combination rather than silently disallowing a locked behavior. An event-ID cutoff is not an acceptable substitute for a broken advertised UTC selector.

#### H08 — `scan_complete` is inferred from scan existence, not scope completeness or trustworthy parse results

**Evidence:** `recorder.py:396–432,554–572,961–1030`; `scanner.py:132–193,537–589,605–623,828–834,907–952`.

The recorder accepts any valid directory, sets `allow_empty=True`, and marks every returned scan complete. It does not compare a stable canonical corpus/root identity or configured-output scope to prior observations. The scanner can also return malformed-line or replacement-decoding anomalies while omitting those malformed entries or decoding replacement characters.

Counterexample A: record the entire corpus, then accidentally pass an empty directory or a different subfolder to `ledger record`. It is considered complete and tombstones all missing TL-only assets. Counterexample B: make a line unreadable at the parser level (e.g., remove its valid delimiter); scanner yields an anomaly and skips it; the recorder can assert removal rather than unknown evidence. Counterexample C: change `--configured-output` so previously tracked files become excluded from the scan; prior occurrences can disappear because the observation scope changed. All examples use supported parameters.

**Fix intent:** persist and compare corpus identity and scan scope; refuse destructive reconciliation from a changed, empty or unproven scope without explicit independently proven complete-corpus intent. Distinguish complete, partial and degraded streams; do not emit removal tombstones based on malformed/omitted evidence. Retain anomaly metadata without raw payload. Keep M3 loader parity out of scope.

#### H09 — Duplicate occurrences and decoded-only digests misclassify content changes and moves

**Evidence:** `recorder.py:194–201,554–594,765–767,787–858`; `scanner.py:498–505,605–623`.

The asset content digest is a sorted multiset of key and value hashes, independent of occurrence identity. Location comparison uses only path/member, not the associated value digest. A move is inferred from a one-occurrence old/new path change and equal decoded aggregate, not proven byte-preserving file identity. Stored file-level fingerprints are not used in the decision.

Counterexample A: `A.txt` has `K=Alpha` and `B.txt` has `K=Beta`; later the values are swapped between the files without line shifts. The sorted content multiset and sorted locations remain equal; the differing occurrence tuples fall into `LINE_SHIFT`. Neither line moved; both per-location contents changed. Counterexample B: move a single occurrence to a different file while also changing raw stream representation (e.g., CRLF to LF). The decoded key/value digest remains equal; it can be certified as `PATH_MOVE` without comparing raw file bytes. Counterexample C: add/remove one duplicate with the same value, and the aggregate digest changes, attributing a content edit to the whole asset despite unchanged surviving occurrence content.

**Fix intent:** compare per-occurrence content and location associations; prove byte-preserving moves with appropriate immutable fingerprints; distinguish multiplicity/ambiguity from content edits. Ambiguous duplicate pairing must not fabricate move or content attribution. No shipped-loader or regex parity claim is required for M2. Add multi-file and same-file duplicate fixtures, swaps, raw-byte changes, and true line-shift and exact-file-move controls.

#### H10 — Texture importer accepts schema-invalid payloads and emits invalid/non-metadata JSON

**Evidence:** [recorder.py:1049–1194](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/src/mimi/ledger/recorder.py#L1049-L1194), `:1225–1248,1274–1306,1334–1393`; `exporter.py:425–434,436–485`; `hygiene.py:18–31,61–89`; `schemas/texture_records.v1.schema.json:5–35,36–45,103–123`; `schemas/html_ledger.v1.schema.json:75–80,186–200,252–269`; CLI contract `:133–136`.

The manual validation is not schema-equivalent. Input/output schema requires `variant` and `kyouka_asset_path` to be string or null, but the code copies arbitrary JSON values. Unknown properties are accepted and dropped; `assets` wrappers are accepted though the input schema only permits arrays or a `textures` object; uppercase hashes are accepted then normalized although the input schema requires lowercase. `display_label_policy`, timestamps and editor fields are unchecked; category coercion can stringify arbitrary objects; falsey non-object `provenance` becomes `{}`. Invalid SQLite-bound values can raise a generic internal error instead of a structured workflow-validation failure.

Minimal synthetic example (status fields valid):

```json
[{"asset_id":"texture:test","status_axes":{"mapping_status":"UNRESOLVED","migration_status":"LEGACY_ANCHORED","quality_status":"UNAUDITED","runtime_status":"NOT_TESTED","provenance_status":"UNVERIFIED_LEGACY"},"kind_payload":{"texture_hash_strategy":"test","original_hash":"test","file_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","variant":{"caption":"SYNTHETIC ENGLISH DIALOGUE"}}}]
```

`variant` passes `_validate_texture_item`, is serialized into SQLite JSON, and is copied as an object into the export. The DR-09 guard sees ASCII and a non-blacklisted `caption` field, so it does not reject it. The resulting export violates `textureKindPayload.variant`'s type and carries an arbitrary payload in a field that should contain metadata. This is a concrete bypass of the allowlisted scalar shape, not a claim that all English dialogue can be recognized by a regex. For Japanese/CJK inside these fields the output guard correctly rejects ordinary raw and escaped cases; actual copyrighted data was not used.

**Fix intent:** implement exact stdlib validation of every input field, object shape, enum, nullability and hash pattern, aligned with both published schemas. Reject unexpected nested objects, arrays and unknown fields before any event append. Require documented metadata semantics, not free-form dialogue payloads, and validate final output structure before atomic write. Return Exit 7 with safe diagnostics for invalid texture payloads. Test schema acceptance/rejection equivalence and no-write/no-output guarantees.

#### H11 — Frozen category/owner/texture metadata contracts are incomplete

**Evidence:** `recorder.py:596–636,637–672,710–748,1173–1193,1292–1306`; `schemas/html_ledger.v1.schema.json:72–80`; `schemas/texture_records.v1.schema.json:28–35`; `0007:102–105`; locked addendum items 3 and 6.

Three related metadata correctness failures:

1. The locked `category` vocabulary is not frozen in either schema or SQL: both category and tier accept arbitrary nonempty strings. Runtime accepts a caller-provided arbitrary texture category and text routing values; a policy tier can be placed into the routing category field without rejection. Separate field names do not enforce separate vocabularies.
2. In both unique-match and DB-only branches, `unit_id` is set solely by `len(owners)==1`; the code does not enforce the explicitly locked `SHARED`/`GLOBAL` override. A snapshot entry with one owner link but shared/global scope gets a unit label rather than null. A record with multiple owners is correctly nulled by this test; the single-link shared/global case is different from the known multi-owner coverage item. The real occurrence frequency is unverified.
3. Texture unchanged detection omits `category`, `category_tier`, `unit_id`, `display_label_policy` and provenance fields. Re-importing identical PNG hashes, paths, statuses and payload with corrected label or unit results in `unchanged_skipped`, permanently leaving the latest metadata stale until a different included field changes. For example, first import label `unit_1`, re-import label `Curated`, no other changes: skipped.

**Fix intent:** freeze distinct vocabularies based on ratified policy, validate them in input/output/runtime; honor owner scope as well as link count; compare all immutable exported metadata when deciding unchanged and treat label/category changes as status/metadata observations. Preserve original attribution unless new evidence explicitly establishes it; do not blindly trust corrections to provenance. Add unit-rename, shared/global-single-link and texture metadata-only update fixtures.

#### H12 — Append-only UPDATE/DELETE triggers do not seal historical event contents

**Evidence:** [0007_folder_docs_and_event_ledger.sql:5–23](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e7d55f617cbeb2e00c13ca36c9a8da1194fab644/src/mimi/state/migrations/0007_folder_docs_and_event_ledger.sql#L5-L23), `:25–77,79–86,189–219,221–286`; `state/db.py:251–254`; `exporter.py:154–180,294–379`; `0006_recovery_steward_foundation.sql:2–7`.

**Database-level counterexamples; not an observed ordinary CLI writer.** (a) The configured SQLite writer sets foreign keys and busy timeout, but not recursive triggers. SQLite REPLACE's implicit DELETE does not fire DELETE triggers when recursive triggers are off. The isolated probe used the same trigger bodies with `PRAGMA foreign_keys=ON`, observed `recursive_triggers=0`, an UPDATE correctly aborted, and `INSERT OR REPLACE` replaced the existing row. (b) No INSERT-time seal prevents adding a new ledger asset event to an existing event ID or inserting a binding/occurrence for an existing asset event after the observation transaction. The FK accepts the old parent and the exporter selects that child when re-exporting the same cutoff. A minimal FK/trigger probe reproduced the change with no UPDATE or DELETE at all. (c) `master_snapshots` metadata is read directly by the exporter and is not protected by 0007 from post-COMPLETE changes. Changing provider, verification or release metadata would change the same cutoff export. Ordinary publication updates the evidence before commit; no post-publication production mutation was confirmed in the inspected paths.

These defeat the strong stated immutable-history invariant even with structurally valid rows. An ordinary append-only API can avoid these operations today, but the migration claims database-level immutability and its integrity tests do not prove sealing. This finding is P1 for that explicit contract; it does not posit an adversary with arbitrary DDL or the ability to disable every protection.

**Fix intent:** reject replacement via connection-independent INSERT conflict protections where possible and enable recursive triggers on all managed writers; seal parent-event membership so later inserts cannot alter a committed historical observation; freeze or separately snapshot the historical snapshot-reference fields. Enforce cross-table consistency of `event_id`/observation/asset and ensure valid hashes. Test direct UPDATE, DELETE, REPLACE, late child insertion, late event attachment and snapshot metadata change. Keep operational tables mutable and migrations 0001–0006 untouched.

#### H13 — Workflow replay interprets same-state metadata events as new review/approval and ignores reset to UNTRANSLATED

**Evidence:** `delta/engine.py:979–990`; `delta/activation.py:63–79`; `state/transitions.py:33–40,221–232,388–424`; `exporter.py:198–243,402–412`; `workflow/review.py:632–680`.

Replay reads `to_state` but not `from_state`. Any `APPROVED` event updates approver/timestamp with fallback actor/created_at. The engine emits same-state `REVERTED_TO_PRIOR_SOURCE_VERSION` for existing work without actually re-approving it. That event lacks `approved_by`/`approved_at`. Likewise same-state review events can be misinterpreted as new review. `UNTRANSLATED` has no replay branch; legal `FLAGGED -> UNTRANSLATED` leaves stale `FLAGGED` quality and previous review metadata in the exported projection. Other invalidation states clear approval but retain review fields, without defining whether the latter are current or historical.

Counterexample: approve source version A as `human-a` at T1. Ingest a source change B and later revert to existing version A with its original context and retained approval. The `REVERTED_TO_PRIOR_SOURCE_VERSION` event can carry `APPROVED -> APPROVED`, actor `delta`, timestamp T2. Replay overwrites the true human approver with `delta` and T2. The related A/B/A test is already queued, but the code defect is independently identified here. The exact source-version reversion preconditions depend on the fixture; this is a source-traced branch, not an observed full integration run. A second straightforward fixture is `FLAGGED -> UNTRANSLATED`, which must not remain FLAGGED.

**Fix intent:** classify transition versus informational events using from/to/reason and explicit metadata; apply pre-M2 fallback only to genuine approval/review transitions, not every event whose destination state equals APPROVED/REVIEWED. Define reset behavior for all six workflow states and ensure direct work initialization/reconciliation writers are represented where needed (`review.py:632–639` currently inserts without an explicit work event). Preserve real approver identity and reviewed context, with no mutable review-table joins.

#### H14 — Snapshot identity and assets can disagree; required no-published-snapshot cutoff is optional

**Evidence:** `recorder.py:404–420,516–548,710–748`; `exporter.py:116–180,246–288,294–333`; `cli.py:517–524,543–549`; `docs/CLI_CONTRACT.md:134–135`; addendum item 3.

The exporter independently chooses the active snapshot as of the cutoff and the latest recorded asset rows; it does not reconstruct asset membership/bindings for that selected snapshot. `record --snapshot-id` may explicitly observe another COMPLETE snapshot. Even without that option, an activation after the last ledger observation updates the snapshot header while asset rows retain old bindings and labels until another observation. Historical exports remain stable by event ID under normal appends, but can report an internally inconsistent snapshot/asset pairing.

Counterexample A: observe active snapshot A with entry K/version V1. Activate B containing K/version V2, then export at the activation cutoff before another record. `db_snapshot_ref` says B; the latest asset binding is V1 from A. The replay consults V1's workflow history, not V2. Counterexample B: while B is active, record explicit COMPLETE A; export header still says B. No per-asset observed snapshot ID is projected to explain the mismatch. In addition, `_reconstruct_snapshot_ref` returns None before any publication, and the export raises only if optional `--require-snapshot` is set. The addendum explicitly calls for failure before any published snapshot. The CLI default therefore silently succeeds with null, including text exports with no published snapshot. Texture-only export may reasonably require an explicit exemption, but no such exemption is locked in the addendum.

**Fix intent:** define consistent event-time DB and corpus observation semantics. Either reconstruct the selected snapshot's ledger asset membership from immutable evidence or require a matching observation for text export and fail closed with a clear stale-observation error; expose explicit immutable observation snapshot references if mixed evidence is intentionally permitted. Enforce the locked published-snapshot prerequisite, with Owner-approved texture-only exemption if needed. Preserve strict fallback filter excluding `INGEST_IDEMPOTENT_NOOP`, which is already correct at `exporter.py:136–149`.

### P2 / MINOR

#### M01 — Unchanged streams are fully decoded and enumerated; no file-fingerprint fast path

**Evidence:** `recorder.py:398–400,464–507,554–594,750–821`; `scanner.py:851–902`; addendum item 5.

The recorder performs a full parse before acquiring its write transaction, inserts/looks up fingerprints for each stream, groups every decoded key, loads all previous asset states and compares per asset. `same_exact` avoids duplicate asset event rows, but not repeated decoding/enumeration, and file fingerprints are not consulted for a fast path. A one-byte unrelated change in a corpus changes `corpus_sha256` and can create fresh fingerprint rows even for unchanged streams. The requested unchanged-file O(1) skip is not implemented. Full-corpus performance/resource impact is unverified; severity P2 reflects that the delta rows are still skipped and no benchmark proves an operational failure. It remains a locked acceptance item to close before declaring full compliance.

**Fix intent:** use immutable file/member fingerprints and matching observation scope to reuse unchanged occurrence sets without re-decoding per line, while still allowing changed DB snapshot/routing context to refresh bindings and metadata. Measure a synthetic large unchanged corpus and real local full-corpus smoke run.

#### M02 — Explicit Git attribution is not verified against the observed checkout

**Evidence:** `recorder.py:83–110,392–402,623–628,774–778,823–837`.

The code validates a supplied SHA syntactically or resolves HEAD, but does not prove that scanned bytes correspond to that commit or that a Git tree is clean. A dirty checkout at HEAD A with uncommitted value edits is recorded as `GIT_COMMIT_ATTRIBUTED`, and a supplied arbitrary 40-hex SHA is accepted. The file digest establishes observed bytes, not authorship or introduction commit. This is a provenance-confidence defect; whether explicit `--tl-commit` is meant as a steward attestation rather than independently verified Git evidence requires contract clarification.

**Fix intent:** differentiate asserted commit, verified observed Git blob/tree and unknown evidence. Refuse or downgrade Git-attributed provenance when proof is absent; do not turn M2 into full Git blame/history reconstruction. Test a dirty checkout and wrong explicit SHA.

#### M03 — Folder documentation quality counts disagree with ledger replay; explicit missing DB is silently ignored

**Evidence:** `folder_notes.py:220–285,449–452`; `cli.py:1340–1357`; `exporter.py:375–412`.

Folder status counts read frozen `ledger_asset_events.quality_status` directly, not replayed workflow events. A genuine approval after the last observation can produce `PASS` in ledger export and `UNAUDITED` in the generated orientation note at the same cutoff. Also, `_load_folder_status_counts` returns empty dictionaries if the passed state DB does not exist, even when the CLI explicitly requested `--state-db` or `--as-of-event-id`; the note silently lacks the requested evidence. An invalid/missing historical cutoff should not be silently treated as no evidence.

**Fix intent:** reuse the immutable replay/projection or explicitly label counts as observation-only; fail closed for explicit missing DB or invalid requested cutoff. Test generated counts before/after approval, and missing explicit DB.

#### M04 — Managed note structural verification is incomplete beyond the digest and one metadata line

**Evidence:** `folder_notes.py:25–31,57–64,76–110,165–217,365–367,473–486`; `config.py:56–85,88–110`.

Raw-byte handling, BOM/NUL/bare-CR/UTF-8 checks, LF-normalized generated digest, and exact human-tail preservation are well implemented for ordinary existing files. The marker count is deliberately conservative (counts `mimi:generated` tokens rather than only exact marker lines). However `_verify_generated_header` searches for one valid metadata line anywhere and checks a self-declared unkeyed hash; it does not enforce the expected document structural envelope. A synthetically rehashed arbitrary prefix or malformed generated section can be accepted and overwritten. A generated folder/stream label containing the marker token on a filesystem allowing it could create a note the next regeneration refuses. These are defensive drift/robustness concerns, not proof of arbitrary human-tail loss in ordinary regeneration. Static symlink/reparse guards pass for direct paths; concurrent path replacement/Windows namespace alias races remain unverified. `reject_link_components` normalizes paths using `abspath` before checking, so an input path with `link/..` is not an audit of the original literal components; no escape via the normalized path was demonstrated.

**Fix intent:** validate canonical generated structure and exactly one metadata/digest field, check marker uniqueness on the final candidate before writing, and document the digest as an integrity checksum rather than authentication. If concurrent hostile filesystem mutation is in scope, add race-resistant traversal/replace handling or require a controlled quiescent workspace. Preserve human tail bytes.

#### M05 — Read-only checkpoint stamp check is skipped on exceptional exit; minor checkpoint contract/documentation gaps

**Evidence:** `state/db.py:549–602`; `docs/CLI_CONTRACT.md:80–82,134–136`; `xuat/auditor.py` changed to alias the same checkpoint helper.

The helper correctly uses `mode=ro&immutable=1`, `PRAGMA query_only=ON`, a read transaction, link/regular-file checks, and rejects nonempty WAL/journal. The final stat stamp check is after the try/except, not in a finally block, so errors thrown from the yielded body skip it. It uses inode, size and mtime rather than a cryptographic file check and cannot itself guarantee quiescence against a concurrent writer. This is inherited from the M1 audit helper and now affects ledger/doc consumers. A nonempty SHM alone is accepted; under the intended quiescent checkpoint rule this is not necessarily a defect, but real Windows behavior and empty sidecar scenarios were not independently executed. `docs/CLI_CONTRACT.md:80` still describes audit as schema 0006 while the helper requires current 0007.

**Fix intent:** run postflight even on exceptional paths (preserve the primary error appropriately), document the required quiescent-writer precondition and stat-based detection limits, update stale 0006 documentation. Add read-error plus changed-file test and explicit DB/sidecar stat-invariance tests on both OSes. Do not introduce checkpoint writes or quarantine into this read-only helper.

#### M06 — CLI fail-closed error classification and envelope coverage are incomplete

**Evidence:** `release_check.py:64–92,254–283`; `folder_notes.py:407–438`; `cli.py:467–549,1326–1417,1489–1498,1501–1617`; `docs/CLI_CONTRACT.md:125–127,196–232`; `tests/unit/test_cli_envelope.py:494–591`.

All five new subcommands are registered, dispatch through the central envelope builder, and have JSON success/error tests. Mutual exclusion of cutoff flags is implemented in argparse and again in the exporter. Expected invalid cutoff/usage is Exit 2, validation failures Exit 7, non-monotonic history Exit 6, writer lock acquisition can map to Exit 8, and unexpected exceptions map to Exit 1. The verifier's missing workflow/nonregular path branches use `CliUsageError` (2), although the addendum requires unverified packaging/generation to fail closed with Exit 7. A missing selector is correctly a usage error; an explicitly selected but unavailable workflow is evidence failure, and should be distinguished. Invalid nested texture values may also fall through to Exit 1, already covered under H10. Existing envelope sanitization replaces lone surrogate codepoints but is not a general DR-09 payload guard; public logs should not echo untrusted data unnecessarily. No exhaustive 5-command-by-9-code matrix was executed independently; many codes are deliberately not reachable for particular commands.

**Fix intent:** align documented/implemented exit classification for unverified release evidence, keep invalid selector misuse separate, and add targeted subprocess tests for each reachable failure class. Verify no partial output or accidental writes on failure. Do not invent unrelated Master DB operations just to make every code reachable for every M2 command.

## 5. M1 P2 closure — static PASS

`src/mimi/workflow/glossary_matcher.py:32–40,43–101,104–158,161–234,237–260,337–378` satisfies the locked `ui_evidence` structure requirement for JSON-derived configurations: non-dict rejected, unknown keys rejected, exact positive integers required (excluding bool, float and string), exact bool for `verified`, and string typing for the remaining fields. All three public paths call the common validator (`load_workflow_configs`, `validator_policy_sha256`, and `routing_for`). `routing_for` removes table-level evidence and only retains eligible winning field evidence. Protected F-04 regex source is identical. No P0/P1 bypass found within the requested M1 carry-forward. This is a static inspection plus green remote suite, not an independent rerun of the parameterized tests. Exotic direct Python dictionaries with non-string keys are outside the JSON config contract and were not treated as a production bypass.

## 6. Remaining test and remediation gate

The four known queued test items are not counted simply as findings. The audit has found related production bugs (H03, H11, H13, H14) and independent regressions beyond them. Required remediation should cover the following, without M3/M4 scope expansion:

| Wave | Work | Acceptance evidence |
|---|---|---|
| A — event integrity | H03, H06, H07, H12, H13, H14 | Controlled-clock ingest/activation; content epoch replay; old event ID byte equality; finalized UTC equality; trigger/late-child tests; A/B/A and true approver metadata; strict pre-0006 fallback and no-publication handling |
| B — corpus reconciliation | H04, H05, H08, H09, H11, M01, M02 | Complete -> partial -> complete; DB-backed final occurrence removal/restore; empty/wrong/degraded scope; duplicate swaps, ambiguous moves and byte-level move proof; unit ownership and labels; unchanged stream instrumentation; provenance confidence |
| C — docs/release | H01, H02, M03–M06 (docs portions) | Adversarial PowerShell fixtures; actual archive roots and planned paths; no substitute workflow bypass; unmodified canonical workflow rejects; byte-level marker tests; explicit cutoff and quality count consistency |
| D — texture/schema/CLI | H10, H11, M06 (CLI portions) | Strict positive and negative schema equivalence; no DB writes on rejected input; scalar metadata/DR-09 sentinels; immutable texture metadata-only events; stdout/exit and artifact invariance |

These are independent remediation workstreams for design and tests, but shared ledger/exporter/state code changes need integration coordination. Do not implement any patch solely from a PR-summary assertion. Lead AI should review event-time finalization and snapshot/corpus observation semantics before the corresponding code is changed.

Mandatory re-audit: verify the new exact base/head, all protected blob IDs, all six upgrade paths (including populated M1 state and writer interactions), both exact-head matrix jobs, and targeted failure-path regressions. Run full-corpus local smoke on the real inputs in an isolated workspace, including an independently verified canonical `release.yml` rejection. Keep PR #18 draft until independent audit reports 0 P0 / 0 P1 and the maintainer gives explicit GO. No M3/C3 parity or M3/C4 cutover work is requested by this report.

## 7. Independent component probe record

The following was executed in an isolated in-memory Python process. It uses small reproductions of the relevant operations, not a local checkout or modified production file.

```text
recursive_triggers: 0
UPDATE blocked: state_events is append-only
REPLACE result: [(1, 'replacement')]
before late child: []
after late child: [(1, 'late.txt')]
release tokens: ['game.zip', '*', 'Write-Host', '-xr!*.md'] excludes: ['-xr!*.md']
cutoff before: (1,)
cutoff after: (2,)
fnmatch crosses directory: True
```

SQL probes used an AUTOINCREMENT parent, identical unconditional UPDATE/DELETE trigger bodies, `foreign_keys=ON`, and a child FK. The release probe used the source's `_SEVEN_Z_ADD_RE` and `_QUOTED_OR_BARE_TOKEN_RE` and its exclusion-prefix extraction on the synthetic statement in H01. The cutoff probe used `SELECT MAX(event_id) FROM clock WHERE created_at<=?` and two events sharing a past timestamp. These establish the component-level mechanisms, not full application integration execution. No real game text, database or workflow was modified.

## 8. Delivery and limitations

`AGENTS.md:18–39` normally routes reports to the private Kyouka-Reference repository and requests index/commit/push. The user explicitly ordered a read-only audit and downloadable Markdown; that narrower instruction overrides the normal write/push workflow. **AUTO_REPORT_BLOCKED_BY_SANDBOX / READ_ONLY_AUTHORIZATION**: intended companion path `Mimi/reports/2026-12-15_report_m2_pr18_adversarial_audit.md`; no companion-repository write, index update, commit or push was made. The only persistent file created was this requested downloadable report. No new PR comment/review or CI rerun was initiated.

Verification limitations are listed in section 2. In particular, full-corpus smoke, live canonical workflow verification, a complete historical writer inventory, actual 7-Zip execution, and independent end-to-end execution of the proposed counterexamples remain unverified. The exact-head CI success and protected blob equality are directly observed. These limitations cannot be interpreted as additional passes. Findings are scoped to M2 and are not claims of completed remediation.

**Final verdict: REQUEST_CHANGES**
