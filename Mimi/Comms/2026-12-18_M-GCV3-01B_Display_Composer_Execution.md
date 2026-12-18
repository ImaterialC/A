# M-GCV3-01A integration checkpoint / M-GCV3-01B execution brief

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: Continue approved Revision 2 after loader integration
Reply-to: [Lead PR #6 audit](https://github.com/ImaterialC/A/blob/8cb28d4be62b9a2c19693a5e9fdf0692a2bae9ad/Mimi/Reviews/2026-12-18_M-GCV3-01A_PR6_Lead_Audit.md)

## 01A completed

Owner explicitly authorized squash-merge of verified PR #6 if hard gates pass, then continuation to 01B. Fresh GitHub MCP checks: exact head c94d8b6bbfd4dbaf40d9eabaf54aaf9bc4e5e04e, base 862433781d793977b01cd05eaff270302d01e366, one commit, precisely two added files, nondraft open PR, mergeable_state clean, mergeable true, squash allowed, main branch protection summary disabled, no required check contexts, no repository rulesets, no reviews/change requests, no workflow runs or check-runs, zero combined statuses (pending with no statuses; not green CI). Separate detailed protection endpoint was unavailable in prior audit; the fresh branch summary and clean mergeability supplied affirmative evidence that no blocking rule was observed. No bypass used. Full suite/Ruff evidence remains locally reported and byte/hash-bound, plus independently executed pinned positive and nine applicable negative loader cases at exact head.

GitHub MCP squash-merged [PR #6](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/6) with expected_head_sha. Returned merged=true, SHA [75280fe67d797974c48ec66a6a56c5097f696e15](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/75280fe67d797974c48ec66a6a56c5097f696e15). Reread PR merged and closed, main pointing at squash commit, parent unchanged, exactly two files added. The complete Git tree fdb26dd9d206659393fc5e4d2ae293a9c5b005b6 is identical to the audited PR head tree, not merely the two file blobs. No test rerun needed for tree-identical integration. No v3 runtime integration/activation, migration, or production DB write.

## 01B — Isolated deterministic display composer (READY, coding only)

Read the locked decisions of the [approved revision-2 handover](https://github.com/ImaterialC/A/blob/eff4955ecfb2493e0b582b059a47423758605f6e/Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md), especially M-GCV3-01 and RT-01. Lead directly inspected post-merge source and pinned display examples. No design round or independent meeting needed. One track; owner selects model and runs local session. Native local disk is inaccessible to Lead.

**Agent:** Smart | **Mode:** No Plan | **Session:** New Tab  
**Reason:** approved, bounded core implementation; exact merged baseline. Test authoring for this isolated slice is explicitly requested; execution and full-suite/lint belong to Chores.

### Execution prompt

```text
Goal: Implement only M-GCV3-01B's isolated deterministic glossary-v3 display composer and routing-stem behavior, with focused synthetic tests. Use the already approved Revision 2; do not redesign or integrate the profile yet.

Pointers:
- D:\Leave-it-to-Mimi; verify origin and clean tracked/untracked workspace. Fetch main and start a fresh local feature branch from exact merged baseline 75280fe67d797974c48ec66a6a56c5097f696e15 (do not overwrite or clean existing work). Stop on an unexpected base/worktree mismatch.
- Approved decisions: https://github.com/ImaterialC/A/blob/eff4955ecfb2493e0b582b059a47423758605f6e/Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md (M-GCV3-01, RT-01).
- Inspect src/mimi/extract/glossary_v3.py (GlossarySnapshot, entries_by_id, characters_by_jp, variants_by_jp, data), text_utils.py (split_unit_variant_jp, normalize_variant_jp, ascii_fold, sanitize_filename), glossary_sync.py (legacy resolve_unit_name), relations.py (current caller and routing policy).
- Pinned upstream 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b: docs/glossary/CONTRACT.md, glossary.schema.json, conformance_vectors.json (unit-override, npc-display, variant-display), glossary.json and tools/glossary/unit_name_composer.py are reference evidence only. No runtime imports or vendoring.

Acceptance:
- Pure deterministic resolution over the validated immutable v3 snapshot. For authoritative unit names: exact unit override > exact NPC label > normalized active character/alias and optional variant > unresolved. Normalize fullwidth ampersand/whitespace using the same semantics as the loader. Preserve exact custom display_en even if optional override components are missing; do not append variant suffix to NPC labels.
- Equal-EN multi-ID display keys may yield the agreed spelling but must not select a canonical identity by ordering. Deprecated entries do not resolve. Keep unknown base/variant explicitly unresolved; Unit_ID is routing only, never an English translation. Preserve conventional Name_ID / Name(Variant)_ID (compact parentheses, ASCII-fold/sanitize filename only, no #), keeping display spelling unchanged. Do not invent missing override components; document deterministic routing fallback for incomplete custom components.
- Keep lexical-only lookup available independently of unit-ID-based precedence: background/profile text must not inherit a unit_data display merely from ownership. Actual field integration and override applicability/evidence are later scope. No speaker/voice inference from display refs.
- Add focused tests for pinned three display projections, normalized alias/variant, equal-EN distinct IDs, deprecated entries, unknown base and variant, custom override without optional variant ref/component fields, NPC suffix suppression, ASCII filename folding and separation of lexical lookup from ID override. Use synthetic fixtures only; no production data vendoring.
- Isolated composer/tests only. No modification to v2 behavior, existing runtime call sites, relation graph, CLI/config, data/workspace/export/workpack, or production activation. Do not commit/push/open PR under this brief.
- Stop after core coding and targeted test authoring. No full suites or mass lint; return exact test targets and Remaining Tests (RT-01, then broader regression checks) for Chores, changed files and key functions, implementation rationale, any unresolved decision, and report link in Mimi/Reports/ under A per GLOBAL-RULE.
```

## Subsequent checkpoints

1. Receive Smart implementation report. Lead reviews scope and source/test evidence; Chores/remote verification runs RT-01 and applicable regressions. Separate publication/integration gate; no unauthorized commit/push/merge.
2. Only after composer slice is verified/integrated: explicit v3 profile selection, read-only MasterDB compatibility/coverage and extraction candidate reporting (RT-02/03); 01 must not enable downstream v3 export/workpack workflows before 02.
3. No changes to approved M-GCV3-02/03 or upstream. Context rotation recommended at completion of the larger M-GCV3-01 milestone, not merely each isolated slice.
