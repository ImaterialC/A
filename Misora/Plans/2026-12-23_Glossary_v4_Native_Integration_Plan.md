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

## Proposed worker contract

Follow the [upstream contract](https://github.com/ImaterialC/PriconneRe-TL/blob/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary/CONTRACT.md). Create an `Assignment` on the host for each batch. Send only `payload()` with opaque IDs. Keep the original keys, segment map, native breaks and restoration ledger local. An unmasked v2 exchange would require a separate upstream contract.

For example, a Japanese name in segment 1 might read better in English in segment 2. Today `story_worker.canonical_error` checks the whole box. Upstream `finish()` evaluates one ID at a time.

| Proposed boundary | Consequence for that name |
|---|---|
| One ID per translatable segment or smaller single-line span | Keep the token in segment 1. Hold a move across IDs for review. |
| One ID for the box | Allow movement within the box, but design and validate a reversible encoding for boundaries and native breaks first. |

Rebuild the assignment from the same inputs before applying a reply. Run `finish()` locally before Misora checks restored text for residual tokens, variables, ruby pairs and line breaks. Surface gaps and review flags. Block installation on holds or changed inputs.

## Open questions

- Should the masked ADV pilot keep tokens within each segment or allow movement across a box?
- What evidence identifies a speaker when labels are ambiguous, a crossover shares a name or only the scene cast is known?
- Which operations require a pinned `master_cdb_derived.db`, and what should happen if it is absent or changes?
- Which legacy commands or saved jobs still need a migration path before retirement?

## Out of scope

CLI automation for LipSyncOthers and Movie Subtitle belongs to a separate track after Glossary v4 stabilizes. This narrows the combined rollout in the [priority note](../Comms/2026-12-23_Glossary_v4_Audit_Feedback_And_Priority_Order.md).

## Planning baseline

Use [Misora main at 1d2e9b1b](https://github.com/ImaterialC/Misora-Editor/tree/1d2e9b1b5a8d0aae4e0c3060f373a4446fba095a) and [PriconneRe-TL at b3b12ded](https://github.com/ImaterialC/PriconneRe-TL/tree/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary). Read the [handoff](../Comms/2026-12-23_Glossary_v4_Integration_Handoff.md) at `5e76a997` alongside the audit at `44b38143` and feedback at `22e354f8`. The [audit](../Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md) reported a supported-data validation failure. Repeat the strict validator in isolation at the pin and capture its exit code and both output streams separately from test discovery. Its resolution and a live pilot remain unverified.
