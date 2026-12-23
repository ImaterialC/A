# Mimi collection, batching and Global import handoff

[HANDOFF: READY FOR TESTING & CHORES]

Local implementation on Leave-it-to-Mimi main at 457a4a84a66ed60fca73446906fe6b8d4555644a. Python 3.12 py_compile passed once on all nine changed Python files. Schema version remains 2. Source changes are unstaged.

## Changes

- src/mimi/workpack/importer.py updates each collected pack and receipt independently of aggregate reports. Assignment results use unescape_xuat_field.
- src/mimi/ops/auto_flow.py groups ordinary work before owner skills in _interleave_agent_skills. Target 12 skills or six units. Flush a nearly full cohort early if the next owner would create a separate tail larger than two. Shared work stays last.
- src/mimi/glossary/assignment.py and src/mimi/ops/manifest.py carry active v4 rules into project_packet, align structured token checks, correct birthday and guildhouse labels and expose sibling English.
- src/mimi/ops/protocol.py and src/mimi/ops/agent_job.py share style instructions, print rules after each batch header and normalize quotes and JP-gated rupie spellings outside protected spans.
- src/mimi/config.py, config/default_config.json, src/mimi/extract/global_masterdb.py, src/mimi/cli.py and auto_flow.py add HomeScreen RHS stripping, JP-gated Ooedo and exact global_masterdb.exclude_entries for manual and automatic imports. The list defaults to empty. Preserve the pre-existing unit_data.comment LHS edit separately when staging.

## Test Focus

- Collect multiple clean, partial and flagged packs with and without reports. Check receipts, replay protection, aggregate logs and XUAT backslashes, CR, LF and equals.
- Measure pack counts and worker turns on a disposable dispatch. Check priority, filtered, sparse, skills-only, shared and oversized cohorts for missing or duplicate groups.
- Check birthday recipient, night, guildhouse triggers, sibling names, structured tokens, hard versus advisory avoid rules and case-only variants. Inspect batch and step headers, prose versus effects, protected spans and currency casing.
- Verify the exact Yuki record key before configuring table.field:record_key. Dry-run a disposable Global re-import. Check composite keys, shared propagation, stale Global removal, approved and manual preservation, Ooedo boundaries, RHS wrapping and unchanged second-sync fingerprint. The quality filter version and RHS defaults invalidate previous fingerprints.

## Remaining Chores

All behavioral checks above are unverified. Chores owns regression tests, lint, docs, disposable DB checks and live smoke. No live translation data was edited.
