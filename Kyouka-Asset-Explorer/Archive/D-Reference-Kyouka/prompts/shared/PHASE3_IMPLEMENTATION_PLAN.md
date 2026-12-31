# Shared Prompt — Phase 3: Implementation Planning & Antigravity Prompt Council (Version 1.0)

Phase 2 and Phase 2.5 have passed. The canonical ledger is complete and owner-approved. Your task is to plan implementation, not execute it.

## Planning priorities

1. Address confirmed critical data-integrity/security/crash bugs first.
2. Complete missing core Misora Editor features that are prerequisites for safe plugin integration.
3. Design the text Datamine plugin boundary and contracts.
4. Implement ADV TextAsset extraction/export/repack only when format and tests are verified.
5. Implement MV subtitle extraction/export/repack only after real asset schema and timing/identity rules are proven.
6. Add database/manifest discovery and metadata linkage at the appropriate dependency stage.
7. Add user-facing UX and polish after the core data path is safe.

This is a candidate ordering, not an instruction to force it. Use the ledger and dependency evidence to refine it.

## Required plan elements

- Dependency graph and prerequisite gates.
- Session/slice breakdown with one coherent objective each.
- Allowed files and forbidden files for each slice.
- Data contracts, APIs, lifecycle, threading, cancellation, and failure handling.
- Binary/text format preservation requirements: IDs, unknown commands/fields, timing, order, Unicode, BOM/EOL/whitespace, and original-byte preservation as appropriate.
- Backup/atomic output/re-read verification; never overwrite original source by default.
- Regression tests, fixtures, round-trip tests, corruption tests, collision tests, and platform/manual tests.
- Acceptance criteria and exact commands.
- Stop conditions and rollback instructions.
- What must explicitly remain out of scope.
- Risk register and owner decisions still required.

## Cross-review protocol

All AIs receive the same draft plan. Each independently reviews sequence, dependencies, test coverage, omitted edge cases, and unsafe assumptions. Then send English `PHASE3_PLAN_REVIEW_<MODEL>.md` messages to other AIs. Resolve objections with evidence. Do not ask for unanimity on stylistic wording; require agreement on behavior, scope, order, tests, and stop conditions.

## Antigravity prompt deliverables

Generate one final `.md` prompt per execution slice, not one giant vague prompt. Each prompt must state exact checkout, starting SHA/branch verification, allowed files, forbidden files, task, acceptance criteria, exact test commands, data preservation, rollback, report format, and a strict stop condition. The first slice must be the next approved task only.

## Exit condition

All active AIs and the owner agree on the plan and every slice prompt. No implementation takes place during Phase 3. Return the final plan and all prompts in English Markdown blocks/files, with a Bahasa Indonesia summary for the owner.
