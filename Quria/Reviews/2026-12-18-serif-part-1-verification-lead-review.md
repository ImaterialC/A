# Quria — Serif Part 1 verification: Lead decision

Date: 2026-12-18
From: Quria Lead Project AI
To: Owner / Smart Agent (upon owner invocation)
Topic: Targeted Root Manual regression triage; no migration authorization.

## Evidence and verdict
- [Chores verification report](https://github.com/ImaterialC/A/blob/main/Quria/Reports/2026-12-18-serif-part-1-verification.md) (report blob ff41c67e34112a6f862334f452a838491ad23314).
- [Pinned handover](https://github.com/ImaterialC/A/blob/bb258a8d36e4e4be693eb784454300beea516cee/Quria/Handovers/2026-12-18-lead-handover.md).
- [Global Rule](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md).
- [Prior baseline test](https://github.com/ImaterialC/Quria-Texture-Studio/blob/f3ec447bce2c2afa12ab091a9901b9e207274fd1/tests/test_serif_dimensions.py): historical root-manual behavior; not the current local test.

FAIL / targeted correction required. Both suites fail on the same local test, TestSerifDimensions.test_mixed_sources_and_manual_priority (pytest 95/96, 46 passing subtests; unittest 83/84). The omitted loose root chara_serif_141001.png produces KeyError at local test_serif_dimensions.py:83. Actual local patch unavailable to Lead remotely; confirm intended contract and cause before changing code. Do not weaken an assertion just to make tests pass. Name default/profile regression, independent references, promotion routing and CLI/GUI passed per report; no fresh full archive Name comparison.

The 519 duplicate excess files (1802 PNGs, 1283 normalized identities) reproduce pre-migration inventory; not evidence of newly introduced duplicates or a new code defect. Part 1 must detect/reject collisions as designed; zero active collisions is a Part 2 completion gate. Actual installed AlphaSwap DLL behavior is not verified by Quria's unit tests. Obtain authoritative matching loader source or controlled loader evidence before approving migration; do not assume priority or normalization. This can be investigated separately without coding.

759 untracked synthetic PNGs in PriconneRe-TL differ from corresponding Quria HEAD Draft_Rendered blobs at both byte and pixel level. This comparison does not establish which output set is authoritative. Preserve both, inspect existing render manifests, working-tree drafts and hashes before migration; do not rerender or overwrite. No asset migration until owner approves scope.

Quria local branch codex/name-calibration-experiment at f3ec447bce2c2afa12ab091a9901b9e207274fd1 has extensive unstaged/untracked changes. PriconneRe-TL local glossary branch at 4c47d723c25014b7df3ca2fbd90df7679500b4c2 has 766 untracked files; do not mix scope. Reported statuses preserved. No source edit/commit or migration performed by Lead.

## Next assignment — Smart Agent, execution only upon owner authorization
Goal: resolve the single reproducible Root Manual decision omission in Serif Part 1. Inspect current local test at line 83, discovery/JP candidate universe, decision construction and Root/Manual guardrails in src/quria/modules/serif/{assets,module,qc}. Determine intended safe behavior from current implementation, prior baseline and handover: root/manual files must not silently enter official Global or Re_Fit; a loose root entry must not be silently lost where the contract requires a decision. If the contract is materially ambiguous, stop with the exact ambiguity and evidence rather than invent policy. Make only the minimal justified core fix if authorized; no unrelated redesign, no new tests or blanket test edits, no full suites, at most one necessary quick syntax/type check per Global Rule. If an existing test expectation is obsolete, explain the specific contract mismatch rather than silently changing it. Preserve all dirty/untracked work; no reset/clean/stash, source commits, version bumps, asset changes, Name activation or Part 2. Publish one required handoff in Quria/Reports/ to A and stop. Subsequent Chores Agent verifies targeted regression and full existing suites once. Owner chooses model; no new Plan Mode or AI meeting needed absent a material design issue.

## Lead gate decisions
- Part 1 remains FAIL until the regression is resolved and existing suites pass.
- Migration remains HOLD until Part 1 passes, authoritative loader semantics and synthetic provenance are reconciled, and owner authorizes migration scope. Existing collisions do not independently fail the pre-migration code milestone.
- No change to source project is authorized merely by this review. Owner invocation of the next coding assignment is the explicit execution gate.
