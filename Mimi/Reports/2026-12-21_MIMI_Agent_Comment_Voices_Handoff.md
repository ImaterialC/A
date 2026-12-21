# [HANDOFF: READY FOR TESTING & CHORES]

## Changes
[Section 2](../Plans/2026-12-21_MIMI_Character_Voices_Worker_Protocol_V2_Plan.md) on Mimi main 8f27b3d, local edits only. wizard.py and auto_flow.py pass mode to manifest.verify_generation. manifest.py checks canonical v3 IDs, reciprocal ownership and both exclusions across linked comment rows. project_packet freezes four fields. protocol.py budgets one speaker per turn and scopes it to marked dialogue. agent_job.py explains the markers. No upstream edits.

## Test Focus
Check base and listed variants, ambiguous links, raw and primary exclusions, and zero hints for all 34 GuP rows including six skins. Check mixed packs in either order, resume, 12,000 bytes and oversized entries.

## Remaining Chores
Python 3.12 py_compile passed on the five files. Regression authoring, tests, live Maho/GuP dry run, RT-05, frozen jobs, v2, ZIP and GitHub compatibility remain unverified.
