# Misora Glossary v4 native integration

Give ADV story translators canonical terms and character voices from Glossary v4. Use Option B to read the manifest and its domain files directly. Never rebuild a v3 monolith or add a compatibility shim.

## In scope

- Design the ADV path through `story_workflow.py`, `story_packet.py`, `story_worker.py` and `story_apply.py`, from extraction through review, apply and rollback.
- Decide which responsibilities to keep, replace or retire in `core/glossary_plugin/`, `core/story_glossary.py` and `core/story_batch/`.
- Define what must pass before a bounded real-story pilot and wider use.

## ADV first

**Ship ADV first through two or three independently mergeable PRs to main.** Build a shared native v4 core for ADV and the later desktop migration. Desktop v3 may remain isolated during this interval. ADV must run without loading any v3 consumer.

### Proposed split

1. **Shared core.** Load and validate all nine domains from the manifest into one immutable snapshot. Prove deterministic identity and rejection of missing or conflicting inputs without changing existing callers.
2. **Separate ADV from legacy batch.** Move the bundle opener and file safeguards used by ADV to neutral modules. Preserve exact bundle selection, round-trip checks and output safety. Verify both callers before removing any legacy imports. This PR can land independently of the first.
3. **Switch ADV end to end.** Change packet generation, worker exchange, review, replay and apply together after both prerequisites. Test a complete episode, reject stale packets and verify rollback before wider use. For two PRs, combine the first two preparatory changes.

At the Misora pin, `story_packet.py` imports the desktop loader and speaker resolver directly. Its bundle opener also imports legacy code through `story_batch.extract`. Both `story_apply.py` and `story_workflow.py` use `story_batch.models`. Removing the batch package first would break ADV.

## ADV worker contract

Follow the [upstream contract](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/CONTRACT.md). Create an `Assignment` on the host for each batch. Send only `payload()` with opaque IDs. Keep the original keys, segment map, native breaks and restoration ledger local. An unmasked v2 exchange would require a separate upstream contract.

**Mask each segment separately for the initial ADV rollout.** Keep a name token from segment 1 in segment 1 even when English word order favors segment 2. Hold cross-segment moves for review. The existing whole-box check in `story_worker.canonical_error` cannot enforce this alone.

Proposed host flow for one episode:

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

Acceptance cases for the pilot:

- Send with DB A, replace it with DB B, then apply the same reply. Repeat with no DB present. Both must restore the same result as the control run with A.
- Start a fresh run with B and verify it uses B automatically. Run explicitly without a DB even when B exists and verify no unit attribution is sent.
- Change the source bundle or damage the local restoration ledger. Verify that installation stops independently of DB availability.

## Proposed legacy retirement

After moving shared helpers, retire `python -m core.story_batch` and its `extract`, `export`, `verify` and `rebuild` commands. Keep existing workpacks, replies, Story CLI v2 run folders, outputs and receipts intact. Finish pending jobs with their original compatible version and inputs, or re-extract under v4. Reject old formats with clear instructions before any write. Preserve access to rollback for installed episodes.

An alternative is a one-time importer for unfinished translations. It would have to match original source and segment identities, regenerate v4 assignments and validate each candidate before reuse. It would never load a v3 monolith into the native core.

## Open questions

- Retire the old commands and preserve historical files as-is, or include a one-time importer for unfinished translations?

## Out of scope

CLI automation for LipSyncOthers and Movie Subtitle belongs to a separate track after Glossary v4 stabilizes. This narrows the combined rollout in the [priority note](../Comms/2026-12-23_Glossary_v4_Audit_Feedback_And_Priority_Order.md).

## Planning baseline

Use [Misora main at 1d2e9b1b](https://github.com/ImaterialC/Misora-Editor/tree/1d2e9b1b5a8d0aae4e0c3060f373a4446fba095a) and [PriconneRe-TL at b3b12ded](https://github.com/ImaterialC/PriconneRe-TL/tree/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary). Read the [handoff](../Comms/2026-12-23_Glossary_v4_Integration_Handoff.md) at `5e76a997` alongside the audit at `44b38143` and feedback at `22e354f8`. The [audit](../Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md) reported a supported-data validation failure. Repeat the strict validator in isolation at the pin and capture its exit code and both output streams separately from test discovery. Its resolution and a live pilot remain unverified.
