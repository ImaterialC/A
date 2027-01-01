# Misora v1.6.9 audit remediation · Six-wave roadmap

2027-01-01 · Rev 5 · Planning only · [Misora baseline 8ced16c5a67a](https://github.com/ImaterialC/Misora-Editor/commit/8ced16c5a67a0bab8b144685a136009941e8a8e9) · Candidate v1.6.10

**Start with branch reconciliation.** The six waves share one integration history, one verification campaign and one potential release. No wave is signed off here. This revision supersedes Rev 4 execution instructions and retains Neon's [cross-audit](../Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md) and [GUI](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md), [Core](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md), [Auto Story and CI](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md) ledgers as historical evidence. The [charter](2027-01-01_V169_Full_Codebase_Parallel_Audit_Charter.md) and [prompts](2027-01-01_V169_Audit_Prompt_Pack_Seg01_to_Seg15.md) governed the completed audit. The earlier [UI recovery plan](2027-01-01_V169_UI_Highlight_Shortcuts_Focus_Recovery_Plan.md) supplies regression scenarios only. Do not replay its patches on this baseline.

## Before assigning Wave 0

At inspection, Misora HEAD matched the audit commit on `fix/v1610-wave0-ci-youagain-hygiene` with 23 modified paths, including root `__init__.py` already reading `1.6.10`, release docs, workflows, tests and ADV changes. This is a snapshot of work in progress. The planned `fix/v1610-v169-audit-remediation` was absent locally. Neither branch name establishes completion.

1. Record current branch, HEAD, origin/main, merge base, staged/unstaged/untracked paths, open PR and tag status. Ask the work owner to identify the accepted Wave 0 checkpoint if unclear. Never switch away under dirty work, stage another author's edits, revert their bump or start a second implementation.
2. Prefer continuing on the owner's accepted Wave 0 lineage. Use the planned name only for an approved clean start or owner-directed transfer. Compare the actual patch against W0a–W0f, including tests, omissions and differences in policy. Record inherited, missing, superseded and held items separately. Close gaps once. Carry an existing candidate bump forward.
3. If Wave 0 has shipped independently, re-pin to its merged SHA and re-evaluate remaining scope, CI and the next unused version under DEC-31 before continuing. Never reuse a published tag. If only some changes landed, reconcile by behavior and diff. Stop on ambiguous ownership, base or version.

## Work order and risk

Each numbered ID has one primary package in the linked plans. A package groups related changes and its acceptance cases. Later waves consume earlier contracts. Keep one writer at a time on shared files.

| Order | Primary outcome handed forward | Rows | P0 / P1 | Highest priority IDs |
|---|---|---:|---:|---|
| [0 · CI and live ADV](2027-01-01_Wave0_v1610_Implementation_Plan.md) | Trustworthy tier routing and one spacing rule for repair, injection and QC | 13 | 1 / 3 | S15-B01, S15-B02, S15-B03, LIVE-B01 |
| [1 · Core](2027-01-01_Wave1_Core_AST_Bundle_CAT_ADV_Plan.md) | Reversible AST, checked publication, stable IDs and codecs | 35 | 0 / 2 | S07-B01, S08-B01 |
| [2 · Services](2027-01-01_Wave2_Security_Search_XUAT_MTL_Logger_Plan.md) | Safe search, write outcomes per token, stable masks and worker teardown | 24 | 0 / 3 | S10-B01, S10-B02, S11-B01 |
| [3 · Auto Story](2027-01-01_Wave3_AutoStory_CLI_Web_Dashboard_Plan.md) | Recoverable apply and reset scoped to reviewed state | 34 | 0 / 3 | S12-B02, S13-B01, S14-B01 |
| [4 · Desktop transactions](2027-01-01_Wave4_Desktop_Core_Kernels_Plan.md) | Undo and disk changes agree across failures, reload and refresh | 23 | 0 / 4 | S04-B01, S04-B02, S04-B03, S04-B04 |
| [5 · GUI and final gate](2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md) | Correct focus, preview and lifecycle, then independent verification | 85 | 0 / 8 | S01-B01, S01-B02, S02-B01, S02-B02, S03-B01, S03-B02, S03-B03, S06-B01 |

**Accounting.** The 214 unique bug rows cover 108 + 60 + 46 from A/B/C. LIVE-B01 lives in B and travels with Wave 0. After ADJ-01 through ADJ-09 there are 1 P0, 23 P1, 184 lower-priority rows, one design guard and five quarantines. These counts measure coverage. They do not imply 208 reproducible defects or 214 patches. The four S13 hypotheses stay outside this total. Extraction artifacts (ADJ-05) require original bytes and a real failing case before action.

## Decisions for the Project Lead

Use the preservation rule while a decision is open. Keep affected behavior changes marked HOLD until approved. Record decision, owner, date and scope in the handoff. A held P0/P1 blocks release unless the Lead explicitly accepts the residual risk or revises the release scope.

| Question | Recommendation and safe boundary | Needed by |
|---|---|---|
| D1 · Branching ADV | Keep monotonic Unknown and the branch edit veto. Revisit S09-OE05 / OP04 only with path-sensitive evidence. | W1 |
| D2 · Drawer pin | Prefer a session pin that preserves the drawer on narrow transition when space permits. Require agreed minimum usable width and explicit manual close semantics. Preserve current controls until decided. Removal needs a separate UX decision. | W5, S03-B03/B06 |
| D3 · Fourth line | Retain editable focused Split. Recompute on genuine blur or explicit toggle with no caret loss. Immediate forced Legacy is outside scope. | W5 |
| D4 · Inject and history | Preserve separate-destination Inject semantics including dirty clearing on success. Show the destination explicitly. Prune history only for the replaced document after successful reload. A new injected state needs a contract decision. | W4 |
| D5 · Extras | Defer backup workflow hardening, executable boot smoke, Custom CLI environment policy and Options Cancel redesign. Limit S15-OP03 to correcting test evidence. | W0, W2, W5 |
| D6 · Historical local paths | Leave repository history intact. No history rewrite or path disclosure in reports. | W1 |
| XU003 · S06-OP07 | Preserve the armed-only specification. Extending blocking to unarmed users requires explicit approval, updated spec, caller inventory and false-positive cases. | W5 |

**Optional work.** All 110 OE and 176 OP entries retain their ledger IDs. Default disposition is deferred for separate triage after release, including structural Wave 6. No version commitment. In addition to D1–D6, check S08-OP02 for import precedence and S08-OP04/S12-OP13 for descriptor retention without deleting evidence. Review S12-OP12 and S14-OP01..04 for diagnostics, JSON, browser storage and wording. Check S03-OP01/03/12 and S06-OP08..14 against Wave 5 cases. Record new evidence separately. S15-OP04 grants no new AST policing. No automatic promotion from a cross-check.

## Integration checkpoints

| Incoming change | Consumer that must review the contract | Stop condition before stacking |
|---|---|---|
| W0 spacing and routing | W1 wrap and integrity, W3 apply and QC, final Chores | A binding can change an unselected slot, a release can bypass Tier 2, or the baseline is unclear. |
| W1 record and disk identity | W2 text writes, W3 PA-04, W4 save and replay | A proposed change loses UID ownership, silently reinterprets a command or accepts a changed destination. |
| W2 mask, cache and cancellation | W3 worker compatibility and W5 translation UI | A packet can be interpreted with the wrong mask version, or a failed write is advertised as fresh. |
| W3 retry and reset | W5 final verification | Recovery cannot distinguish two runs or deletion can exceed the reviewed selection. |
| W4 edit transaction | W5 Apply, paste, preview and Undo | A failed flush can still mutate, a partial recovery can be retried blindly or a stale entry can be saved. |
| W5 candidate | Chores and release owner | A required case lacks a verifier, an unresolved risk has no disposition or the source SHA moved. |

Use these as static review questions between waves. Resolve an identified defect in its owning package before depending on it. Defer execution of the acceptance cases to the consolidated gate.

## Execution contract

- **Assignment.** Re-read Misora `AGENTS.md`, state, router, relevant contract and focused source/tests at the accepted parent. Record full SHA, input status and exact allowed paths. Wave owners below are proposed limits. If the actual write or rollback owner lies elsewhere, record the dependency and obtain scope before editing. Re-check each finding against the incoming code. Prefer an existing fix with evidence over a duplicate patch.
- **Coding.** Keep core mutation, undo and publication in their owners. Preserve compatibility seams, one Tk root, nine-mixin order and thread confinement. Carry the existing 37-suite registration. Add lean cases in existing suites only within assigned scope. No Tk widget unit tests, proprietary fixture gates or brittle source-shape tests. At most one BOM-safe in-memory syntax pass on touched Python with bytecode disabled. No retry loop, suite runs, mass lint, source-doc chores, index, bump, push or PR during coding.
- **Handoff.** Follow the active coding hard stop. Publish one concise report per coding assignment to `ImaterialC/A` main under `Misora/` with Changes, Test Focus and Remaining Chores. Return its URL under `[HANDOFF: READY FOR TESTING & CHORES]`. This records pending checks without starting per-wave Chores. One local checkpoint commit per wave belongs to the authorized integrator unless expressly included in the assignment. A broader mandate such as `[ALLOW_FULL]` applies only within its stated scope.
- **Checkpoint.** In that report record parent → result SHA or uncommitted diff identity, files, package IDs and exceptions, evidence, syntax outcome, open decisions, cross-wave obligations and next owner. Use IMPLEMENTED / ALREADY PRESENT / HOLD / QUARANTINE / DESIGN / DEFERRED with evidence per exception. Verification is a separate PASS / FAIL / UNVERIFIED field. Only advance after static review of the diff, handoff and preserved contracts. Block dependent changes on unresolved invariants. Never mark a wave tested from a syntax pass.
- **Recovery.** On unexpected scope, missing data or damaged invariants, stop the affected path, preserve the diff and evidence, identify last accepted checkpoint and downstream consumers. For committed changes use an authorized targeted revert in reverse dependency order. Preserve unrelated changes. Never reset a working tree or blindly replay writes over newer data.
- **One final gate.** After Wave 5, transfer to [Chores and release](2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md#final-gate). Require actual results for each package or explicit residual disposition. A failed gate stops delivery. Historical Track 0, hosted checks on another SHA and audit severity cannot stand in for final results. No source implementation, merge, publishing or external announcements are authorized by these documents.
