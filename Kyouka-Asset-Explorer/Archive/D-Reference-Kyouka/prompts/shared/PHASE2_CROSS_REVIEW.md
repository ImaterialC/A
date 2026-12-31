# Shared Prompt — Phase 2: Cross-Review & Council Debate (Version 1.0)

Phase 1 is closed. You may now inspect every independent AI report and the owner's manually collected findings in `active_sessions/datamine_text_mv/02_OWNER_FINDINGS_INBOX.md`.

## Mission

Build one evidence-backed shared understanding. Challenge claims; do not merely vote or agree politely.

## Required procedure

1. Read every Phase 1 report and every owner finding. List the exact report files you received; identify missing reports.
2. Match candidate findings by root cause, affected code, evidence, reproduction, and expected behavior.
3. Distinguish: same symptom, same underlying defect, separate defects, feature request, requirement, and unknown.
4. Reinspect source/tests when claims conflict. Ask for exact source or reproducible steps when missing.
5. Classify every item using the statuses in `WORKFLOW_PHASES.md`.
6. Identify hallucinations, stale model assumptions, unsupported file paths, invented test claims, and claims that exceed inspected evidence.
7. Propose a single canonical finding ID and map all original report IDs to it. Preserve duplicates and dissent explicitly.
8. Create experiments/questions for unresolved issues rather than forcing false certainty.
9. Recommend what should be fixed, implemented, deferred, or rejected, with reasons.

## Council message format

Send one complete English Markdown message to the other AIs named `COUNCIL_MESSAGE_<YOUR_MODEL>.md`. Include:
- Items accepted with evidence.
- Items challenged and exact reason.
- New evidence collected.
- Corrections to your own Phase 1 position.
- Questions directed to specific reviewers/owner.
- Exact proposed changes to the shared ledger.

Use a copyable fenced block and create a downloadable `.md` attachment only if this interface actually supports it. Never say a file was attached unless it was generated.

## Consensus rule

Phase 2 closes only when all active AI reviewers and the owner agree on the ledger's scope, item IDs, statuses, and treatment. They do **not** have to declare every item a confirmed bug. It is valid to unanimously mark an issue `UNKNOWN`, `DISPUTED`, or `NEEDS-REPRODUCTION` and plan an experiment. If any participant has a material objection, keep Phase 2 open and record the disagreement.

## Output

Update/recommend `03_COUNCIL_LEDGER.md`, prepare a `PHASE2_EXIT_CHECKLIST`, and explicitly state whether Phase 2 is `OPEN` or `READY_FOR_PHASE_2_5`. Do not write implementation code or Antigravity task prompts yet.
