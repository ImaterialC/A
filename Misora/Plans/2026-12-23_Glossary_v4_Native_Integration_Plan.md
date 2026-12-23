# Misora Glossary v4 native integration

Give ADV story translators canonical terms and character voices from Glossary v4. Use Option B to read the manifest and its domain files directly. Never rebuild a v3 monolith or add a compatibility shim.

## In scope

- Design the ADV path through `story_workflow.py`, `story_packet.py`, `story_worker.py` and `story_apply.py`, from extraction through review, apply and rollback.
- Retire `core/story_batch/` without an importer. Plan a separate desktop migration for `core/glossary_plugin/` and `core/story_glossary.py`.
- Define what must pass before a bounded real-story pilot and wider use.

## ADV first

**Ship ADV first through two or three independently mergeable PRs to main.** Build a shared native v4 core for ADV and the later desktop migration. Desktop v3 may remain isolated during this interval. ADV must run without loading any v3 consumer.

### Recommended three PRs to main

1. **Shared core.** Load and validate all nine domains from the manifest into one immutable snapshot. Prove deterministic identity and rejection of missing or conflicting inputs without changing existing callers.
2. **Separate ADV from legacy batch.** Move the bundle opener and file safeguards used by ADV to neutral modules. Preserve exact bundle selection, round-trip checks and output safety. Verify parity, switch ADV imports and retire the batch CLI in the same PR. This PR can land independently of the first.
3. **Switch ADV end to end.** Change packet generation, worker exchange, review, replay and apply together after both prerequisites. Test a complete episode, reject stale packets and verify rollback before wider use. For two PRs, combine the first two preparatory changes.

At the Misora pin, `story_packet.py` imports the desktop loader and speaker resolver directly. Its bundle opener also imports legacy code through `story_batch.extract`. Both `story_apply.py` and `story_workflow.py` use `story_batch.models`. Removing the batch package first would break ADV.

### Shared core and ownership

Use a headless `core/glossary_v4/` package with a narrow adapter to the pinned upstream implementation. Package a reviewed revision of the reference code with its dependencies and attribution, subject to license review. Treat the configured glossary directory as data only. Keep the canonical files upstream and record the adapter revision for replay.

Start at `manifest.json` and load characters, nicknames, guilds, locations, terms, variants, units, rules and honorifics. Reject duplicate keys, missing domains, conflicting mappings and ambiguous equal-priority matches. Bind the manifest and domain contents to the job. Expose typed lookups, evidence, diagnostics and assignment operations. Never expose a synthetic v3 catalogue.

| Owner | Responsibility |
|---|---|
| `story_workflow.py` | Keep scanning and queue selection. The pinned `create()` builds packets before `send()`. Move final resolution and packet creation to first dispatch. Persist the complete local job atomically before exposing a payload. Reuse it on resend and repair. |
| `story_packet.py` | Replace the v3 loader and speaker imports. Map Box 0 metadata, dialogue, choices and segment addresses to opaque IDs. Keep original keys and attribution evidence local. |
| `story_worker.py` | Keep the worker independent of Tk, UnityPy and the DB. Validate response shape and IDs. Allow expected masks in transit. Run checks that reject residual masks only after host restoration. |
| `story_apply.py` | Recheck source and job integrity, replay locally, validate restored text, rebuild in scratch, reopen and verify, then install atomically per episode. Preserve existing ownership checks and receipts. |

Version the job and response formats together. Update agent and web prompts, collection and repair paths together. Export only the worker payload and required instructions. Exclude raw arc overviews, job folders, source paths and restoration data. A held episode must leave independent episodes available.

## ADV worker contract

Follow the [upstream contract](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/CONTRACT.md). Create an `Assignment` on the host for each batch. Send only `payload()` with opaque IDs. Keep the original keys, segment map, native breaks and restoration ledger local. An unmasked v2 exchange would require a separate upstream contract.

**Mask each segment separately for the initial ADV rollout.** Keep a name token from segment 1 in segment 1 even when English word order favors segment 2. Hold cross-segment moves for review. The existing whole-box check in `story_worker.canonical_error` cannot enforce this alone.

The proposed host flow covers one episode.

1. Map each opaque ID to its exact box, record and segment or separate metadata field. Split multiline text into single-line spans only where protected content stays intact. Preserve blank spans and breaks locally. Hold any unrepresentable input.
2. Reject missing, duplicate or unexpected IDs. Rebuild the assignment from the saved job state without querying the DB. Check token ownership per ID and call `finish()` with the original key. Keep flags and gaps visible for review.
3. Reassemble in source order and check restored text for residual tokens, variables, ruby pairs and native breaks. Block episode installation on holds or changed inputs. Test a moved token even when the box-wide token count is unchanged.

## Speaker evidence

The upstream contract separates the speaker from a name mentioned in the text. Require evidence tied to the specific line before assigning a voice or speaker-dependent rule. Scene membership, nearby lines, a label alone and numeric prefixes cannot prove identity. Keep narration and choices unattributed unless separately established.

The cast audit distinguishes base Rin from Deremas Rin (unit `112501`, owner `1191`). A bare Rin label with only scene evidence stays ambiguous. Omit speaker and unit from `Assignment.add` in that case. Unrelated terms can still match.

**Continue ambiguous dialogue with a nonblocking review flag.** Record the affected segment and reason locally. Suppress character voice, speaker-dependent address rules and identity waivers. Allow installation when all other checks pass. Test that an ambiguous Rin can pass while the same line with a damaged placeholder still blocks the episode.

## Database policy and job state

**Use the latest local DB at send.** Discover stories by filename and ID. For each new run, use the configured or present `master_cdb_derived.db` automatically. Read it through `units.resolve(db, root)`. Support an explicit no-DB mode that skips resolution and omits unit attribution. Independent speaker evidence and ordinary term matching still apply.

**Save the resolution results before dispatch.** In the local job folder, persist the selected mode, relevant unit mappings, attribution decisions, original keys, segment map and restoration state needed to reproduce that run. Keep these private and separate from the worker payload. A DB fingerprint or modification time is optional diagnostic information only. Exclude both from validation and run identity.

**Apply offline from the job.** Never open the current DB to apply, resume the same assignment or roll back. A DB update or removal cannot invalidate a sent job or force a restart. Preserve source, glossary, packet and reply checks. If required job state is missing or corrupt, stop before writing and identify the affected job. Never reconstruct missing state from a newer DB.

The pilot must cover these database changes.

- Send with DB A, replace it with DB B, then apply the same reply. Repeat with no DB present. Both must restore the same result as the control run with A.
- Start a fresh run with B and verify it uses B automatically. Run explicitly without a DB even when B exists and verify no unit attribution is sent.
- Change the source bundle or damage the local restoration ledger. Verify that installation stops independently of DB availability.

## Legacy retirement and desktop migration

**Retire the batch CLI without an importer.** After moving shared helpers, remove `python -m core.story_batch` and its `extract`, `export`, `verify` and `rebuild` commands. Keep existing workpacks, replies, Story CLI v2 run folders, outputs and receipts intact. Finish pending jobs with their original compatible version and inputs, or re-extract under v4. Reject old formats with clear instructions before any write. Preserve access to rollback for installed episodes.

**PR 2 removal checks.** Preserve the exact bundle selector, inventory, path ID, round-trip and file safety checks from `story_batch.extract` and `story_batch.models`. Move relevant coverage from `tests/test_story_batch_headless_contract.py` to the replacement suites. Update both `.github/workflows/ci-headless.yml` and its explicit suite assertion in `tests/test_glossary_v3_headless_contract.py`. Check that no active imports remain. Document the loss of legacy workpack, sparse selection and overwrite options.

**Keep historical recovery separate.** Test startup with a mix of old and new runs. Isolate old records from the active queue. For existing Story CLI receipts, retain the recovery route through `story_workflow.remove` and `story_apply.undo` without parsing v3 glossary data. Undo removes only the installed, unchanged file identified by its receipt. Test edited files, missing files and repeated undo. Preserve legacy batch outputs as user files.

**Desktop follows ADV.** Keep the current desktop path isolated while ADV ships. In a separate desktop change, switch settings from a monolith path to a manifest directory. Replace the loader, session and context logic in `core/glossary_plugin/` with the shared core. Port preview, selection and export behavior used by `misora.py` and its dialogs. Move the remaining `core/story_glossary.py` export responsibilities into a desktop adapter, then remove both v3 modules once their callers and tests have moved. Verify cancellation, preview, export and undo on Windows. Keep Tk and document mutation on the UI thread.

## Verification and rollout

1. **Core.** Run the pinned [local checks](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/CONTRACT.md#local-checks), conformance vectors and `tools.glossary.test_v4`. Compare native results against the reference. Capture the strict validator separately with `py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db <DB>`. Resolve any real failure before enabling bulk use.
2. **Dependency removal.** Verify the remaining CLI and desktop still start after batch removal. Test wrong bundle selection, unsafe paths, unchanged round trips and recovery. Run the replacement suites on Windows and Linux and ensure CI discovers them.
3. **ADV.** Extend `tests/test_story_workflow_headless_contract.py`. Exercise agent and web round trips, repeat sends, altered keys, repeated IDs, missing replies, broken masks, ruby pairs, variables, line breaks, metadata and mixed held and valid episodes. Confirm saved state alone supplies unit resolution at apply.
4. **Bounded pilot before bulk use.** On disposable real ADV inputs, trace extraction through live translation, restoration, review, installation, reopen and undo. Cover an unknown costume suffix, group member, ambiguous Rin, ordinary 雪 (snow), unknown NPC, narration and choices. Use marked negative fixtures for missing real cases. Record source and output hashes, flags, gaps, holds and rollback evidence. Require no guessed voices, leaked masks, unintended writes or unexplained structural changes.

For each PR record the commit, commands, environment, counts and skips. Regenerate and check the symbol index when indexed source changes. If rollout fails, stop dispatch, preserve jobs and receipts, undo only verified installs, and revert the affected PR before its prerequisites. Never feed new jobs to an older worker.

## Out of scope

CLI automation for LipSyncOthers and Movie Subtitle belongs to a separate track after Glossary v4 stabilizes. This narrows the combined rollout in the [priority note](../Comms/2026-12-23_Glossary_v4_Audit_Feedback_And_Priority_Order.md).

## Planning baseline

Use [Misora main at 1d2e9b1b](https://github.com/ImaterialC/Misora-Editor/tree/1d2e9b1b5a8d0aae4e0c3060f373a4446fba095a) and [PriconneRe-TL at b3b12ded](https://github.com/ImaterialC/PriconneRe-TL/tree/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary). Read the [handoff](../Comms/2026-12-23_Glossary_v4_Integration_Handoff.md) at `5e76a997` alongside the audit at `44b38143` and feedback at `22e354f8`. The [audit](../Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md) reported a supported-data validation failure. Repeat the strict validator in isolation at the pin and capture its exit code and both output streams separately from test discovery. Its resolution and a live pilot remain unverified.
