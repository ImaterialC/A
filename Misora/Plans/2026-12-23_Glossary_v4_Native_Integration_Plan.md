# Misora Glossary v4 native integration

Give ADV story translators canonical terms and character voices from Glossary v4. Use Option B to read the manifest and its domain files directly. Never rebuild a v3 monolith or add a compatibility shim.

## In scope

- Design the ADV path through `story_workflow.py`, `story_packet.py`, `story_worker.py` and `story_apply.py`, from extraction through review, apply and rollback.
- Decide which responsibilities to keep, replace or retire in `core/glossary_plugin/`, `core/story_glossary.py` and `core/story_batch/`.
- Define what must pass before a bounded real-story pilot and wider use.

## Open questions

- Can the ADV CLI ship before the desktop glossary? Separate releases would let translators pilot ADV sooner. A joint release would avoid a period when the two tools support different glossary formats.
- Should the worker receive masked segments through upstream `Assignment` or keep Story CLI v2’s visible text? The [cast audit](../Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md) found that `Assignment` always masks and has no segment model. Misora must preserve box and segment identity either way.
- What evidence identifies a speaker when labels are ambiguous, a crossover shares a name or only the scene cast is known?
- Which operations require a pinned `master_cdb_derived.db`, and what should happen if it is absent or changes?
- Which legacy commands or saved jobs still need a migration path before retirement?

## Out of scope

CLI automation for LipSyncOthers and Movie Subtitle belongs to a separate track after Glossary v4 stabilizes. This narrows the combined rollout in the [priority note](../Comms/2026-12-23_Glossary_v4_Audit_Feedback_And_Priority_Order.md).

## Planning baseline

Use [Misora main at 1d2e9b1b](https://github.com/ImaterialC/Misora-Editor/tree/1d2e9b1b5a8d0aae4e0c3060f373a4446fba095a) and [PriconneRe-TL at b3b12ded](https://github.com/ImaterialC/PriconneRe-TL/tree/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/docs/glossary). Read the [handoff](../Comms/2026-12-23_Glossary_v4_Integration_Handoff.md) at `5e76a997` alongside the audit at `44b38143` and feedback at `22e354f8`. The audit reported a supported-data validation failure. Its resolution and a live pilot remain unverified.
