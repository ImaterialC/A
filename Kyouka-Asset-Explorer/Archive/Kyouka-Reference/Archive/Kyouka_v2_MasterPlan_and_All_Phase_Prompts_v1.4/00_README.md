# Kyouka Asset Explorer v2 — Master Plan & Phase Prompts (v1.4)

**Package:** v1.4 — Final Contract-Reconciliation Release
**Target:** ImaterialC/Kyouka-Asset-Explorer
**Runtime:** Windows 64-bit, Python 3.12, UnityPy 1.25.x / Unity 6
**Decision:** Keep the agreed product scope and architecture. This release closes implementation ambiguities; it is not a redesign.

## 1. Verdict

v1.3 is superseded. Do not execute its Phase 1 or Phase 5B prompts. The v1.4 package splits both work areas and locks the cross-phase contracts.

Major changes: runtime resolver SQL is separated from evidence Markdown; SelectionSpec/JobSpec have one owner; FTS5 rebuild and same-SHA updater semantics are explicit; manifest index names normalize optional manifest/; pipeline identity/cache/output rules are explicit; GUI shutdown cannot close resources while workers remain.

## 2. Required Owner Preflight

1. Merge [Kyouka-Asset-Explorer PR #1](https://github.com/ImaterialC/Kyouka-Asset-Explorer/pull/1), then git pull in D:\Kyouka-Asset-Explorer. PR #1 was still OPEN on 2026-11-30 when audited.
2. Locally verify the legacy-v1-archive tag resolves to daf8ac17358c4e64d82e699be1a115a04a8c7ac7 and that D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip exists, testzip() is None, and contains OLD/ and modules/story_codec.py.
3. GitHub did not expose the legacy-v1-archive remote tag during this audit. After local verification, push it with git push origin legacy-v1-archive.
4. Run git status --ignored --short. Stop if untracked user data exists in any cleanup path. Preserve local master.db and all untracked user data.
5. Do not assume local ZIP/tag state from this plan; Codex must verify them on the Windows machine before cleanup.

## 3. Execution Order

1. PHASE_1A_CLEANUP_SCAFFOLD.md
2. PHASE_1B_CATALOG_CORE.md
3. PHASE_2_CONTEXT_DB.md
4. PHASE_3_PIPELINE_HANDOFF.md
5. PHASE_4_DELTA.md
6. PHASE_5A_CLI_UTILS.md
7. PHASE_5B_1_GUI_CORE.md
8. PHASE_5B_2_GUI_CONTEXT.md
9. PHASE_6_MEDIA_PACKAGING_QA.md

Never advance if the prior G8 report is BLOCKED or an exit test was not run.

## 4. Codex Context and Token Discipline

Each implementation session loads only: (1) 03_SHARED_CODEX_RULES_AND_CONTRACTS.md, (2) the current prompt, and (3) the previous G8 Public Interface Summary. Do not load 01, 02, 04, other phase prompts, raw manifests, or full legacy scripts during implementation. Prompts include Facts You May Rely On.

Follow the Allowed Files list. Run Ruff if installed, then py -3.12 -m pytest -m "not slow" -q --tb=short during iteration. Mark scale, native process-crash and frozen executable tests as slow and run them at the phase gate. Repeated identical failures three times trigger G2 stop-and-report; no speculative patch loops.

Every phase runs architecture-boundary and CUT-absence tests.

## 5. Package Files

- 00_README.md — preflight and run order
- 01_MASTER_PLAN_KAE_UNIFY_004.md — product architecture (v1.4 overlay)
- 02_PHASE0_VERIFIED_BASELINE.md — empirical facts and evidence limits
- 03_SHARED_CODEX_RULES_AND_CONTRACTS.md — binding cross-phase contracts
- 04_CROSS_PHASE_TRACEABILITY_AND_RISK_MATRIX.md — requirement/test matrix
- 05_REVIEW_RECONCILIATION.md — consolidated audit decisions, rejected assumptions, and evidence limits
- prompts/PHASE_1A_CLEANUP_SCAFFOLD.md
- prompts/PHASE_1B_CATALOG_CORE.md
- prompts/PHASE_2_CONTEXT_DB.md
- prompts/PHASE_3_PIPELINE_HANDOFF.md
- prompts/PHASE_4_DELTA.md
- prompts/PHASE_5A_CLI_UTILS.md
- prompts/PHASE_5B_1_GUI_CORE.md
- prompts/PHASE_5B_2_GUI_CONTEXT.md
- prompts/PHASE_6_MEDIA_PACKAGING_QA.md

## 6. Product Decisions That Remain Locked

Python 3.12, PySide6, UnityPy 1.25.x / Unity 6, 3-pool CDN catalog, hash-addressed raw cache, read-only master DB, FTS5, resolver, stop-stage pipeline, independent CDN/DB delta, and RAW-only Misora handoff remain in scope. Translation, DB reinjection, remote content search, BepInEx redirection, and the other CUT features remain excluded. Media conversion remains opt-in.

PAE .cysp-to-.skel and story_deserializer workflows remain PARKED and are not claimed as replaced.