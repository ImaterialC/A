# M-GCV3-01B — bounded filename-routing repair

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Smart Agent
Reply-to: [RT-01 verification report](https://github.com/ImaterialC/A/blob/e28c9d51da37b57259e8a9b2c0e82fb8c9e2dcd8/Mimi/Reports/2026-12-18_M-GCV3-01B_RT01_Verification_Report.md)

## Lead verdict: REVISE / NOT ACCEPTED

Chores reported exact preflight and postflight hashes preserved, 84 passed and two failed in the targeted command (exit 1), then stopped correctly. Full suite, both Ruff checks and pinned runtime cases remain UNVERIFIED. Lead independently checked GitHub main at 75280fe67d797974c48ec66a6a56c5097f696e15, no open PR and no remote 01B branch. This is a local, bounded core defect, not a new architecture decision. Lead inspected the merged baseline text_utils.py: ascii_fold discards non-ASCII remnants, whereas sanitize_filename substitutes invalid filename characters with underscores. Placeholder-only content surviving the filename path is a hypothesis, not a verified cause; actual composer bytes are local only. Do not modify shared helpers or weaken assertions.

## Execution prompt

Goal: Repair only the two confirmed filename routing failures of the isolated M-GCV3-01B composer. Preserve the approved display contract.

Pointers:
- D:\Leave-it-to-Mimi, branch feat/m-gcv3-01b-display-composer, HEAD 75280fe67d797974c48ec66a6a56c5097f696e15. Verify origin and working tree against the [RT-01 preflight](https://github.com/ImaterialC/A/blob/e28c9d51da37b57259e8a9b2c0e82fb8c9e2dcd8/Mimi/Reports/2026-12-18_M-GCV3-01B_RT01_Verification_Report.md). Stop on mismatch without resetting or overwriting work.
- src/mimi/extract/glossary_v3_display.py (build_unit_file_stem; starting SHA-256 fe84fb5ed6b62392e0b1e536d1e6d17352b293807a3e0e33473e07ead71889ad).
- tests/test_glossary_v3_display.py (SHA-256 0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508).
- test_custom_override_without_optional_fields_and_routing_fallbacks: expected Unit_190107; got ____190107.
- test_ascii_filename_folding_and_sanitization: expected Mira_190109; got Mira(___)_190109.
- [Approved execution brief](https://github.com/ImaterialC/A/blob/fcc79dfc0f34033698a8445353575f389da68443/Mimi/Comms/2026-12-18_M-GCV3-01B_Display_Composer_Execution.md); inspect existing text_utils.py helpers read-only.

Fix the demonstrated mechanism in the actual local code, not the hypothesized mechanism. A label without usable ASCII-foldable filename content must use routing-only Unit_<id>; an empty/unusable folded parenthetical component must not leave artificial parentheses or replacement characters, and must preserve usable base spelling. Keep display_en verbatim, correct stem_strategy, genuine valid filename content, components precedence, compact parentheses, # exclusion, ASCII/Windows-safe stems, NPC suffix suppression, lexical separation and all earlier resolution invariants. Avoid broad punctuation stripping or changes to legacy helpers. Edit only glossary_v3_display.py; keep the existing tests byte-identical (both failing assertions are acceptance requirements). Stop if broader changes are necessary.

Deliver the minimal robust code correction, concrete confirmed cause, changed file and new SHA-256, unchanged test SHA-256, worktree status, and explicit Remaining Tests with the [existing RT-01 verification brief](https://github.com/ImaterialC/A/blob/7c7bd27a8c699a1bdbd205c705f9bc60e2fb83dd/Mimi/Comms/2026-12-18_M-GCV3-01B_RT01_Verification_Brief.md) commands and pinned data checks, now bound to the revised composer hash. Stop after coding; no extended test or lint loop. No commit/push/PR/merge or runtime integration. Publish focused repair report in ImaterialC/A Mimi/Reports/ and return pinned link.

## Next gate

Chores reruns the targeted trio on the revised exact hashes, then only if passing runs the remaining RT-01 checks. No acceptance or source publication yet. No separate planning round, additional parallel track or AI meeting warranted by these bounded failures. Owner authorization is required for publication and later merge.
