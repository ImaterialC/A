# Leave-it-to-Mimi · independent technical review

**19 December 2026** · [Reviewed source at 69968bdb](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/69968bdb7fa267c446ae978964dd403991f38f73) · Linux sandbox · [Changed files](modified/) · [Test evidence](evidence/) · [Replay](tools/replay.sh)

**Decision — keep v3 downstream commands on hold.** The matcher is usable for offline preparation. The first release blockers are writable workspace aliasing, stale imports replacing human work, and partial exports that ordinary undo cannot recover. These affect the current v2 path as well. Until fixed, use a closed source snapshot, a separate workspace, a fresh response directory and a fresh stage. Review a filesystem diff against a disposable copy of the translation tree before applying.

The [sandbox overlay](modified/) is a tested candidate for review. It changes nine existing files and adds one test module. It keeps SQLite schema 2, the v2 default, the 13 v3 holds and stdlib runtime. No production activation, masking, upstream modification, translation corpus or game database is included.

## 1. Observed Sandbox Execution

### Provenance and scope

The ZIP contained the repository, MasterDB, glossary and glossary schema. The vectors arrived separately. I excluded bundled bytecode and compared Git blob IDs for all 65 remaining repository files with the GitHub pin. 23 matched as supplied and 42 after CRLF to LF conversion. [Per-file comparison](evidence/pin.tsv). This checks the uploaded files at the specified commit. The ZIP has no Git history.

| Input | SHA-256 |
|---|---|
| Leave-it-to-Mimi.zip | `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08` |
| master_cdb_derived.db | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` |
| glossary.json | `a29749047baa74a9257d9f0316ef6deaaa0d6d805b5935ca170efc08d7f64fa0` |
| glossary.schema.json | `09106a11b560b8fcc802973bbfb9acf5c49b2f7c12e2ca58a01b189c80929e2d` |
| conformance_vectors.json | `c094906555b60c2dcd0a1e532e5b74230977bc64b1c8fcb0c655e56eef0f1dbf` |

### Commands and results

The environment supplied Python 3.12.16 and SQLite 3.55.0. Pytest was absent initially. Development tools went into temporary directories. No runtime dependencies were installed into Mimi. The final replay ran from this folder with the following commands. The upload directory prefix is abbreviated as `$uploads` for publication.

```bash
python -m pip install --target /tmp/mimi-review/dev --disable-pip-version-check --retries 1 "pytest>=8"
python -m pip install --disable-pip-version-check --target /tmp/mimi-review/lint ruff==0.17.8
export PATH=/tmp/mimi-review/lint/bin:$PATH PYTHONPATH=/tmp/mimi-review/dev
bash tools/replay.sh "$uploads"/{Leave-it-to-Mimi.zip,conformance_vectors.json}
```

For a local replay use Python 3.12 with pytest 9.2.0 and Ruff 0.17.8 on PATH, then run `bash tools/replay.sh /path/to/Leave-it-to-Mimi.zip /path/to/conformance_vectors.json`. Use a clean shell without inherited Mimi overrides. [The script](tools/replay.sh) records the exact per-tree commands, flags and environment. It preserves the temporary root for inspection. [Final transcript](evidence/replay.txt) shortens the upload prefix. Expected failures in the two baseline checks are recorded separately from the script exit code.

| Tree and command | Exit | Result |
|---|---:|---|
| Uploaded defaults · `python -m pytest -q -ra` | 1 | [202 passed, 3 failed in 1.37 s](evidence/pytest.txt) |
| Only two relative paths overridden · `python -m pytest -q -ra` | 0 | [205 passed in 1.38 s](evidence/control.txt) |
| Same control · `python -m pytest -q tests/test_sandbox_guards.py --tb=short` | 1 | [25 new safety expectations failed in 0.53 s](evidence/control-red.txt) |
| Same control · `python -m pytest -q -s tests/test_observations.py` | 0 | [Two diagnostic scenarios ran in 0.17 s](evidence/observations.txt). They print unsafe outcomes. |
| Clean copy plus overlay · `python -m pytest -q -ra --tb=short` | 0 | [230 passed in 1.59 s](evidence/green.txt), including all 25 added cases |
| Uploaded and overlay trees · `ruff check --no-cache` | 0 | Both clean |

The first failures occurred in `tests/test_glossary_v3_extract_and_candidates.py:852,1249` (CLI exit 3) and `tests/test_phase6_regressions.py:343` (rule missing). A [two-key local config](tools/settings.json) fixed all three. The cp1252 test passed under emulation. Native Windows remains **UNVERIFIED**.

The replay created both workspaces and both `MIMI_REPORTS_DIR` destinations under `/tmp/mimi-review.DWteYQA4`. Source copies were mode 0444. All four external files passed post-run SHA-256 checks. MasterDB returned `quick_check=ok`, `query_only=1` and zero WAL, SHM or journal files before and after. Only synthetic fixtures were used for destructive failure simulations.

### Real-data exercise

The baseline used `python -m mimi --config "$base/tools/settings.json" --json validate-glossary` and the same command with `extract` twice. The modified copy used the same three invocations without the config override. All six exited 0. Both runs used explicit `MIMI_GLOSSARY_PROFILE=v3-safe-external-1`. [Aggregate CLI results](evidence/real-inputs.json).

- Coverage resolved **378/378 playable units**, 69/87 non-playable units, 61/61 applicable variants and 26/26 guilds. There were 403 active glossary entries. No attached provenance supplied a game version.
- Each first extraction produced **74,649 entries** from 31 tables and 465 units, with 1,189 non-Japanese values quarantined. Each repeat reported 74,649 unchanged, zero new, stale or removed. The naming summary also matched.
- Among 1,183 name occurrences, 1,113 resolved, 70 were unresolved, **1,111 were reserved** and 72 required review. Two resolved names required review. These are measured counts for this glossary. The upstream commit message cites 1,112 reserved and 1,016 abstentions. This run found 1,111 and 1,051. The cause of the difference is **UNVERIFIED**. Pin the glossary bytes with each benchmark.
- All 13 held commands returned exit 4 and a glossary-profile error. [Stress results](evidence/stress.json) and [overlay comparison](evidence/trial-stress.json) include the command names. The script called the isolated matcher and planner directly. It did not enable a downstream CLI.
- **74,649 = 10,931 skipped skill-action regex rows + 1,111 reserved + 62,607 eligible.** All eligible IDs appeared exactly once across 44,112 representatives. No reserved ID leaked. There were 1,051 abstention records, zero matcher conflicts and 282 representatives with multiple contexts. None of those linked groups had different term-ID sets on this input.
- **364 of 382 reserved keys** also occurred among 6,470 eligible rows. [Independent split](evidence/share.json) found 6,468 non-name rows plus two review names. The naming report counts 6,469 other-field occurrences across *all* name keys, a different population. Checking IDs alone leaves these shared runtime keys exposed.

| Term cap | Batches | Peak terms | Peak entries | Peak JP chars | Peak rendered glossary bytes | Planner warnings |
|---:|---:|---:|---:|---:|---:|---:|
| 60 | 2,100 | 45 | 80 | 5,996 | 15,903 | 0 |
| 15 | 2,176 | 15 | 80 | 5,996 | 6,100 | 0 |

[Stress harness](tools/stress.py) used all active rows without pattern coverage or seeding, grouped by category, unit and sibling record. It verified representative multiplicities, term unions, batch numbering and glossary-block JSON. Preparation took 7.294 s. Planning and rendering took 0.328 s and 0.342 s. Peak process RSS was 242,088 KiB including harness state. These are single-run observations. With both entry and JP-character limits set to 1, one real sibling bundle yielded **4 items, 144 characters and no warning**.

### Vector scope and limits

[Vector harness](tools/vectors.py) read contract revision 1 from the separate attachment and materialized only temporary fixture copies. [Results by ID](evidence/vectors.json) matched across both trees. **55 checks passed, zero failed, 72 UNVERIFIED** out of 115 cases and 12 policy cases.

- 42 reference substitution projections checked ordered unmasked spans against expected term, entity, source ID, English, honorific slot and matched text fields, plus stutters, supplied unmasked IDs or sentinel refusal where applicable. These include reversed aliases. No masking engine was used.
- Three display cases, two gated conflict load refusals, one ambiguous-occurrence abstention, six malformed glossary refusals and one successor-cycle refusal passed.
- **UNVERIFIED** covers 56 verify cases, 12 scan cases, display-only speaker policy, snapshot drift, token-free session mismatch and the Misora bracket case. Full contract certification, native PowerShell/.NET, Unity/XUAT runtime behavior, a real human TL tree, live AI behavior, native Windows locks, hard power loss and production v3 downstream behavior are also **UNVERIFIED**. No paid or external LLM call was made.

## 2. Static Code Findings

Line numbers refer to the [original source](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/69968bdb7fa267c446ae978964dd403991f38f73). “Reproduced” links behavior to the [safety tests](modified/tests/test_sandbox_guards.py), [baseline failures](evidence/control-red.txt) or [diagnostic probes](tools/observations.py). P0 blocks use on irreplaceable data. P1 blocks automated apply or v3 activation. P2 affects portability, quality or throughput.

### P0 · Source and human work

**1. A writable workspace can be the source itself. Reproduced.** `src/mimi/cli.py:261–279,328–330` constructs the workspace before a workspace-profile check. `src/mimi/db/store.py:25–38` enables WAL and executes schema DDL immediately. The read-only URI in `src/mimi/extract/readonly.py:59–83` cannot protect another connection. With a hard-linked synthetic source as workspace, even `status` returned 0 and changed source bytes. Reject canonical-path and same-file collisions with derived DB, reference DB and glossary before constructing the store. Also identify a workspace by a positive schema signature before migrating an existing unrelated DB. The overlay adds the CLI alias check. Direct callers and misidentified unrelated databases remain risks.

**2. A pasted response can replace an approved human translation. Reproduced.** `src/mimi/workpack/importer.py:69–97,113–163,187–211` accepts loose mappings, coerces non-strings, scans every reply and substitutes the current source hash when membership is missing. `src/mimi/db/store.py:227–262` records history and then unconditionally replaces the active row. A nonexistent pack and a genuine pack both changed `Human / APPROVED / human` to `Agent / REVIEWED / web_ai`. An Items pack could also write a Character entry. History helps recovery, but the new value can ship immediately. Check exact membership, unique typed IDs and protected status for **every linked target before writing any target in that response**. Quarantine rejected responses outside the active translations table.

**3. Drift can disappear after revalidation. Reproduced.** `src/mimi/workpack/splitter.py:381–386,453–490` reuses positional IDs and replaces membership. `src/mimi/workpack/validator.py:75–82` detects a changed source only if an expected hash survives. The importer stores flagged output under the current hash. `src/mimi/cli.py:461–501` omits the old expected hash on revalidation and promotes a passing FLAGGED row. A synthetic source-hash change ended as `REVIEWED` bound to the new hash. Re-splitting also reused `items_Items_p01`. Block drift before upsert, preserve immutable membership and compare against the translation visible when the pack was issued. Never automatically clear identity failures as ordinary text repairs. The overlay handles incoming replies. Previously contaminated rows still need review.

**4. Default apply skips two classes of manual edits. Reproduced.** `src/mimi/xuat/exporter.py:391–426,448–520` checks only destinations in both the current plan and the managed registry. A hand-written file at an unregistered target was overwritten. A dirty registered file dropped by the new plan was pruned. Both had backups, but neither action needed force. Compute one write set covering creates, replacements and removals. Require nonexistence on create and the registered preimage on update or removal. Recheck immediately before mutation. The overlay adds preflight. A concurrent editor can still race the operation.

**5. Undo can erase later work or claim success with missing backups. Reproduced.** `src/mimi/xuat/archiver.py:434–491,570–605` checks created and updated destinations only. It restored over a recreated orphan, deleted an equal-content file in a different translation tree and marked a run undone despite a missing previous file. Bind each run to the exact Text directory, verify run state, containment, all backup hashes and expected absence of removed files before the first write. Preserve the run as active on failure. The overlay checks the recorded project root and backup integrity. Exact subdirectory binding and recovery after interruption still need work.

### P1 · Unsafe automation and v3 integration

**6. Multi-file apply can escape the undo ledger. Reproduced, still open.** `src/mimi/xuat/exporter.py:427–448,497–554` writes an IN_PROGRESS manifest, mutates files, marks COMMITTED and only then registers the run. `src/mimi/xuat/archiver.py:272–316,357–375` also changes unmanaged files before flushing their retirement records. An injected exception on the second replace left one changed file, an IN_PROGRESS manifest and zero DB runs. Ordinary undo starts from the DB. Add a startup scan for orphan manifests, a durable per-file plan including retirement, and recovery that compares current bytes to both known hashes before resuming or restoring. Never guess when neither matches. Test failures before and after every replace, unlink and SQLite commit.

**7. Snapshot copying silently drops live WAL data. Reproduced.** `src/mimi/extract/readonly.py:40–56,72–83` allows sidecars under copy mode but copies only the main file. `src/mimi/extract/extractor.py:159–171` hashes the original before reading and always requests copying for a reference DB. After checkpointing a synthetic table and committing one WAL-only row, the live connection counted 1 and Mimi counted 0. The existing `tests/test_extract_and_delta.py:106–132` uses an empty WAL. Refuse active sidecars and require a closed, checkpointed input. The overlay permits a regular zero-length WAL in copy mode for compatibility. It does not make live database copying reliable.

**8. Partial and failed sessions can proceed to apply. Reproduced.** `src/mimi/workpack/importer.py:152–163,207–211` calls a nonempty response VALIDATED even when entries were omitted or all IDs were unknown. Duplicate IDs wrote twice and integer 42 became English text. `src/mimi/runner/backends.py:117–122,136–156` skips existing nonempty replies. `src/mimi/runner/pipeline.py:106–158,170–195,223–249` imports the whole folder again, including repairs, and exports before audit. `src/mimi/cli.py:621–647` returns 0 on a normally returned result. Invalid JSON and a one-item partial response both produced a live synthetic file with exit 0. Require a complete expected pack set before automatic export. Preserve partial manual progress as IMPORTED. The overlay enforces this distinction. A good file can still update the workspace before another file fails.

**9. Preview can hide removals and report a false zero. Reproduced, still open.** `src/mimi/xuat/exporter.py:349–386,411–425` returns before computing orphans and reuses the staging directory. `src/mimi/cli.py:551–573` overlays files without passing removals. `src/mimi/xuat/simulator.py:36–65,136–184` accepts removals, loops only over after-keys and never increments `still_shadowed_by_unmanaged`. With zero files planned the old stage retained one file. Preview reported zero prunes, apply pruned one, and the key counts went 6 → projected 6 → actual 5 with zero reported value changes. A separate unmanaged winner also reported zero shadowed. Build a single plan with deletes, use fresh per-run stages, count removed keys and compare planned winners against actual winners. Scoped lines are skipped and ZIPs are filtered by `src/mimi/xuat/indexer.py:78–92`. Treat unsupported coverage as unknown.

**10. Reservation is by occurrence. XUAT ownership is by key. Measured exposure, downstream outcome UNVERIFIED.** `src/mimi/extract/glossary_v3_candidates.py:974–988,1049–1053` stores a per-entry decision. `src/mimi/workpack/v3_batching.py:285–311,372–379,410–448` returns false for an absent snapshot or missing row snapshot. Both negative controls recognized zero of the 1,111 reserved entries. The existing v2 SELECT in `src/mimi/workpack/splitter.py:185–199` omits `last_snapshot_id`. Reusing it for v3 would silently defeat the filter. `src/mimi/xuat/ownership.py:159–174,214–226,263–302` considers only eligible translations for conflicts and does not select name metadata or compare source hashes. A reserved name without an eligible translation cannot veto a divergent sibling value. Require a typed current snapshot at the v3 boundary. Audit all 364 overlapping keys before routing. A zero leaked-ID count does not prove safe global output.

**11. Profile corruption falls back to v2. Reproduced.** `src/mimi/extract/glossary_sync.py:56–79` treats malformed provenance like a legacy record. The synthetic guard accepted truncated JSON. Distinguish a valid old object without glossary metadata from unreadable data. The overlay rejects malformed markers. Centralize profile and workspace checks in shared operation entry points. The profile lists in `src/mimi/cli.py:45–73,299–330` do not protect every direct library call.

**12. Retirement can damage untouched bytes. Reproduced.** `src/mimi/xuat/archiver.py:149–185,277–315,532–550` decodes with replacement and later re-encodes retained text. Removing an identical duplicate converted an unrelated byte 0x80 to UTF-8 U+FFFD. Selection uses saved line numbers without rechecking the full source. Skip non-round-trippable files with a diagnostic, compare whole-file hashes and retain untouched byte ranges. The overlay skips undecodable retirement targets and checks candidate lines. Edited-file undo and manual sync at `src/mimi/xuat/indexer.py:377–431,459–476` still need strict decoding. Unknown added keys can produce zero updates while the managed hash advances. That last scenario is **UNVERIFIED**.

### P2 · Correctness, portability and performance

- **Validation and prompting.** `src/mimi/workpack/validator.py:84–119,162–190` checks tag multisets, not nesting. The probe accepted `</b>Text<b>`. Validate source-aware nesting and preserve legitimate placeholder reordering. UI length warnings begin above four times the configured threshold. `src/mimi/workpack/splitter.py:79–105,126–146,426–436` interpolates voice and terms into Markdown and truncates v2 guidance twice at 60. JSON encoding escapes embedded line breaks, so a literal backtick alone is insufficient evidence of a fence escape. `src/mimi/workpack/env_builder.py:104–124` copies external rules and rereads glossary bytes. Keep trusted instructions separate from all data, including previous replies and notes. Give a local agent only read-only input and one response destination. Actual model compliance is **UNVERIFIED**.
- **Portability.** `config/default_config.json:2–13`, `src/mimi/config.py:80–86,106–117` and `src/mimi/xuat/patterns.py:54–58` produced a missing extraction schema and zero rules on Linux. A nonexistent explicit config can silently fall back to defaults. Ship portable relative paths, reject missing explicit config and print resolved paths before writes. Machine-specific drives remain configurable in the overlay. `src/mimi/xuat/codec.py:420–449` returns success on PowerShell failure. On this host, `PYTHONPATH=src python -c 'import shutil; from mimi.xuat.codec import verify_dotnet_regex; print(shutil.which("powershell"),verify_dotnet_regex("^abc$",use_powershell=True))'` returned `None (True, '')`. Report **UNVERIFIED** when the requested engine is unavailable and block explicit verification-dependent apply.
- **Budgets.** `src/mimi/workpack/v3_batching.py:617–664` checks entry and character overflow only when a batch already contains items. The term-specific split has no equivalent for oversized sibling text. Define the policy explicitly, warn on atomic overflow and measure full prompt UTF-8 bytes. The 15,903-byte peak was glossary data alone.
- **Throughput.** `src/mimi/extract/glossary_v3_matcher.py:694–710,902–915` scans both entry collections per occurrence. `src/mimi/workpack/v3_batching.py:174–185` uses list membership for occurrence IDs, potentially quadratic on a hot key. Use insertion-ordered dictionaries for membership, then benchmark a bounded cache keyed by snapshot, exact JP, context, authorization and regex flag. Keep per-occurrence attribution. The sample run does not justify a new indexing dependency.

## 3. Strategic Critique / Feature Ideas — proposals

### Recommended sequence

1. **Protect the existing v2 workflow first.** Review the safety changes in small commits. Start with source identity, strict import preflight and full write-set protection. Add automated fault injection and recovery before trusting unattended apply. Keep a verified backup of the human tree outside the output directory.
2. **Make RT-05 a pack contract.** Use a small immutable Python dataclass shared by splitter, importer and repair. Include profile, contract revision, snapshot ID, source and glossary hashes, matcher version, relevant config digest, representative and linked IDs, per-target source and previous-translation fingerprints, occurrence contexts, reservation decision and prompt digest. Store a canonical JSON manifest under a content-derived ID. Retain historical manifests separately from the list of open packs. The existing `src/mimi/db/schema.sql:8–17,199–218` already provides provenance, workpack paths and linked JSON. No schema bump is necessary for a first implementation.
3. **Bind replies even without tokens.** Require the current pack ID and manifest digest in v3 replies. Recompute from trusted local evidence, including the current workspace, before opening the write transaction. Recheck affected rows inside it. Require a one-to-one representative set and validate each linked occurrence independently. Reject missing or extra IDs, duplicates across files, replay against a newer translation, changed context or policy, and removed or reserved targets. Keep partial replies in a resumable inbox. A repair gets its own ID and explicit parent. A digest identifies the intended inputs. It does not authenticate an AI.
4. **Implement RT-06 Gate 5 on occurrence rules.** `src/mimi/extract/glossary_v3_matcher.py:248–284,575–606` already captures independent avoid rules. `src/mimi/workpack/v3_batching.py:687–719` emits a condensed prompt view, which loses audit details. Recompute matches under the pinned snapshot or use a verified private ledger. For each occurrence evaluate each contributing alias and canonical rule with its own case, boundary, plural and severity semantics. Keep advisory and error hits separate. Return source span, rule ID, offending English span and recommended spelling. Test opposite severities, reverse order, abstentions, overlaps, stutters and unchanged JP with a changed glossary. Do not infer a speaker from a display override.
5. **Make shared-key safety a prerequisite for RT-07 export.** Join every active occurrence to its effective lookup key before applying status filters. Compare approved human values, deterministic candidates, translations, unmanaged winners, scopes and rule coverage. Where one global value agrees with all applicable constraints, emit once. If a reserved value conflicts, withhold the whole key. If manual evidence is unresolved, route it to a small review queue. Persist decisions by key plus evidence digest so only changed decisions reopen. Verify winner changes and lost keys against the same plan used by apply.

### Architectural judgment

The main maintenance cost is duplicated decision-making. The CLI, pipeline, splitter, importer, ownership planner and simulator each infer a slightly different meaning of “eligible”. The current 1,239-line naming module also combines evidence collection, policy and reporting. Avoid adding another parallel v3 pipeline. Extract three small pure functions for occurrence eligibility, response acceptance and key-level export decisions. Keep v2 and v3 as explicit policy adapters. Derive Markdown, JSON and CLI counts from the same result objects. Keep writes in a thin executor that consumes a verified plan.

For a solo maintainer, prioritize these zero-API-cost improvements.

| Feature | Concrete output | Acceptance condition |
|---|---|---|
| `doctor` | Resolved locations, same-file checks, schema and rule availability, source sidecars, writable destinations, runtime verification flags | No DB initialization or source writes. Bad paths fail before migrations. |
| `review-keys` | Local CSV or HTML grouped by shared key, human winner, proposed value, reason and affected count | Start with the 364 overlapping keys. Reopen only changed evidence. |
| `inbox` | Current, stale, missing, conflicting and duplicate responses with a small retry list | Re-running the same inbox changes no accepted human work. |
| `recover` | Pending manifests, changed paths, backup hash status and a dry-run restore plan | Simulated interruption after each mutation is recoverable or explicitly blocked on external drift. |
| Update impact report | Count changed JP, changed policy only, added and removed links, and translation-memory candidates | A glossary-only update queues just the affected occurrences for revalidation. |

### What the sandbox changes and what remains open

[modified/](modified/) mirrors the source tree and contains only changed files. For a disposable comparison, copy its contents over a clean checkout of the pin. [tools/replay.sh](tools/replay.sh) does that automatically in a temporary directory. Do not point this prototype at a production workspace.

- The overlay normalizes relative paths, checks CLI input aliases, refuses active snapshot sidecars, rejects malformed provenance, adds a content suffix to newly issued v2 IDs and stores a prior-English fingerprint per link. The import preflight rejects invalid membership, duplicate or ill-typed data, drift, removed targets and protected rows. A partial direct import remains IMPORTED. The stricter parser requires raw JSON or one fenced block. Loose prose slicing is intentionally removed.
- Automatic pipelines require the current manifest or explicit generated pack set and stop before export on incomplete or faulty input. A repair now has different content-derived filenames when its inputs change. Users who rely on positional v2 filenames, multiple replies per pack, human-origin retranslations or manifest-free finish need a compatibility decision. Old packs lack the new fingerprints. A previously approved value requires explicit human resolution.
- Apply preflights untracked destinations and dirty orphans. Retirement skips undecodable files. Undo checks root containment, state, backup hashes and recreated removals. The overlay does **not** deliver atomic multi-file recovery, race-free path handling, full staged-delete simulation, strict decoding in every edit path, a complete v3 manifest, or Gate 5 and shared-key activation. It does not repair existing workspace damage. Unsafe outcomes in the diagnostic scenarios are documented separately from the 230-test suite.

**Release criterion.** Keep the holds until a stale or unrelated reply produces zero protected writes, every shared key has a justified effective winner, preview predicts each deletion, and an interrupted apply can be recovered without losing edits made after the interruption.

