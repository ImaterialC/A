# GLOSS-V4-ADV core handoff · 2026-12-23

Implementation only, uncommitted in `D:\Misora-Editor-gloss-v4-adv` on `feat/gloss-v4-adv-cutover` from `origin/main@0078ac411fe06471508a7e495e1b61479e3f4d5a`. Plan `A@d0b72b48`. Original checkout, desktop v3, launcher and version untouched.

## Changes

- Added `core/story_bundle.py` and `core/story_files.py` for strict TextAsset selection, round trips, safe paths and atomic publication. Removed `core/story_batch/{__init__,__main__,cli,extract,models,rebuild,verify,workpack}.py`. No importer.
- `core/story_workflow.py` queues IDs. First send loads the native directory and resolves `--master-db` (config `master_db`, env `MISORA_STORY_MASTER_DB`, default `<cdn_root>/master_cdb_derived.db`) or explicit `--no-db`. A staged private directory under `jobs/<run>` and atomic `.local` record precede exchange. Resends and apply replay against the same glossary without DB access. Interrupted publication with an orphan job fails closed. Preserve it and cancel/requeue.
- `core/story_packet.py` maps metadata, labels, print/tag segments and choices to opaque single-line IDs. Only explicit reviewed evidence enables attribution. Optional `--attribution` JSON example `{"1125001":{"sha":"<bundle SHA-256>","lines":{"27.0":{"speaker":1191,"unit":112501,"evidence":"<independent confirmation>"}}}}`. Keys use zero-based record and span positions including blanks. Without evidence all dialogue stays unvoiced and flagged. Choice #91 nonnumeric arguments are treated as option text, numeric arguments preserved. Verify real layouts before rollout.
- `core/story_worker.py` checks exact v4 replies, token counts per ID, restoration, ruby, variables and breaks. Agent exchange under `exchange/<run>`, ZIP and web use only prompt and masked packets. Repair returns a full episode. Host runs apply separately. `core/story_apply.py` edits bound arguments, checks reopened bytes and box structure, retains receipt-only undo. Review flags and gaps stay local.

## Test focus and remaining chores

Only Windows `py -3.12 -B -W error::SyntaxWarning -` with UTF-8-sig in-memory compile succeeded for six production modules. No imports or runtime tests run.

- [ ] Port opener and path negatives into headless coverage. Replace v2 workflow tests, remove batch suite and sync CI registration, counts and v3 suite assertion. Verify Rule 22 and desktop isolation.
- [ ] Exercise agent, ZIP and web, resend after DB removal, explicit no-DB, changed glossary/source/state, duplicate IDs, cross-segment masks, ruby, variables, mixed breaks, choices, partial holds and old/new queue isolation. Test historical undo twice and missing/edited outputs.
- [ ] Pilot disposable real stories with pinned v4 and derived DB. Include bare Rin, confirmed crossover, groups, unknown suffix/NPC, snow, narration and choices. Record hashes, flags, gaps, holds, reopen and rollback. No bulk use before pilot.
- [ ] Supersede DEC-29, update Architecture and CLI docs, regenerate and check N-4, run full gates, commit and push branch. Roll back by stopping dispatch, preserving jobs and receipts, undoing verified installs and returning to baseline. Never pass v4 jobs to older code.
