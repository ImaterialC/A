# Misora AI Council — Five-Phase Workflow

The official workflow has five main phases: **0, 1, 2, 3, 4**. Phase 2.5 is a mandatory reconciliation gate inside Phase 2, not an optional discussion round.

## Phase 0 — File Access & Integrity (no research)

**Purpose:** Prove that each AI can access the required evidence before it starts reasoning about the project.

Each AI receives its own Phase 0 prompt because GitHub access, archive handling, upload limits, image reading, and local tools vary by product surface and account.

Required checks:

1. Identify the exact product surface, model label, account tier if visible, and tools available in this session.
2. Inspect the current `Misora-Reference` GitHub tree and report the checked commit SHA.
3. Identify every file that the task requires, including files inside the owner-supplied source archive after extraction.
4. For every required file, report: accessible/readable, partially readable, unreadable, missing, or not yet extracted.
5. For archives, verify archive integrity using an available tool. If the AI cannot extract RAR, say so and request an extracted copy or a compatible upload. Never claim successful extraction from a filename alone.
6. Inspect the supporting images, and say which images could not be opened or interpreted.
7. Report context/file limits that prevent full coverage. A file merely appearing in a GitHub listing is not proof its content was read.

**Strict stop:** Phase 0 must not identify bugs, design features, suggest architecture, or begin independent research. If a critical file is missing, corrupt, inaccessible, or only partially available, list it precisely and stop. The owner resolves access first.

Phase 0 passes separately for each AI. Do not move an AI into Phase 1 until it has declared the evidence set complete or the owner has explicitly accepted a documented limitation.

## Phase 1 — Independent Research

**Purpose:** Let every AI form its own assessment without being influenced by other AIs or the owner's manually collected bug list.

Inputs are identical for all AIs: the approved project mandate, session brief, same repository SHAs, and verified source package. Do not provide other AIs' reports, debate messages, or the owner's manual findings inbox during this phase.

Each AI independently audits:

- Misora Editor current health: bugs, missing core features, tests, architectural constraints, and blockers.
- Legacy references: what tools/programs exist, their purpose, provenance, dependencies, overlaps, and reusable components.
- Datamine text and MV subtitle requirements, data path, likely risks, and unknowns.
- Recommended sequence and experiments needed to confirm uncertain claims.

Output technical findings in English in the Phase 1 template. Talk to the owner in Bahasa Indonesia. Ask only critical clarifying questions that materially change scope, safety, or architecture. Do not block the phase over cosmetic or low-impact ambiguity.

**Exit condition:** no unanswered owner question remains that is critical to interpretation or safety. Questions about newly discovered bugs or implementation details can be resolved in Phase 2. The owner declares Phase 1 closed and releases all independent reports to the council.

## Phase 2 — Cross-Review & Council Debate

**Purpose:** Compare independent findings and the owner's manually collected observations.

Inputs:
- All Phase 1 independent reports.
- `02_OWNER_FINDINGS_INBOX.md` (manual bug/feature observations from the owner).
- Current code, tests, archives, and official documentation as needed.

Each AI must inspect claims rather than simply vote. Match reports by root cause, evidence, affected component, reproduction, and expected behavior. Distinguish the same symptom from the same root cause.

Permitted finding statuses:

- `CONFIRMED` — directly verified in current source or reproduced.
- `PARTIALLY_CONFIRMED` — part of the claim is established; remaining scope is unknown.
- `USER-REPORTED` — reported by the owner but not yet independently reproduced.
- `DISPUTED` — reviewers have incompatible evidence or interpretations.
- `DUPLICATE-OF: ID` — same underlying finding; preserve references to all reports.
- `NOT-REPRODUCED` — a documented attempt did not reproduce it; do not automatically call it false.
- `PROPOSAL` — desired feature/design, not a current defect.
- `UNKNOWN` — insufficient evidence to decide.
- `RETRACTED` — claim withdrawn with reason and history preserved.

Every round, each AI sends a named English `COUNCIL MESSAGE` Markdown block/file to the others. It must include IDs, evidence, corrections, questions, and changes in position. Do not claim to have created a downloadable attachment unless the product actually generated one; provide a complete copyable Markdown block as fallback.

**Exit condition:** every active AI and the owner agrees on the finding ledger's contents, statuses, evidence gaps, and proposed scope. Unanimity does not mean all items are confirmed. The council may unanimously agree that an item remains `UNKNOWN`, `DISPUTED`, or requires an experiment. If consensus cannot be reached, Phase 2 remains open and the disagreement is preserved.

### Mandatory Phase 2.5 — Exhaustive Reconciliation Gate

This is a short completeness check before Phase 3. It is not another open-ended design debate.

Each AI independently generates a complete inventory of:
- Every bug and regression to resolve or explicitly defer.
- Every missing/desired feature to implement or explicitly defer.
- Every manual owner finding.
- Every disputed/unknown issue and required experiment.
- Every accepted design constraint and known risk.

All items receive stable IDs. Each AI compares its inventory against the shared ledger and against every other AI's list.

Each AI must explicitly confirm:
1. No item from its Phase 1 report is missing.
2. No owner finding is missing.
3. No finding was merged away without a `DUPLICATE-OF` mapping.
4. No unsupported claim has been promoted to fact.
5. No unmentioned feature or blocker has silently appeared.
6. The final ledger is complete for the agreed scope.

Output a `RECONCILIATION REPORT` and a single canonical ledger. If any omission or unsupported claim is found, correct the ledger and repeat the gate. Phase 3 is blocked until all active AIs and the owner sign off.

## Phase 3 — Implementation Planning & Prompt Council

**Purpose:** Plan the work Antigravity will execute. No code implementation in this phase.

The council decides:
- Work order and dependency graph, including editor stabilization blockers before Datamine integration.
- Session/slice boundaries; one bounded task per Antigravity execution prompt.
- Exact allowed and forbidden files per slice.
- Acceptance criteria, regression tests, manual tests, fixtures, and performance requirements.
- Data integrity, atomic writes, backups, rollback, and failure behavior.
- Verification commands and expected evidence.
- Stop conditions, handoff format, and what must not be implemented yet.

Each AI reviews the same draft execution plan, challenges missing cases, and sends English messages to other AIs. Do not demand identical wording; require identical scope, ordering, contracts, tests, and stop conditions.

**Exit condition:** all active AIs and the owner agree on the complete implementation plan and each bounded prompt. The owner approves the final prompt package for Antigravity.

## Phase 4 — Antigravity Execution & Feedback (no council debate)

The owner manually submits the approved slice prompt to Antigravity. Phase 4 is a direct Q&A and evidence-review loop between the owner, Antigravity, and an AI assistant when requested. There is no multi-AI debate.

For every execution slice:
1. Verify workspace, branch, starting SHA, and Git status.
2. Read the approved prompt and all required source files.
3. Implement only the approved slice.
4. Run the specified tests and report actual output.
5. Inspect the diff and changed-file list.
6. Report blockers, unverified claims, tests not run, and remaining risks.
7. Stop. Do not continue to the next slice without owner approval.

If new scope, a materially new bug, or a failed core assumption appears, stop and ask the owner whether to reopen Phase 2/3 for that item. Do not quietly expand the approved prompt.

## Council membership and unanimity

“ALL” means every AI reviewer explicitly selected by the owner for this session, plus the owner. An AI that did not participate in the current snapshot is not silently counted as agreeing. The owner can remove an unavailable model from the active roster, but the change must be recorded. Never fabricate an AI's agreement.
