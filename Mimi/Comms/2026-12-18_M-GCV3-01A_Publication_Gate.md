# M-GCV3-01A — Remote reconciliation and gated publication brief

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Chores Agent
Topic: Publish previously verified loader slice for exact-head source audit
Reply-to: [Mimi Lead handover](https://github.com/ImaterialC/A/blob/eff4955ecfb2493e0b582b059a47423758605f6e/Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md)

## Decision and evidence

- Direct GitHub MCP reconciliation: [Mimi main](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/862433781d793977b01cd05eaff270302d01e366) unchanged; zero open PRs; only main, feat/canonical-glossary-v2, feat/masterdb-refactor, fix/output-filename-unit-id remote branches returned. No 01A publication observed.
- [Upstream compare](https://github.com/ImaterialC/PriconneRe-TL/compare/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b...5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2): two commits ahead, only Event/81/81_Boss.txt and Event/82/82_Sub.txt changed. Keep contract and data pinned to 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b.
- Local Chores evidence inherited, not rerun: 105 pytest tests passed, Ruff passed, exact pinned upstream JSON accepted; two untracked files unchanged during verification. No Lead source inspection or committed-head CI yet. Local disk unavailable in this Web AI.
- Current [coordination issue #5](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/5) remains open; it is not an implementation PR. No new source publication authorization established by the handover/resume request.
- Applied current [Global Rule](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md), [web-ai](https://github.com/ImaterialC/A/blob/main/skills/web-ai/SKILL.md), [task-delegator](https://github.com/ImaterialC/A/blob/main/skills/task-delegator/SKILL.md), [agent-delegator](https://github.com/ImaterialC/A/blob/main/skills/agent-delegator-chatgpt/SKILL.md) manually from GitHub. No need for new planning, meeting, or full pre-publication test rerun.
- Verdict: local verification REPORTED PASS; source audit HOLD; 01B HOLD until 01A integrated; production activation HOLD. No source write or PR performed by Lead in this reconciliation.

## Owner authorization gate

The following brief is prepared, not dispatched. Owner must explicitly approve the narrowly scoped local commit/push/PR before any source mutation. Suggested owner approval: "GO M-GCV3-01A PUBLISH — commit and push only the two verified files to a dedicated feature branch and open a PR against main. No merge." This does not authorize 01B or production activation.

**Agent:** Chores | **Mode:** No Plan | **Session:** New Tab  
**Reason:** only the local agent can access the verified unpublished source. Lead will handle subsequent remote audit.

## Chores execution prompt (only after owner GO)

```text
Task: Publish the already verified M-GCV3-01A loader slice for Lead review. Execute only after explicit owner authorization to commit, push and open a PR. Otherwise stop without writes.

Exact inputs:
- D:\Leave-it-to-Mimi; origin ImaterialC/Leave-it-to-Mimi; expected HEAD and remote main 862433781d793977b01cd05eaff270302d01e366.
- src/mimi/extract/glossary_v3.py SHA-256 85179ee76f117c7e89c8e7ff379728514f36335ce325a8018b7fcbfb5378af2c
- tests/test_glossary_v3_loader.py SHA-256 002b83276eb52c4ffd0b372dbd5e5908e69b53dcf317c1cb6ff5087d7d0935c6
- Prior verification and scope: https://github.com/ImaterialC/A/blob/eff4955ecfb2493e0b582b059a47423758605f6e/Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md

1. Check git rev-parse HEAD, git remote get-url origin, git ls-remote origin refs/heads/main, git status --short --untracked-files=all, git diff --name-only HEAD, git diff --cached --name-only. Confirm exact expected base, origin, only the two untracked files, no staged/tracked changes. Compute SHA-256 of both working files. Check that proposed branch feat/m-gcv3-01a-loader does not already exist locally or remotely. Stop on mismatch, including existing publication; report evidence without guessing or changing files.
2. Create feat/m-gcv3-01a-loader from the verified base. Stage only the two named paths. Confirm staged names exactly match the manifest and staged blob bytes have the same SHA-256 (use binary-safe subprocess git cat-file / git show, not text-mode redirection). If any mismatch, stop; do not normalize or rewrite content.
3. Commit with message "Add isolated glossary v3 snapshot loader". Confirm parent is the pinned base, committed diff contains only the two added files, and both committed blob SHA-256 values match the tested hashes. Confirm clean status. Push only the feature branch without force. Confirm remote head equals local commit.
4. Open a PR against main; link issue #5 as coordination without closing it. Describe isolated loader scope and prior hash-bound local evidence as reported, not fresh CI. Do not merge or change main. No source edits, rerun of full tests, formatting, migration, or 01B.
5. Return PR URL, exact base/head, committed hashes, commands/results, and any blocker. Publish concise evidence to ImaterialC/A under Mimi/Reports/ with a dated 01A publication report and return its link. Stop on unexpected failure; preserve all work.
```

## Lead continuation

After PR publication: inspect full pinned source/test diff and actual contract/schema/vector cases. Verify exact bytes and bounds, nested semantics, fixed declaration equality, immutability, conflict order independence, meaningful negative tests and positive production JSON evidence. Check exact-head CI, branch rules, review/mergeability and independent verification; no merge without applicable authorization and hard gates. Record findings in A and coordination issue #5 after audit. No new design round unless concrete evidence demands it. Next engineering slice after safe integration: 01B deterministic display composer, under applicable execution authorization.
