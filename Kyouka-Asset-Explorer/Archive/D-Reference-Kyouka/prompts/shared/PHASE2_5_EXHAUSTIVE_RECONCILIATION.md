# Shared Prompt — Phase 2.5: Exhaustive Reconciliation Gate (Version 1.0)

This is a mandatory completeness audit, not another free-form debate. The purpose is to prove that the canonical ledger contains every in-scope finding and does not contain unsupported additions.

## Build your own complete checklist independently

Using all Phase 1 reports, all Phase 2 council messages, and the owner's findings inbox, generate your own complete inventory of:
- Bugs/regressions.
- Missing core features and desired Datamine features.
- Technical requirements/invariants.
- Risks and dependencies.
- Unknowns/disputes needing experiments.
- Explicitly rejected/deferred/retracted items.

For each item, keep its source report ID, owner ID (if any), canonical ledger ID, evidence status, disposition, and Phase 3 handling.

## Reconciliation checks

Compare your full inventory against `03_COUNCIL_LEDGER.md` and the complete inventories from every other AI. Confirm:

1. Every Phase 1 item maps to one canonical item or an explicit duplicate/retraction.
2. Every owner finding maps to one canonical item or an explicit retraction/defer decision.
3. No feature or requirement is missing.
4. Duplicate groups retain links to all original findings.
5. No speculative claim is mislabeled as confirmed.
6. No fabricated bug, test, file, benchmark, or behavior has entered the ledger.
7. Every disagreement and unknown has a visible status and next action.
8. Counts reconcile: source items = mapped unique items + duplicate mappings + explicit retractions (use transparent counting rules).
9. All planned implementation items have acceptance criteria or a reason they are not yet actionable.
10. No scope creep has entered without owner approval.

## Required output

Return an English `RECONCILIATION_REPORT_<MODEL>.md` in a named block/file. Include missing IDs, extra/unsupported IDs, mismatched statuses, count reconciliation, corrections, and an explicit declaration:

- `COMPLETE` — no omissions found, every difference accounted for.
- `INCOMPLETE` — list exact missing/mismatched items.
- `UNVERIFIABLE` — evidence missing; list what is needed.

Each active AI must separately declare whether it agrees that the shared ledger is exhaustive. Phase 3 cannot start until all active AIs and the owner confirm `COMPLETE`. If any report finds an omission, fix the canonical ledger and repeat Phase 2.5.

Do not create implementation code or reorder tasks yet.
