# [HANDOFF: READY FOR TESTING & CHORES]

## Changes
Section 2 is implemented in Leave-it-to-Mimi as local source changes on baseline 8f27b3d. wizard.py and auto_flow.py pass mode to manifest.verify_generation. manifest.py resolves canonical v3 IDs, reciprocal ownership and exclusions across linked comment rows. project_packet freezes the four voice fields. protocol.py budgets one speaker per turn and scopes it to marked dialogue. agent_job.py explains the markers. No upstream glossary edits.

## Verification
Python 3.12 py_compile passed for all five changed source files. Targeted dispatch, Worker Protocol v2 and RT-05 suites passed 33/33 with PYTHONUTF8=1. Full suite passed 363/363 with PYTHONUTF8=1. The initial targeted run without UTF-8 mode had 5 subprocess output decoding failures from the Windows CP932 console; rerun passed.

## Remaining Chores
Live Maho/GuP dry-run remains unverified. Manually inspect generated turn payloads for homonyms, variant ownership, both exclusions, mixed sections, long guidance and the 12,000-byte boundary. ZIP/GitHub contracts were covered by the passing suite, though no live external run was performed.
